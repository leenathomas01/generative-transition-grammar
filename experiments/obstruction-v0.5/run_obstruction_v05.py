"""Vectorized transcription of Gemini v0.5. Gate evaluated before ladder."""
import argparse, json
import numpy as np
REGIMES=('nominal_damped','undamped_resonant','viscous_stiction_load','polarity_inverted')
MODES=('R0_fixed_optimal','R1_passive_1bit','R2_passive_summary','R3_active_probe_1bit','R4_active_probe_2scalar','R5_oracle_upper_bound','ctrl_wrong_regime_oracle','ctrl_sham_probe','ctrl_random_1bit')
def grid(symmetric=False):
    return np.array([(p,i,d) for p in (-1.4,-.9,-.4,0.,.4,.9,1.4,2.) for i in (-.35,0.,.35,.85) for d in ((-1.3,-.6,-.1,0.,.1,.6,1.3) if symmetric else (.1,.6,1.3))])
def simulate(seeds,mode,fixed,oracle,ticks=120,w=5e-5):
    n=len(seeds)*4; reg=np.tile(np.arange(4),len(seeds)); init=[]
    for seed in seeds:
        rng=np.random.default_rng(seed); angle=rng.uniform(0.,2*np.pi); rad=rng.uniform(.85,1.25); init.append([rad*np.cos(angle),rad*np.sin(angle)])
    x=np.repeat(np.array(init),4,axis=0); v=np.zeros_like(x); I=np.zeros_like(x); sr=np.zeros(n); su=np.zeros(n); ops=np.zeros(n); trace=[np.linalg.norm(x,axis=1)]; selected=np.full(n,-1)
    b=np.array([1.,1.,1.,-1.])[reg,None]; c=np.array([1.25,.02,4.8,1.15])[reg,None]; k=np.array([1.,4.2,.35,1.])[reg,None]; disturbance=np.array([[0.,0.],[0.,0.],[.85,-.85],[0.,0.]])[reg]
    gains=np.tile(fixed,(n,1)); direct=mode in ('R0_fixed_optimal','R5_oracle_upper_bound','ctrl_wrong_regime_oracle')
    if mode=='R5_oracle_upper_bound': selected=reg.copy(); gains=oracle[selected]
    elif mode=='ctrl_wrong_regime_oracle': selected=(reg+1)%4; gains=oracle[selected]
    use_probe=mode in ('R3_active_probe_1bit','R4_active_probe_2scalar','ctrl_sham_probe'); ehat=-x/(np.linalg.norm(x,axis=1,keepdims=True)+1e-8)
    for t in range(ticks):
        if not direct and t<6:
            u=.90*ehat if use_probe and t==1 else np.zeros_like(x)
            if use_probe and t==1: ops+=8
        else:
            if not direct and t==6:
                tr=np.array(trace)
                if mode=='ctrl_sham_probe': pass
                elif mode=='ctrl_random_1bit':
                    selected=np.repeat([3 if np.random.default_rng(s+555).integers(0,2)==1 else 0 for s in seeds],4); ops+=2
                elif mode=='R1_passive_1bit': selected=np.where(tr[0]-tr[-1]<.04,2,0); ops+=4
                elif mode=='R2_passive_summary':
                    slope=tr[-1]-tr[0]; curv=tr[-1]-2*tr[3]+tr[0]; selected=np.where(abs(slope)<.04,2,np.where(curv>.03,1,0)); ops+=10
                elif mode=='R3_active_probe_1bit': selected=np.where(tr[2]-tr[1]>-.002,3,0); ops+=4
                elif mode=='R4_active_probe_2scalar':
                    s1=tr[2]-tr[1]; s2=tr[5]-2*tr[3]+tr[2]; selected=np.where(s1>-.002,3,np.where(s1>-.012,2,np.where(s2>.015,1,0))); ops+=8
                if mode!='ctrl_sham_probe': gains=oracle[selected]
            I=np.clip(I-x*.06,-2.5,2.5); u=-gains[:,0,None]*x+gains[:,1,None]*I-gains[:,2,None]*v
        u=np.clip(u,-1.5,1.5); coupling=.45*(x[:,1]-x[:,0]); cv=np.stack([coupling,-coupling],axis=1); acc=b*u+cv-c*v-k*x+disturbance; v=v+acc*.06; x=x+v*.06
        rsq=np.sum(x*x,axis=1); sr+=rsq; su+=np.sum(u*u,axis=1)
        if t<6: trace.append(np.sqrt(rsq))
    return {'utility':-sr/ticks-.12*su/ticks-w*ops,'mse_r':sr/ticks,'mse_u':su/ticks,'runtime_ops':ops,'selected':selected}
def tune(seeds,ticks,w,symmetric=False):
    candidates=grid(symmetric); scores=np.array([simulate(seeds,'R0_fixed_optimal',p,None,ticks,w)['utility'].reshape(-1,4).mean(axis=0) for p in candidates]); return candidates[np.argmax(scores.mean(axis=1))],candidates[np.argmax(scores,axis=0)]
def summarize(m):
    return {'mean_utility':float(m['utility'].mean()),'mean_mse_r':float(m['mse_r'].mean()),'mean_mse_u':float(m['mse_u'].mean()),'mean_runtime_ops':float(m['runtime_ops'].mean()),'by_regime_utility':dict(zip(REGIMES,m['utility'].reshape(-1,4).mean(axis=0).tolist()))}
def experiment(train_n=20,eval_n=30,ticks=120,w=5e-5,threshold=.15,symmetric=False):
    train=list(range(600,600+train_n)); ev=list(range(700,700+eval_n)); fixed,oracle=tune(train,ticks,w,symmetric); raw={mode:simulate(ev,mode,fixed,oracle,ticks,w) for mode in ('R0_fixed_optimal','R5_oracle_upper_bound')}; uf=raw['R0_fixed_optimal']['utility'].mean(); uo=raw['R5_oracle_upper_bound']['utility'].mean(); gap=float(uo-uf); passed=gap>threshold
    if passed:
        for mode in MODES:
            if mode not in raw: raw[mode]=simulate(ev,mode,fixed,oracle,ticks,w)
    return {'config':{'train_seeds':train,'eval_seeds':ev,'ticks':ticks,'op_weight':w,'symmetric_kd':symmetric},'fixed':fixed.tolist(),'oracle':dict(zip(REGIMES,oracle.tolist())),'gate0':{'fixed_utility':float(uf),'oracle_utility':float(uo),'gap':gap,'threshold':threshold,'passed':bool(passed)},'results':{mode:summarize(m) for mode,m in raw.items()},'recovery':{mode:float((m['utility'].mean()-uf)/gap) for mode,m in raw.items()} if passed else 'HALTED_GATE0_FAILED','policy_selection_counts':{mode:{r:np.bincount(m['selected'][i::4]+1,minlength=5).tolist() for i,r in enumerate(REGIMES)} for mode,m in raw.items()},'selection_count_order':['fixed',*REGIMES]}
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--train-seeds',type=int,default=20); p.add_argument('--eval-seeds',type=int,default=30); p.add_argument('--ticks',type=int,default=120); p.add_argument('--op-weight',type=float,default=5e-5); p.add_argument('--min-oracle-gap',type=float,default=.15); p.add_argument('--symmetric-kd',action='store_true'); p.add_argument('--output',default='results_obstruction_v05.json'); a=p.parse_args(); result=experiment(a.train_seeds,a.eval_seeds,a.ticks,a.op_weight,a.min_oracle_gap,a.symmetric_kd); open(a.output,'w').write(json.dumps(result,indent=2)+'\n'); print(json.dumps(result,indent=2))
