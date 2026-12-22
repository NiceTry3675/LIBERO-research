import sys, pickle, numpy as np
sys.path.insert(0,'.')
from load import *
rows=pickle.load(open('sweep_rows.pkl','rb')); lab=pickle.load(open('cmd_lab.pkl','rb'))
ev=pickle.load(open('cmd_events.pkl','rb'))
for r in rows:
    if r.get('kind')!='motion' or r['task'] in ('put_bottles_dustbin','place_bread_basket'): continue
    d,t,o,on=lab[(r['task'],r['ep'],r['turn'],r['k'])]
    if (d>=1 or t>=10) and on:
        # other arm state
        E=[e for e in ev[(r['task'],r['ep'])] if e['turn']==r['turn'] and e['k']==r['k']][0]
        oth='right' if r['arm']=='left' else 'left'
        ob=E['objs'][o]
        tcp=E['arms_before'][r['arm']]['position_cm']; tcp1=E['arms_after'][r['arm']]['position_cm']; to=E['arms_before'][oth]['position_cm']
        dist_m=min(np.hypot(*(np.array(tcp[:2])-ob['pos_before'][:2])),np.hypot(*(np.array(tcp1[:2])-ob['pos_before'][:2])))
        dist_o=np.hypot(*(np.array(to[:2])-ob['pos_before'][:2]))
        print(f"{'HIT ' if r['pen_f']>1 or r['pen_b']>1 else 'MISS'} {r['task'][:12]:<12} e{r['ep']} t{r['turn']}.{r['k']} {r['command']:<22} {o:<10} d={d:.1f} tilt={t:.0f} pen_f={r['pen_f']:.1f} pen_b={r['pen_b']:.1f} unk={r['unknown_f']:.2f} hold={r['holding']} z0={r['z0']:.1f} z1={r['z1']:.1f} xyMoving={dist_m:.1f} xyOther={dist_o:.1f} otherZ={to[2]-73.3:.1f}")
