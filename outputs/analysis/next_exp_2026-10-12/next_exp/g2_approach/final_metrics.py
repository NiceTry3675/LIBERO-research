import sys,pickle,numpy as np,json; sys.path.insert(0,'.')
import tune2 as T2
import metrics as M
from load import coding
cod=coding()
rng=np.random.default_rng(0)
def boot(units,fn,B=2000):
    eps=sorted(set((u[0],u[1]) for u in units))
    if not eps: return (np.nan,np.nan)
    byep={e:[u for u in units if (u[0],u[1])==e] for e in eps}
    vals=[]
    for _ in range(B):
        s=[x for i in rng.integers(0,len(eps),len(eps)) for x in byep[eps[i]]]
        if s: vals.append(np.mean([fn(x) for x in s]))
    return (np.percentile(vals,2.5),np.percentile(vals,97.5))
out={}
for mem in ('sweep_rows.pkl','sweep_rows_mem.pkl'):
    rows=pickle.load(open(mem,'rb')); units=T2.turn_units(rows)
    rule=('pen',0.5,False,True)
    for split in ('even','odd','all'):
        sel=lambda ep: split=='all' or (ep%2==0)==(split=='even')
        S=[r for r in rows if r['task'] not in ('put_bottles_dustbin','place_bread_basket') and r.get('kind')=='motion' and not r.get('holding') and sel(r['ep'])]
        P=[r for r in S if M.klass(r)=='pos']; NA=[r for r in S if M.klass(r)=='neg' and M.near(r)<12 and r['z1']<25]
        ND=[r for r in NA if r['dz']<-2]; NS=[r for r in ND if cod[f"{r['task']}#{r['ep']}"]['outcome']=='success']
        U=[u for u in units if sel(u['key'][1])]
        UP=[u for u in U if u['pos']]; UN=[u for u in U if u['neg'] and u['near']]; US=[u for u in UN if u['succ']]
        f=lambda r: T2.flag(r,rule); uf=lambda u: any(T2.flag(r,rule) for r in u['rows'])
        res={'cmd_recall':(sum(map(f,P)),len(P)),'cmd_FA_near':(sum(map(f,NA)),len(NA)),'cmd_FA_near_descent':(sum(map(f,ND)),len(ND)),'cmd_FA_success_descent':(sum(map(f,NS)),len(NS)),
             'turn_recall':(sum(map(uf,UP)),len(UP)),'turn_FA_near':(sum(map(uf,UN)),len(UN)),'turn_FA_success':(sum(map(uf,US)),len(US))}
        if split=='odd':
            res['ci_cmd_recall']=boot([(r['task'],r['ep'],r) for r in P],lambda x:f(x[2]))
            res['ci_cmd_FA_near']=boot([(r['task'],r['ep'],r) for r in NA],lambda x:f(x[2]))
            res['ci_turn_recall']=boot([(u['key'][0],u['key'][1],u) for u in UP],lambda x:uf(x[2]))
            res['ci_turn_FA_near']=boot([(u['key'][0],u['key'][1],u) for u in UN],lambda x:uf(x[2]))
        out[f'{mem}|{split}']=res
        print(mem,split,{k:(f'{v[0]}/{v[1]}={v[0]/max(v[1],1):.2f}' if isinstance(v[0],(int,np.integer)) else f'[{v[0]:.2f},{v[1]:.2f}]') for k,v in res.items()})
json.dump({k:{kk:[float(x) for x in vv] for kk,vv in v.items()} for k,v in out.items()},open('final_metrics.json','w'),indent=1)
