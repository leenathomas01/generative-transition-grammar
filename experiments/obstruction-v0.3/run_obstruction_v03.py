"""Gemini v0.3 proposal, compact numerical transcription. Exploratory only."""
import argparse,json,math
from dataclasses import dataclass
import numpy as np
OBSTRUCTIONS=('stagnation','oscillation','drift')
RUNGS=('L0_none','L1_mag','L2_temporal','L3_probe','L4_temp_probe')
@dataclass
class OpLedger:
    source_ops:int=0; probe_ops:int=0; packet_tx_ops:int=0; helper_ops:int=0; return_ops:int=0
    def weighted_cost(self,op_weight=1e-4,helper_discount=1.):
        return op_weight*(self.source_ops+self.probe_ops+self.packet_tx_ops+self.return_ops+helper_discount*self.helper_ops)
def orthogonal_unit_vector(vec):
    norm=float(np.linalg.norm(vec)); basis=np.zeros(vec.size)
    if norm<1e-10: basis[0]=1.; return basis
    v_hat=vec/norm; basis[int(np.argmin(np.abs(v_hat)))]=1.
    ortho=basis-np.dot(basis,v_hat)*v_hat; return ortho/(float(np.linalg.norm(ortho))+1e-12)
class ContinuousOscillatorSource:
    def __init__(self,seed,obstruction):
        self.rng=np.random.default_rng(seed); self.obstruction=obstruction; self.dim=6; self.target=np.zeros(6); self.reset()
    def reset(self):
        raw=self.rng.normal(0.,1.,size=self.dim); self.x=1.60*raw/(np.linalg.norm(raw)+1e-8); self.v=np.zeros(self.dim); self.alpha_drive=.35; self.beta_brake=.15
    def residual(self): return float(np.linalg.norm(self.x-self.target))
    def _dynamics_accel(self,x,v,ortho_impulse=0.):
        err=self.target-x; laplacian=np.roll(x,1)-2.*x+np.roll(x,-1)
        if self.obstruction=='stagnation': damping,coupling,bias=2.85,.12,np.zeros(self.dim)
        elif self.obstruction=='oscillation': damping,coupling,bias=.015,.55,np.zeros(self.dim)
        elif self.obstruction=='drift': damping,coupling,bias=.45,.18,.56*np.array([1.,-.8,.6,-1.,.8,-.6])/math.sqrt(3.96)
        else: raise ValueError(self.obstruction)
        u=self.alpha_drive*err-self.beta_brake*v; ops=14*self.dim
        if ortho_impulse!=0.: u=u+ortho_impulse*orthogonal_unit_vector(err); ops+=10*self.dim
        return u+coupling*laplacian-damping*v+bias,ops
    def step(self,ortho_impulse=0.):
        dt=.08; accel,ops=self._dynamics_accel(self.x,self.v,ortho_impulse); self.v=self.v+accel*dt; self.x=self.x+self.v*dt; return self.residual(),ops+4*self.dim
    def local_within_tick_refinement(self,n_iters=4):
        dt=.08; ops=0
        for _ in range(n_iters):
            a0,o0=self._dynamics_accel(self.x,self.v); r0=float(np.linalg.norm((self.x+(self.v+a0*dt)*dt)-self.target)); ops+=o0+6*self.dim
            eps=.03; self.alpha_drive=float(np.clip(self.alpha_drive+eps,.08,1.45)); a_da,o1=self._dynamics_accel(self.x,self.v); r_da=float(np.linalg.norm((self.x+(self.v+a_da*dt)*dt)-self.target)); self.alpha_drive=float(np.clip(self.alpha_drive-eps,.08,1.45))
            self.beta_brake=float(np.clip(self.beta_brake+eps,.02,1.45)); a_db,o2=self._dynamics_accel(self.x,self.v); r_db=float(np.linalg.norm((self.x+(self.v+a_db*dt)*dt)-self.target)); self.beta_brake=float(np.clip(self.beta_brake-eps,.02,1.45)); ops+=o1+o2+12*self.dim
            grad_a=(r_da-r0)/eps; grad_b=(r_db-r0)/eps; self.alpha_drive=float(np.clip(self.alpha_drive-.15*grad_a,.08,1.45)); self.beta_brake=float(np.clip(self.beta_brake-.15*grad_b,.02,1.45))
        return ops
    def apply_gains(self,alpha,beta): self.alpha_drive=float(np.clip(alpha,.08,1.45)); self.beta_brake=float(np.clip(beta,.02,1.45))
def nonlinear_gain_law(z_init,k_steps):
    z=z_init.copy(); ops=0
    for _ in range(k_steps):
        z0,z1,z2,z3,z4=z
        if z1>.14: z4=min(1.5,z4+.16*(z1-.06)); z3=max(0.,z3-.14*z1)
        elif z0>.20: z3=min(1.5,z3+.11*(z0-.15)+.15*z2)
        z0*=.94; z1*=.90; z2*=.92; z=np.round(np.array([z0,z1,z2,z3,z4],dtype=float)/.02)*.02; ops+=18
    return z,ops
