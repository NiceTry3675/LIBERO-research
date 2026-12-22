import sys; sys.path.insert(0,'.')
from metrics import *
from hm import *
S=[r for r in GT if klass(r)=='neg' and near(r)<12 and r['z1']<25 and flag(r,1)]
for r in S:
    d,t,o,on,rel,nr=LAB[(r['task'],r['ep'],r['turn'],r['k'])]
    H,cap=turn_hm(r['task'],r['ep'],r['turn'])
    print(f"{cod[r['task']+'#'+str(r['ep'])]['outcome'][:4]} {r['task'][:14]:<14} e{r['ep']} t{r['turn']}.{r['k']} {r['command']:<22} hold={r['holding']} pen_f={r['pen_f']:.1f} pen_b={r['pen_b']:.1f} h={r['h_f']} z1={r['z1']:.1f} d={d:.2f} tilt={t:.1f} near={nr:.1f} note={r['note'][:40]}")
