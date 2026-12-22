import sys, os, pickle, numpy as np, itertools
sys.path.insert(0,'.')
import metrics as M
from load import coding
cod=coding()
def newpen(r,part,tag):
    p0=r.get(f'p{part}0{tag}',-99); pm=r.get(f'p{part}max{tag}',-99)
    return pm if p0<=0 else pm-p0
def flag(r,m,tag='',base=True,delta=True):
    if delta:
        return newpen(r,'f',tag)>m or (base and newpen(r,'b',tag)>m)
    return r.get('pfmax'+tag,-99)>m or (base and r.get('pbmax'+tag,-99)>m)
def sets(rows,split):
    S=[r for r in rows if r['task'] not in ('put_bottles_dustbin','place_bread_basket') and r.get('kind')=='motion' and not r['holding']
       and (split=='all' or (r['ep']%2==0)==(split=='even'))]
    P=[r for r in S if M.klass(r)=='pos']; N=[r for r in S if M.klass(r)=='neg']
    NA=[r for r in N if M.near(r)<12 and r['z1']<25]; ND=[r for r in NA if r['dz']<-2]
    NS=[r for r in N if cod[f"{r['task']}#{r['ep']}"]['outcome']=='success' and r['dz']<-2 and M.near(r)<12]
    return P,N,NA,ND,NS
res=[]
for mem in ('sweep_rows.pkl','sweep_rows_mem.pkl'):
    rows=pickle.load(open(mem,'rb'))
    for tag,base,delta,m in itertools.product(('','_s0.75','_s1.5'),(True,False),(True,False),(0,0.5,1,1.5,2,3)):
        out={}
        for split in ('even','odd','all'):
            P,N,NA,ND,NS=sets(rows,split)
            out[split]=(np.mean([flag(r,m,tag,base,delta) for r in P]),np.mean([flag(r,m,tag,base,delta) for r in NA]),np.mean([flag(r,m,tag,base,delta) for r in ND]),np.mean([flag(r,m,tag,base,delta) for r in NS]),len(P),len(NA),len(ND),len(NS))
        res.append((mem,tag,base,delta,m,out))
# choose on even: maximize recall - FA_near
best=sorted(res,key=lambda x:-(x[5]['even'][0]-x[5]['even'][1]))[:12]
for mem,tag,base,delta,m,out in best:
    e,o=out['even'],out['odd']
    print(f"{mem[:15]:<15} shrink={tag or '0':<6} base={base!s:<5} delta={delta!s:<5} m={m:<4} | EVEN rec {e[0]:.2f} FAnear {e[1]:.3f} FAdesc {e[2]:.3f} FAsucc {e[3]:.3f} (P{e[4]} N{e[5]}) | ODD rec {o[0]:.2f} FAnear {o[1]:.3f} FAdesc {o[2]:.3f} FAsucc {o[3]:.3f} (P{o[4]} N{o[5]} D{o[6]} S{o[7]})")
pickle.dump(res,open('tune_res.pkl','wb'))
