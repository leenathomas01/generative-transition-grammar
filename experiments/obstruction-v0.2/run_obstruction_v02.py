"""Gemini obstruction-v0.2, compact transcription by ChatGPT; exploratory pilot."""
import argparse, json, math
from dataclasses import dataclass
import numpy as np
OBSTRUCTIONS=('stagnation','oscillation','drift')
RUNGS=('L0_none','L1_mag','L2_temporal','L3_probe','L4_temp_probe','L5_rich_state')
@dataclass
class IncrementalCosts:
    probe: float=0.
    packet_tx: float=0.
    helper_ticks: float=0.
    decode_return: float=0.
    extra_source_steps: float=0.
    @property
    def total(self):
        return self.probe+self.packet_tx+self.helper_ticks+self.decode_return+self.extra_source_steps
class ContinuousOscillatorSource:
    def __init__(self,seed,obstruction):
        self.rng=np.random.default_rng(seed); self.obstruction=obstruction; self.dim=6; self.target=np.zeros(6); self.reset()
    def reset(self):
        raw=self.rng.normal(0.,1.,size=6); raw=raw/(np.linalg.norm(raw)+1e-8); self.x=1.60*raw; self.v=np.zeros(6); self.alpha_drive=.35; self.beta_brake=.15
    def residual(self): return float(np.linalg.norm(self.x-self.target))
    def rich_state(self): return np.concatenate([self.x,self.v])
    def step(self,tick,probe_amp=0.):
        dt=.08; err=self.target-self.x; laplacian=np.roll(self.x,1)-2.*self.x+np.roll(self.x,-1)
        if self.obstruction=='stagnation': damping,coupling,bias=2.85,.12,np.zeros(6)
        elif self.obstruction=='oscillation': damping,coupling,bias=.015,.55,np.zeros(6)
        elif self.obstruction=='drift': damping,coupling,bias=.45,.18,.56*np.array([1.,-.8,.6,-1.,.8,-.6])/math.sqrt(3.96)
        else: raise ValueError(self.obstruction)
        u=self.alpha_drive*err-self.beta_brake*self.v
        if probe_amp!=0.: u=u+probe_amp*(err/(np.linalg.norm(err)+1e-8))
        accel=u+coupling*laplacian-damping*self.v+bias; self.v=self.v+accel*dt; self.x=self.x+self.v*dt
        return self.residual()
    def apply_return_gains(self,alpha_drive,beta_brake):
        self.alpha_drive=float(np.clip(alpha_drive,.08,1.45)); self.beta_brake=float(np.clip(beta_brake,.02,1.45))
class DiscreteThresholdIntegratorHelper:
    QUANTUM=.02; THETA_REACT=.16
    def __init__(self,linear_ablation=False): self.linear_ablation=linear_ablation; self.z=np.zeros(5)
    def _q(self,arr): return np.round(arr/self.QUANTUM)*self.QUANTUM
    def load_boundary(self,z0): self.z=self._q(np.asarray(z0,dtype=float).copy())
    def evolve(self,k_steps):
        for _ in range(k_steps):
            z0,z1,z2,z3,z4=self.z
            if self.linear_ablation:
                z3=np.clip(.92*z3+.05*z0+.05*z2,0.,1.5); z4=np.clip(.92*z4+.05*z1,0.,1.5)
            elif z1>self.THETA_REACT:
                z4=np.clip(z4+.16*(z1-.08),0.,1.5); z3=max(0.,z3-.14*z1)
            elif z0>.25: z3=np.clip(z3+.11*(z0-.20)+.14*z2,0.,1.5)
            z0*=.94; z1*=.90; z2*=.92
            self.z=self._q(np.array([z0,z1,z2,z3,z4],dtype=float))
        return self.z.copy()
def build_packet(rung,r_hist,probe_delta,rich_state):
    r_now=r_hist[-1]; win=np.array(r_hist[-8:],dtype=float); diffs=np.diff(win)
    slope=float(np.mean(diffs)) if diffs.size>0 else 0.; osc_energy=float(np.mean(np.abs(np.diff(diffs)))) if diffs.size>=2 else 0.
    if rung=='L0_none': return {},0
    if rung=='L1_mag': return {'r_now':r_now},8
    if rung=='L2_temporal': return {'r_now':r_now,'slope':slope,'osc_energy':osc_energy},24
    if rung=='L3_probe': return {'r_now':r_now,'probe_delta':probe_delta},16
    if rung=='L4_temp_probe': return {'r_now':r_now,'slope':slope,'osc_energy':osc_energy,'probe_delta':probe_delta},32
    if rung=='L5_rich_state': return {'r_now':r_now,'slope':slope,'osc_energy':osc_energy,'probe_delta':probe_delta,'vel_norm':float(np.linalg.norm(rich_state[6:]))},96
    raise ValueError(rung)
def encode_packet_to_helper(packet):
    r_now=float(packet.get('r_now',0.)); slope=max(0.,float(packet.get('slope',0.))); osc_e=float(packet.get('osc_energy',0.)); p_del=abs(float(packet.get('probe_delta',0.))); vel_n=float(packet.get('vel_norm',0.))
    return np.array([r_now,6.*osc_e+7.5*p_del+.25*vel_n,8.*slope,0.,0.],dtype=float)
def decode_helper_state(z):
    z0,z1,_,z3,z4=z; return float(.35+.90*z3+.12*z0),float(.15+1.15*z4+.12*z1)
