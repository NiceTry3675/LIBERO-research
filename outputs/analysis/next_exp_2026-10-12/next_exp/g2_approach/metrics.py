import sys, os, pickle, math, numpy as np, collections
sys.path.insert(0,'.')
from load import *
ROWS=os.environ.get('ROWS','sweep_rows_mem.pkl')
rows=pickle.load(open(ROWS,'rb')); ev=pickle.load(open('cmd_events.pkl','rb'))
cod=coding()
def labels():
    lab={}
    for (task,ep),E in ev.items():
        if not E: continue
        prev=None; last={}
        for e in E:
            best=[0,0,None,False]
            rel='gripper 1' in e['command'] or (prev is not None and 'gripper 1' in prev['command'])
            near=99
            arm=e['command'].split()[0]
            for r,o in e['objs'].items():
                if o['held_before'] or o['held_after'] or o.get('carried'): continue
                if arm in ('left','right'):
                    for st in (e['arms_before'][arm],e['arms_after'][arm]):
                        near=min(near,math.dist(st['position_cm'][:2],o['pos_before'][:2]) if st['position_cm'][2]-o['pos_before'][2]<30 else 99)
                if rel: continue
                rest=last.get(r,(0,0)); onset=rest[0]<0.3 and rest[1]<2
                if o['d']>=1 or o['dtilt']>=10:
                    if o['d']>best[0] or o['dtilt']>best[1]: best=[max(o['d'],best[0]),max(o['dtilt'],best[1]),r,onset or best[3]]
                else:
                    best[0]=max(best[0],o['d']); best[1]=max(best[1],o['dtilt'])
            lab[(task,ep,e['turn'],e['k'])]=(best[0],best[1],best[2],best[3],rel,near)
            for r,o in e['objs'].items(): last[r]=(o['d'],o['dtilt'])
            prev=e
    return lab
LAB=labels()
def klass(r):
    d,t,o,on,rel,near=LAB[(r['task'],r['ep'],r['turn'],r['k'])]
    if rel: return 'release'
    if d>=1 or t>=10: return 'pos' if on else 'pos_cont'
    if d<0.5 and t<5: return 'neg'
    return 'amb'
def near(r): return LAB[(r['task'],r['ep'],r['turn'],r['k'])][5]
def flag(r,m,base=True): return (r.get('pen_f',-99)>m) or (base and r.get('pen_b',-99)>m)
GT=[r for r in rows if r['task'] not in ('put_bottles_dustbin','place_bread_basket') and r.get('kind')=='motion']
if __name__=='__main__':
    for split in ('even','odd','all'):
        S=[r for r in GT if split=='all' or (r['ep']%2==0)==(split=='even')]
        P=[r for r in S if klass(r)=='pos']; N=[r for r in S if klass(r)=='neg']; NA=[r for r in N if near(r)<12 and r['z1']<25]
        ND=[r for r in NA if r['dz']<-2]
        NS=[r for r in N if cod[f"{r['task']}#{r['ep']}"]['outcome']=='success' and r['dz']<-2 and near(r)<12]
        print(f'--- {split}: pos onset {len(P)}, neg clean {len(N)}, neg near-object {len(NA)}, near descents {len(ND)}, descents in successes {len(NS)}')
        for m in (0,0.5,1,1.5,2,3,4):
            rec=np.mean([flag(r,m) for r in P]); fa=np.mean([flag(r,m) for r in N]); fan=np.mean([flag(r,m) for r in NA]); fad=np.mean([flag(r,m) for r in ND]); fas=np.mean([flag(r,m) for r in NS]) if NS else float('nan')
            print(f'  m={m:<4} recall {rec:.2f}  FA all {fa:.3f}  FA near {fan:.3f}  FA near-descent {fad:.3f}  FA success-descent {fas:.3f}')
