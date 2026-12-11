"""Gemini obstruction v0.4: vectorized transcription of supplied numerical programme.
Independent seed/regime episodes batched for speed; no intentional numerical changes.
"""
import argparse,json,math
from dataclasses import dataclass,asdict
import numpy as np
OBSTRUCTIONS=('stagnation','oscillation','drift','sudden_lock_at_t90')
@dataclass
class ControllerParams:
    alpha0:float=.35; beta0:float=.15; k_p:float=.40; k_i:float=.08; k_d:float=.60; ema_decay:float=.85; obs_gain_alpha:float=.55; obs_gain_beta:float=.65

def run_batch(seeds,controller,params,ticks=180,enable_probe=False,withhold_probe=False):
    # rows are seed-major, obstruction-minor, identical RNG draws per regime
    raw=np.repeat(np.array([np.random.default_rng(s).normal(0.,1.,6) for s in seeds]),4,axis=0)
    x=1.60*raw/(np.linalg.norm(raw,axis=1,keepdims=True)+1e-8); v=np.zeros_like(x); n=len(x)
    a=np.full(n,params.alpha0); b=np.full(n,params.beta0)
    r=np.linalg.norm(x,axis=1); hist=[r.copy()]; auc=r.copy(); ops=0
    integral=np.zeros(n); er=r.copy(); ev=np.zeros(n); ps=np.zeros(n); po=np.zeros(n); latest=np.zeros(n)
    pending=None; readout=None; shadow=None; pairs=[]
    consult={25,65,92,130}
    regime=np.tile(np.arange(4),len(seeds)); drift=.56*np.array([1.,-.8,.6,-1.,.8,-.6])/math.sqrt(3.96); lock=.48*np.array([.8,-.6,.9,-.7,.5,-.8])/math.sqrt(3.23)
    def step(x,v,a,b,t,pulse=None):
        damp=np.choose(regime,[2.85,.015,.45,.45 if t<90 else 3.20]); c=np.choose(regime,[.12,.55,.18,.18 if t<90 else .10]); bias=np.zeros_like(x); bias[regime==2]=drift
        if t>=90: bias[regime==3]=lock
        u=a[:,None]*(-x)-b[:,None]*v
        if pulse is not None: u=u+pulse
        lap=np.roll(x,1,axis=1)-2.*x+np.roll(x,-1,axis=1)
        acc=u+c[:,None]*lap-damp[:,None]*v+bias
        v=v+acc*.08; x=x+v*.08
        return x,v,np.linalg.norm(x,axis=1)
    for t in range(1,ticks+1):
        pulse=None
        if enable_probe and t in consult:
            pulse=1.60*(-x)/(np.linalg.norm(x,axis=1,keepdims=True)+1e-8); pending=-pulse; readout=t+2
            sx,sv,sr=step(x.copy(),v.copy(),a.copy(),b.copy(),t); shadow=(sx,sv,a.copy(),b.copy(),sr); ops+=36
        elif pending is not None:
            pulse=pending; pending=None
            if shadow is not None:
                sx,sv,sa,sb,_=shadow; sx,sv,sr=step(sx,sv,sa,sb,t); shadow=(sx,sv,sa,sb,sr)
        elif shadow is not None:
            sx,sv,sa,sb,_=shadow; sx,sv,sr=step(sx,sv,sa,sb,t); shadow=(sx,sv,sa,sb,sr)
        x,v,r=step(x,v,a,b,t,pulse); ops+=108+(12 if pulse is not None else 0); hist.append(r.copy()); auc+=r
        if readout==t:
            if len(hist)>=6:
                latest=(hist[-1]-2.*hist[-3]+hist[-5])-4.*(hist[-4]-2.*hist[-5]+hist[-6]); ops+=8
            if shadow is not None: pairs.append(np.stack([latest,r-shadow[-1]],axis=1))
            readout=None; shadow=None
        if controller in ('ctrl_source_only','ctrl_tuned_constant'): pass
        elif controller=='ctrl_classical_pi':
            dr=r-hist[-2]; integral=params.ema_decay*integral+r; a=np.clip(params.alpha0+params.k_p*r+params.k_i*integral,.08,1.45); b=np.clip(params.beta0+params.k_d*np.maximum(0.,dr),.02,1.45); ops+=10
        elif controller=='ctrl_smooth_gain_schedule':
            vol=np.abs(r-hist[-2]); er=params.ema_decay*er+(1.-params.ema_decay)*r; ev=params.ema_decay*ev+(1.-params.ema_decay)*vol; a=np.clip(params.alpha0+params.k_p*er-.5*params.k_d*ev,.08,1.45); b=np.clip(params.beta0+params.k_d*ev,.02,1.45); ops+=12
        else:
            if t not in ({27,67,94,132} if enable_probe else consult): continue
            diffs=np.diff(np.array(hist[-8:]),axis=0); slope=np.mean(diffs,axis=0); osc=np.mean(np.abs(np.diff(diffs,axis=0)),axis=0); probe=latest if enable_probe and not withhold_probe else 0.
            idx=np.tanh(.65*np.maximum(0.,r-.15)+6.*np.maximum(0.,slope)+18.*probe-7.5*osc); ops+=22
            if controller=='M1_scalar_r_only':
                sig=np.tanh(.8*(r-.25)); ps=.70*ps+np.maximum(0.,sig); po=np.zeros(n)
            elif controller=='M2_1bit_sign':
                bit=np.where(idx>=0.,1.,-1.); ps=.70*ps+np.maximum(0.,bit); po=.70*po+np.maximum(0.,-bit)
            elif controller=='probe_only_persistent':
                sig=np.tanh(.5*(r-.25)+22.*probe); ps=.70*ps+np.maximum(0.,sig); po=.70*po+np.maximum(0.,-sig)
            elif controller=='local_stateless_obs': ps=np.maximum(0.,idx); po=np.maximum(0.,-idx)
            else: ps=.70*ps+np.maximum(0.,idx); po=.70*po+np.maximum(0.,-idx)
            a=np.clip(params.alpha0+params.obs_gain_alpha*ps-.25*po,.08,1.45); b=np.clip(params.beta0+params.obs_gain_beta*po,.02,1.45); ops+=10
    return {'r_final':r,'auc':auc/ticks,'total_ops':np.full(n,float(ops))},np.concatenate(pairs,axis=0) if pairs else np.empty((0,2))