def build_packet(rung,r_hist,excess_probe_reactivity):
    r_now=r_hist[-1]; win=np.array(r_hist[-8:],dtype=float); diffs=np.diff(win); slope=float(np.mean(diffs)) if diffs.size>0 else 0.; osc_e=float(np.mean(np.abs(np.diff(diffs)))) if diffs.size>=2 else 0.
    if rung=='L0_none': return {},0
    if rung=='L1_mag': return {'r_now':r_now},4
    if rung=='L2_temporal': return {'r_now':r_now,'slope':slope,'osc_e':osc_e},16
    if rung=='L3_probe': return {'r_now':r_now,'probe_react':excess_probe_reactivity},8
    if rung=='L4_temp_probe': return {'r_now':r_now,'slope':slope,'osc_e':osc_e,'probe_react':excess_probe_reactivity},20
    raise ValueError(rung)
def encode_packet(pkt):
    r_now=float(pkt.get('r_now',0.)); slope=max(0.,float(pkt.get('slope',0.))); osc_e=float(pkt.get('osc_e',0.)); p_react=max(0.,float(pkt.get('probe_react',0.))); reactivity=6.5*osc_e+14.*p_react
    return np.array([r_now,reactivity,8.*slope,0.,0.],dtype=float),8
def decode_gains(z):
    z0,z1,_,z3,z4=z; return float(.35+.90*z3+.12*z0),float(.15+1.20*z4+.12*z1),6
def run_episode(seed,obstruction,rung,mode,ticks,wrong_bank=None,enable_probe=True):
    rng=np.random.default_rng(seed+909); source=ContinuousOscillatorSource(seed,obstruction); ledger=OpLedger(); r_init=source.residual(); r_hist=[r_init]; auc=r_init; emitted=[]; wrong_match_deltas=[]; stale_pkt=None; persistent_acc=np.zeros(2); consult_ticks={25,65,105,145}
    for t in range(1,ticks+1):
        do_consult=mode!='ctrl_source_only' and t in consult_ticks
        if do_consult and mode=='ctrl_source_extra_local_ops':
            r_now,s_ops=source.step(); ref_ops=source.local_within_tick_refinement(n_iters=3); ledger.source_ops+=s_ops+ref_ops; excess_react=0.
        elif do_consult and enable_probe and rung in ('L3_probe','L4_temp_probe'):
            r_pre=source.residual(); imp=.32; r_now,s_ops=source.step(ortho_impulse=imp); geom_shift=math.sqrt(r_pre**2+(imp*.08)**2)-r_pre; excess_react=abs((r_now-r_pre)-geom_shift); ledger.source_ops+=s_ops; ledger.probe_ops+=10*source.dim
        else: r_now,s_ops=source.step(); ledger.source_ops+=s_ops; excess_react=0.
        r_hist.append(r_now); auc+=r_now
        if do_consult and mode!='ctrl_source_extra_local_ops':
            pkt,pkt_ops=build_packet(rung,r_hist,excess_react); emitted.append(dict(pkt))
            if mode=='ctrl_random_packet': active_pkt={'r_now':float(rng.uniform(.2,1.6)),'slope':float(rng.uniform(-.02,.04)),'osc_e':float(rng.uniform(0.,.06)),'probe_react':float(rng.uniform(0.,.03))}
            elif mode=='ctrl_stale_packet':
                if stale_pkt is None: stale_pkt=dict(pkt)
                active_pkt=stale_pkt
            elif mode=='ctrl_wrong_obstruction_strict' and wrong_bank:
                candidates=[p for o,plist in wrong_bank.items() if o!=obstruction for p in plist if abs(float(p.get('r_now',0.))-r_now)<=.10]
                if candidates: active_pkt=min(candidates,key=lambda c:abs(float(c['r_now'])-r_now)); wrong_match_deltas.append(abs(float(active_pkt['r_now'])-r_now))
                else: active_pkt=pkt
            else: active_pkt=pkt
            z0,enc_ops=encode_packet(active_pkt)
            if mode=='ctrl_local_equivalent':
                z_out,dyn_ops=nonlinear_gain_law(z0,8); alpha_new,beta_new,dec_ops=decode_gains(z_out); ledger.source_ops+=enc_ops+dyn_ops+dec_ops
            elif mode=='ctrl_decoder_no_helper_K0':
                ledger.packet_tx_ops+=pkt_ops+enc_ops; alpha_new,beta_new,dec_ops=decode_gains(z0); ledger.return_ops+=dec_ops+6
            elif mode=='assisted_persistent_helper':
                ledger.packet_tx_ops+=pkt_ops+enc_ops; z0[3:]=.65*persistent_acc; z_out,dyn_ops=nonlinear_gain_law(z0,8); persistent_acc=z_out[3:].copy(); ledger.helper_ops+=dyn_ops; alpha_new,beta_new,dec_ops=decode_gains(z_out); ledger.return_ops+=dec_ops+6
            else:
                ledger.packet_tx_ops+=pkt_ops+enc_ops; z_out,dyn_ops=nonlinear_gain_law(z0,8); ledger.helper_ops+=dyn_ops; alpha_new,beta_new,dec_ops=decode_gains(z_out); ledger.return_ops+=dec_ops+6
            source.apply_gains(alpha_new,beta_new)
    return {'r_final':source.residual(),'auc':auc/ticks,'source_ops':float(ledger.source_ops),'probe_ops':float(ledger.probe_ops),'packet_tx_ops':float(ledger.packet_tx_ops),'helper_ops':float(ledger.helper_ops),'return_ops':float(ledger.return_ops),'cost_equal_ops':ledger.weighted_cost(),'cost_cheap_helper_025':ledger.weighted_cost(helper_discount=.25),'cost_cheap_helper_005':ledger.weighted_cost(helper_discount=.05)},emitted,wrong_match_deltas
