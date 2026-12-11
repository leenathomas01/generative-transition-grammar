"""Post-hoc exploratory controls, using original training/evaluation seeds."""
import inspect,json
import numpy as np
import run_obstruction_v04 as m
from dataclasses import asdict
train=list(range(400,416)); ev=list(range(500,524)); w=1e-4; ticks=180
b,_=m.run_batch(ev,'ctrl_source_only',m.ControllerParams(),ticks)
# Hold the bit always positive/negative; same original feature computation and charges.
source=inspect.getsource(m.run_batch)
ns=dict(vars(m)); exec(source.replace('bit=np.where(idx>=0.,1.,-1.);','bit=np.ones(n);'),ns); plus=ns['run_batch']
ns=dict(vars(m)); exec(source.replace('bit=np.where(idx>=0.,1.,-1.);','bit=-np.ones(n);'),ns); minus=ns['run_batch']
log=[]
ns=dict(vars(m)); ns['log']=log; exec(source.replace('bit=np.where(idx>=0.,1.,-1.);','bit=np.where(idx>=0.,1.,-1.); log.append(bit.copy());'),ns); logged=ns['run_batch']
p=m.tune('M2_1bit_sign',train,ticks,w); mm,_=logged(ev,'M2_1bit_sign',p,ticks); pp,_=plus(ev,'M2_1bit_sign',p,ticks); nn,_=minus(ev,'M2_1bit_sign',p,ticks)
# Re-tune always positive comparator on train, exactly same 9 candidates.
def tune_variant(run):
    return max(m.candidates('M2_1bit_sign'),key=lambda p: np.mean(-run(train,'M2_1bit_sign',p,ticks)[0]['r_final']-w*run(train,'M2_1bit_sign',p,ticks)[0]['total_ops']))
pt=tune_variant(plus); pm,_=plus(ev,'M2_1bit_sign',pt,ticks)
# Fix probe controller weights, pulses and update schedule; withhold estimate only.
pr=m.tune('local_persistent_obs',train,ticks,w,True); full,_=m.run_batch(ev,'local_persistent_obs',pr,ticks,True); hidden,_=m.run_batch(ev,'local_persistent_obs',pr,ticks,True,True)
# Expanded constant grid, train only. This is a post-hoc comparator.
pc=m.tune('ctrl_tuned_constant',train,ticks,w,expanded=True); cm,_=m.run_batch(ev,'ctrl_tuned_constant',pc,ticks)
# no pulse, same readout schedule and same feature logic as probe-withheld; preserve original accounting separately
ns=dict(vars(m)); exec(source.replace('pulse=1.60*(-x)/(np.linalg.norm(x,axis=1,keepdims=True)+1e-8);','pulse=np.zeros_like(x);'),ns); sham=ns['run_batch']; sm,_=sham(ev,'local_persistent_obs',pr,ticks,True,True)
log=np.array(log)
r={'bit_positive_fraction':float(np.mean(log>0)),'by_regime_positive_fraction':{o:float(np.mean(log[:,i::4]>0)) for i,o in enumerate(m.OBSTRUCTIONS)},'by_consultation_positive_fraction':np.mean(log>0,axis=1).tolist(),'bit_original':m.summarize(mm,b,w),'always_positive_same_params':m.summarize(pp,b,w),'always_negative_same_params':m.summarize(nn,b,w),'always_positive_retuned':m.summarize(pm,b,w),'always_positive_tuned_params':asdict(pt),'expanded_constant':m.summarize(cm,b,w),'expanded_constant_params':asdict(pc),'probe_full':m.summarize(full,b,w),'probe_withheld_same_params_timing_pulses':m.summarize(hidden,b,w),'sham_pulse_withheld_same_params_timing_costs':m.summarize(sm,b,w),'note':'Post-hoc same evaluation seeds; no independent confirmation. Sham keeps the original pulse charges to isolate physical effect.'}
open('audit_controls_results.json','w').write(json.dumps(r,indent=2)+'\n'); print(json.dumps(r,indent=2))
# Additional sham: no physical excitation, but compute the same curvature feature.
ss,sp=sham(ev,'local_persistent_obs',pr,ticks,True,False)
r['sham_pulse_feature_enabled_same_params_timing_costs']=m.summarize(ss,b,w)
r['sham_shadow_max_abs_delta']=float(np.max(np.abs(sp[:,1])))
open('audit_controls_results.json','w').write(json.dumps(r,indent=2)+'\n')