def candidates(ctrl,expanded=False):
    if ctrl=='ctrl_tuned_constant':
        return [ControllerParams(alpha0=a,beta0=b) for a in ((.35,.55,.75,.95,1.15,1.45) if expanded else (.35,.55,.75,.95)) for b in ((.15,.35,.55,.75,1.15,1.45) if expanded else (.15,.35,.55,.75))]
    if ctrl in ('ctrl_classical_pi','ctrl_smooth_gain_schedule'):
        return [ControllerParams(alpha0=.40,beta0=.20,k_p=kp,k_i=ki,k_d=kd) for kp in (.15,.35,.55) for ki in (.02,.08) for kd in (.25,.65,1.05)]
    return [ControllerParams(alpha0=.40,beta0=.20,obs_gain_alpha=ga,obs_gain_beta=gb) for ga in (.30,.55,.80) for gb in (.35,.65,.95)]
def tune(ctrl,seeds,ticks,w,probe=False,expanded=False):
    best=None; score=-1e9
    for p in candidates(ctrl,expanded):
        m,_=run_batch(seeds,ctrl,p,ticks,probe); sc=float(np.mean(-m['r_final']-w*m['total_ops']))
        if sc>score: best=p; score=sc
    return best

def summarize(m,b,w):
    inc=m['total_ops']-b['total_ops']; cost=w*inc; f=b['r_final']-m['r_final']-cost; a=b['auc']-m['auc']-cost
    return {'overall':{k:round(float(np.mean(v)),5) for k,v in dict(r_final=m['r_final'],auc=m['auc'],inc_ops=inc,inc_cost=cost,net_final_utility=f,net_auc_utility=a).items()},'by_obstruction_net_final':{o:round(float(np.mean(f[i::4])),5) for i,o in enumerate(OBSTRUCTIONS)}}
def experiment(train_n=16,eval_n=24,ticks=180,w=1e-4):
    train=list(range(400,400+train_n)); ev=list(range(500,500+eval_n)); base=ControllerParams(); b,_=run_batch(ev,'ctrl_source_only',base,ticks)
    conditions=[('ctrl_source_only','ctrl_source_only',False),('ctrl_tuned_constant','ctrl_tuned_constant',False),('ctrl_classical_pi','ctrl_classical_pi',False),('ctrl_smooth_gain_schedule','ctrl_smooth_gain_schedule',False),('local_stateless_obs_no_probe','local_stateless_obs',False),('local_persistent_obs_no_probe','local_persistent_obs',False),('probe_only_persistent','probe_only_persistent',True),('local_persistent_obs_with_probe','local_persistent_obs',True),('M1_scalar_r_only','M1_scalar_r_only',False),('M2_1bit_sign','M2_1bit_sign',False),('M3_1scalar_index','M3_1scalar_index',False),('M4_full_summary_with_probe','M4_full_summary',True)]
    results={}; all_pairs=[]; params={}
    for label,ctrl,probe in conditions:
        p=base if ctrl=='ctrl_source_only' else tune(ctrl,train,ticks,w,probe); params[label]=asdict(p); m,pairs=run_batch(ev,ctrl,p,ticks,probe); results[label]=summarize(m,b,w)
        if probe: all_pairs.append(pairs)
    pairs=np.concatenate(all_pairs); audit={'num_probe_events':len(pairs),'mean_causal_probe_est':round(float(np.mean(pairs[:,0])),6),'mean_true_shadow_delta_r':round(float(np.mean(pairs[:,1])),6),'pearson_r_causal_vs_true_shadow':round(float(np.corrcoef(pairs.T)[0,1]),4)} if len(pairs) else {'num_probe_events':0}
    return {'programme':'THE LOOM OF TURNS — The Obstruction Programme (obstruction-v0.4)','config':{'train_seeds':train_n,'eval_seeds':eval_n,'ticks':ticks,'op_weight':w},'held_out_evaluation':results,'shadow_probe_validity_audit':audit,'tuned_parameters':params}
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--train-seeds',type=int,default=16); p.add_argument('--eval-seeds',type=int,default=24); p.add_argument('--ticks',type=int,default=180); p.add_argument('--op-weight',type=float,default=1e-4); p.add_argument('--output',default='results_obstruction_v04.json'); a=p.parse_args(); result=experiment(a.train_seeds,a.eval_seeds,a.ticks,a.op_weight); open(a.output,'w').write(json.dumps(result,indent=2)+'\n'); print(json.dumps(result,indent=2))
