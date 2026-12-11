"""Exploratory post-pilot controls; no confirmatory claim."""
import json, pathlib, types
import numpy as np
import run_obstruction_v03 as m
# Identical persistent computation, executed locally with same packet and gains.
# Retain the supplied controller's full numerical behavior, change only accounting.
import inspect
src=inspect.getsource(m.run_episode).replace("elif mode=='assisted_persistent_helper':", "elif mode in ('assisted_persistent_helper','ctrl_local_persistent'):")
src=src.replace("ledger.packet_tx_ops+=pkt_ops+enc_ops; z0[3:]=.65*persistent_acc; z_out,dyn_ops=nonlinear_gain_law(z0,8); persistent_acc=z_out[3:].copy(); ledger.helper_ops+=dyn_ops; alpha_new,beta_new,dec_ops=decode_gains(z_out); ledger.return_ops+=dec_ops+6", "z0[3:]=.65*persistent_acc; z_out,dyn_ops=nonlinear_gain_law(z0,8); persistent_acc=z_out[3:].copy(); alpha_new,beta_new,dec_ops=decode_gains(z_out)\n                if mode=='ctrl_local_persistent': ledger.source_ops+=enc_ops+dyn_ops+dec_ops\n                else: ledger.packet_tx_ops+=pkt_ops+enc_ops; ledger.helper_ops+=dyn_ops; ledger.return_ops+=dec_ops+6")
ns=dict(vars(m)); exec(src,ns); run=ns['run_episode']
rows=[]
for seed in range(300,324):
    for obs in m.OBSTRUCTIONS:
        b,_,_=m.run_episode(seed,obs,'L0_none','ctrl_source_only',180)
        l,lp,_=m.run_episode(seed,obs,'L4_temp_probe','ctrl_local_equivalent',180)
        h,hp,_=m.run_episode(seed,obs,'L4_temp_probe','assisted_stateless_helper',180)
        p,pp,_=run(seed,obs,'L4_temp_probe','assisted_persistent_helper',180)
        q,qp,_=run(seed,obs,'L4_temp_probe','ctrl_local_persistent',180)
        assert l['r_final']==h['r_final'] and l['auc']==h['auc'] and lp==hp
        assert p['r_final']==q['r_final'] and p['auc']==q['auc'] and pp==qp
        orig,_,_=m.run_episode(seed,obs,'L4_temp_probe','assisted_persistent_helper',180); assert orig==p
        row={'seed':seed,'obstruction':obs,'r_final':q['r_final'],'auc':q['auc'],'inc_cost':q['cost_equal_ops']-b['cost_equal_ops'],'net_final':b['r_final']-q['r_final']-(q['cost_equal_ops']-b['cost_equal_ops']),'net_auc':b['auc']-q['auc']-(q['cost_equal_ops']-b['cost_equal_ops'])}
        rows.append(row)
summary={k:float(np.mean([r[k] for r in rows])) for k in ('r_final','auc','inc_cost','net_final','net_auc')}
by_obs={o:{k:float(np.mean([r[k] for r in rows if r['obstruction']==o])) for k in ('net_final','net_auc')} for o in m.OBSTRUCTIONS}
# Same-state counterfactual probe response vs reported feature.
probe_rows=[]
from copy import deepcopy
for seed in range(300,324):
    for obs in m.OBSTRUCTIONS:
        source=m.ContinuousOscillatorSource(seed,obs)
        for t in range(1,26):
            if t==25:
                r_pre=source.residual(); twin=deepcopy(source); r_probe,_=source.step(.32); r_no,_=twin.step(); geom=(r_pre*r_pre+(.32*.08)**2)**.5-r_pre
                probe_rows.append({'obstruction':obs,'feature':abs(r_probe-r_pre-geom),'paired_delta':abs(r_probe-r_no)})
            else: source.step()
probe_summary={o:{k:float(np.mean([r[k] for r in probe_rows if r['obstruction']==o])) for k in ('feature','paired_delta')} for o in m.OBSTRUCTIONS}
result={'status':'post-hoc exploratory controls on same seeds','n_pairs':len(rows),'exact_stateless_equivalence':True,'exact_persistent_equivalence':True,'local_persistent':summary,'local_persistent_by_obstruction':by_obs,'first_consult_probe_diagnostic':probe_summary,'rows':rows}
pathlib.Path('audit_controls_results.json').write_text(json.dumps(result,indent=2))
print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))
