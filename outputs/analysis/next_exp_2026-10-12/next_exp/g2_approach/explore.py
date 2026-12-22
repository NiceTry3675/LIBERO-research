import sys, pickle, numpy as np, collections
sys.path.insert(0,'.')
from load import *
rows=pickle.load(open('sweep_rows.pkl','rb'))
ev=pickle.load(open('cmd_events.pkl','rb'))
# command-level labels for GT tasks
lab={}
for (task,ep),E in ev.items():
    if not E: continue
    prev=None; last={}
    for e in E:
        best=(0,0,None,False)
        if 'gripper 1' not in e['command'] and not (prev and 'gripper 1' in prev['command']):
            for r,o in e['objs'].items():
                if o['held_before'] or o['held_after']: continue
                rest=last.get(r,(0,0)); onset=rest[0]<0.3 and rest[1]<2
                if (o['d'],o['dtilt'])>(best[0],best[1]) or o['d']>best[0] or o['dtilt']>best[1]:
                    best=(max(o['d'],best[0]),max(o['dtilt'],best[1]),r,onset or best[3])
        lab[(task,ep,e['turn'],e['k'])]=best
        for r,o in e['objs'].items(): last[r]=(o['d'],o['dtilt'])
        prev=e
M=[r for r in rows if r.get('kind')=='motion' and r['task'] not in ('put_bottles_dustbin','place_bread_basket')]
def cls(r):
    d,t,o,on=lab[(r['task'],r['ep'],r['turn'],r['k'])]
    if d>=1 or t>=10: return 'pos_onset' if on else 'pos_cont'
    if d<0.5 and t<5: return 'neg'
    return 'amb'
C=collections.defaultdict(list)
for r in M: C[cls(r)].append(r)
for k,v in C.items():
    pf=np.array([x['pen_f'] for x in v]); pb=np.array([x['pen_b'] for x in v])
    print(k,len(v),'pen_f>0: %.2f >1: %.2f >2: %.2f | pen_b>0: %.2f >1: %.2f | either>1 %.2f'%((pf>0).mean(),(pf>1).mean(),(pf>2).mean(),(pb>0).mean(),(pb>1).mean(),((pf>1)|(pb>1)).mean()))
pickle.dump(lab,open('cmd_lab.pkl','wb'))
# how many negative commands are "near objects" (some clearance < 5 cm)
neg=C['neg']
print('neg with pen_f>-5', np.mean([x['pen_f']>-5 for x in neg]), 'n', sum(x['pen_f']>-5 for x in neg))
