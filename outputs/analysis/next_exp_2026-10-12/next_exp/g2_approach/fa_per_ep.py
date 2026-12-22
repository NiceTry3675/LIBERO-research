import sys,pickle,numpy as np,collections; sys.path.insert(0,'.')
import tune2 as T2
from load import coding
cod=coding()
for mem in ('sweep_rows.pkl','sweep_rows_mem.pkl'):
    rows=pickle.load(open(mem,'rb')); units=T2.turn_units(rows); rule=('pen',0.5,False,True)
    succ=collections.defaultdict(lambda:[0,0,0])
    for u in units:
        if not u['succ']: continue
        k=u['key'][:2]; succ[k][2]+=1
        if u['neg'] and u['near']:
            succ[k][0]+=1
            if any(T2.flag(r,rule) for r in u['rows']): succ[k][1]+=1
    a=np.array(list(succ.values()))
    print(mem,'successful episodes',len(a),'valid turns/ep',a[:,2].mean().round(1),'clean approach turns/ep',a[:,0].mean().round(1),'false warnings/ep mean',a[:,1].mean().round(2),'episodes with >=1 false warning',(a[:,1]>0).sum())