def run_episode(seed,obstruction,rung,mode,ticks,wrong_packet_bank=None,enable_probe=True):
    rng=np.random.default_rng(seed+777); source=ContinuousOscillatorSource(seed,obstruction); helper=DiscreteThresholdIntegratorHelper(mode=='ablation_linear_helper')
    costs=IncrementalCosts(); r_init=source.residual(); r_hist=[r_init]; auc=r_init; emitted_log=[]; stale_pkt=None
    k_steps=0 if mode=='ctrl_decoder_no_helper' else 8; consult_ticks={25,65,105,145}
    for t in range(1,ticks+1):
        do_consult=mode!='ctrl_source_only' and t in consult_ticks
        if do_consult and mode=='ctrl_source_extra_compute':
            for _ in range(3):
                r_now=source.step(t,probe_amp=0.); costs.extra_source_steps+=.008
        elif do_consult and enable_probe and rung in ('L3_probe','L4_temp_probe','L5_rich_state'):
            r_before=source.residual(); r_now=source.step(t,probe_amp=.18); probe_delta=r_now-r_before; costs.probe+=.006
        else: probe_delta=0.; r_now=source.step(t,probe_amp=0.)
        r_hist.append(r_now); auc+=r_now
        if do_consult and mode!='ctrl_source_extra_compute':
            pkt,pkt_bytes=build_packet(rung,r_hist,probe_delta,source.rich_state()); emitted_log.append(dict(pkt))
            if rung!='L0_none': costs.packet_tx+=.003+.0002*pkt_bytes
            if mode=='ctrl_random_packet': active_pkt={'r_now':float(rng.uniform(.2,1.8)),'slope':float(rng.uniform(-.02,.04)),'osc_energy':float(rng.uniform(0.,.08)),'probe_delta':float(rng.uniform(0.,.05))}
            elif mode=='ctrl_stale_packet':
                if stale_pkt is None: stale_pkt=dict(pkt)
                active_pkt=stale_pkt
            elif mode=='ctrl_wrong_obstruction' and wrong_packet_bank:
                candidates=[p for other,pkts in wrong_packet_bank.items() if other!=obstruction for p in pkts]
                active_pkt=min(candidates,key=lambda c:abs(float(c.get('r_now',0.))-r_now)) if candidates else pkt
            else: active_pkt=pkt
            z0=encode_packet_to_helper(active_pkt); helper.load_boundary(z0); z_out=helper.evolve(k_steps); costs.helper_ticks+=.0015*k_steps
            alpha_new,beta_new=decode_helper_state(z_out); costs.decode_return+=.004; source.apply_return_gains(alpha_new,beta_new)
    return {'r_init':r_init,'r_final':source.residual(),'auc':auc/ticks,'incremental_cost':costs.total,'cost_probe':costs.probe,'cost_packet_tx':costs.packet_tx,'cost_helper_ticks':costs.helper_ticks,'cost_decode_return':costs.decode_return},emitted_log
def experiment(n_seeds=24,ticks=180):
    seeds=list(range(200,200+n_seeds)); baselines={}; packet_bank={obs:[] for obs in OBSTRUCTIONS}
    for s in seeds:
        for obs in OBSTRUCTIONS:
            baselines[s,obs],_=run_episode(s,obs,'L0_none','ctrl_source_only',ticks)
            _,pkts=run_episode(s,obs,'L4_temp_probe','assisted_helper',ticks); packet_bank[obs].extend(pkts)
    def summarize(rung,mode,enable_probe=True):
        by_obs={obs:[] for obs in OBSTRUCTIONS}; all_rows=[]
        for s in seeds:
            for obs in OBSTRUCTIONS:
                m,_=run_episode(s,obs,rung,mode,ticks,wrong_packet_bank=packet_bank,enable_probe=enable_probe); b=baselines[s,obs]
                row={'r_final':m['r_final'],'auc':m['auc'],'incremental_cost':m['incremental_cost'],'net_incremental_utility_final':b['r_final']-m['r_final']-m['incremental_cost'],'net_incremental_utility_auc':b['auc']-m['auc']-m['incremental_cost']}
                by_obs[obs].append(row); all_rows.append(row)
        return {'overall':{k:round(float(np.mean([r[k] for r in all_rows])),5) for k in all_rows[0]},'by_obstruction_net_final':{obs:round(float(np.mean([r['net_incremental_utility_final'] for r in by_obs[obs]])),5) for obs in OBSTRUCTIONS}}
    ladder={r:summarize(r,'assisted_helper') for r in RUNGS}
    controls={'ctrl_source_only':summarize('L0_none','ctrl_source_only',False),'ctrl_decoder_no_helper_K0':summarize('L4_temp_probe','ctrl_decoder_no_helper'),'ctrl_source_extra_compute':summarize('L0_none','ctrl_source_extra_compute',False),'ctrl_wrong_obstruction_mag_matched':summarize('L4_temp_probe','ctrl_wrong_obstruction'),'ctrl_stale_packet':summarize('L4_temp_probe','ctrl_stale_packet'),'ctrl_random_packet':summarize('L4_temp_probe','ctrl_random_packet'),'paired_no_probe_L4':summarize('L4_temp_probe','assisted_helper',False),'ablation_linear_helper_L4':summarize('L4_temp_probe','ablation_linear_helper'),'assisted_helper_K8_L4':ladder['L4_temp_probe']}
    return {'programme':'THE LOOM OF TURNS — The Obstruction Programme (obstruction-v0.2)','config':{'seeds':n_seeds,'ticks':ticks,'helper_k_steps':8},'information_sufficiency_ladder':ladder,'causal_controls_and_ablations':controls}
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--seeds',type=int,default=24); p.add_argument('--ticks',type=int,default=180); p.add_argument('--output',default='results_obstruction_v02.json'); a=p.parse_args()
    report=experiment(a.seeds,a.ticks)
    with open(a.output,'w',encoding='utf-8') as f: json.dump(report,f,indent=2)
    print(json.dumps(report,indent=2))