def experiment(n_seeds=24,ticks=180):
    seeds=list(range(300,300+n_seeds)); baselines={}; packet_bank={obs:[] for obs in OBSTRUCTIONS}
    for s in seeds:
        for obs in OBSTRUCTIONS:
            b,_,_=run_episode(s,obs,'L0_none','ctrl_source_only',ticks); baselines[s,obs]=b
            _,pkts,_=run_episode(s,obs,'L4_temp_probe','assisted_stateless_helper',ticks); packet_bank[obs].extend(pkts)
    def eval_condition(rung,mode,enable_probe=True):
        rows=[]; by_obs={obs:[] for obs in OBSTRUCTIONS}; all_deltas=[]
        for s in seeds:
            for obs in OBSTRUCTIONS:
                m,_,deltas=run_episode(s,obs,rung,mode,ticks,wrong_bank=packet_bank,enable_probe=enable_probe); all_deltas.extend(deltas); b=baselines[s,obs]; inc_cost_eq=m['cost_equal_ops']-b['cost_equal_ops']; inc_cost_005=m['cost_cheap_helper_005']-b['cost_cheap_helper_005']; net_final_eq=b['r_final']-m['r_final']-inc_cost_eq; net_auc_eq=b['auc']-m['auc']-inc_cost_eq; net_final_005=b['r_final']-m['r_final']-inc_cost_005
                rows.append({'r_final':m['r_final'],'auc':m['auc'],'inc_cost_equal_ops':inc_cost_eq,'net_final_equal_ops':net_final_eq,'net_auc_equal_ops':net_auc_eq,'net_final_cheap_helper_005':net_final_005}); by_obs[obs].append(net_final_eq)
        out={'overall':{k:round(float(np.mean([r[k] for r in rows])),5) for k in rows[0]},'by_obstruction_net_final_equal_ops':{obs:round(float(np.mean(by_obs[obs])),5) for obs in OBSTRUCTIONS}}
        if all_deltas: out['wrong_packet_strict_match_mean_dr']=round(float(np.mean(all_deltas)),5); out['wrong_packet_strict_match_count']=len(all_deltas)
        return out
    showdown={'ctrl_source_only':eval_condition('L0_none','ctrl_source_only',False),'ctrl_source_extra_local_ops':eval_condition('L0_none','ctrl_source_extra_local_ops',False),'ctrl_local_equivalent_L4':eval_condition('L4_temp_probe','ctrl_local_equivalent'),'ctrl_decoder_no_helper_K0_L4':eval_condition('L4_temp_probe','ctrl_decoder_no_helper_K0'),'ctrl_wrong_obstruction_strict_L4':eval_condition('L4_temp_probe','ctrl_wrong_obstruction_strict'),'ctrl_stale_packet_L4':eval_condition('L4_temp_probe','ctrl_stale_packet'),'ctrl_random_packet_L4':eval_condition('L4_temp_probe','ctrl_random_packet'),'paired_no_probe_local_L4':eval_condition('L4_temp_probe','ctrl_local_equivalent',False),'assisted_stateless_helper_L4':eval_condition('L4_temp_probe','assisted_stateless_helper'),'assisted_persistent_helper_L4':eval_condition('L4_temp_probe','assisted_persistent_helper')}
    ladder={r:eval_condition(r,'ctrl_local_equivalent') for r in RUNGS}
    return {'programme':'THE LOOM OF TURNS — The Obstruction Programme (obstruction-v0.3)','config':{'seeds':n_seeds,'ticks':ticks},'local_vs_substrate_showdown_L4':showdown,'local_information_ladder':ladder}
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--seeds',type=int,default=24); p.add_argument('--ticks',type=int,default=180); p.add_argument('--output',default='results_obstruction_v03.json'); a=p.parse_args(); report=experiment(a.seeds,a.ticks)
    with open(a.output,'w',encoding='utf-8') as f: json.dump(report,f,indent=2)
    print(json.dumps(report,indent=2))
