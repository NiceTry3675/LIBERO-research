import sys,pickle; sys.path.insert(0,'.')
from tune2 import *
rows=pickle.load(open('sweep_rows.pkl','rb')); units=turn_units(rows)
rule=('pen',0.5,False,True)
import collections
C=collections.Counter()
for u in units:
    if not u['pos']: continue
    task,ep,t=u['key']
    fl=any(flag(r,rule) for r in u['rows'])
    # cause guess
    if task in ('put_bottles_dustbin','place_bread_basket'):
        kinds=[(r['command'],round(newv(r,'pf'),1),r.get('unknown_f',0)) for r in u['rows'] if r.get('kind') in ('motion','close')]
        cause='seg-task'
    else:
        ons=[(r,M.LAB[(task,ep,t,r['k'])]) for r in u['rows']]
        first=[(r,l) for r,l in ons if (l[0]>=1 or l[1]>=10) and l[3] and not l[4]]
        r0,l0=first[0]
        cause=r0.get('kind') or 'other'
        if cause=='motion' and r0.get('holding'): cause='holding-arm motion'
        kinds=[(r0['command'],l0[2],round(l0[0],1),round(l0[1]),round(newv(r0,'pf'),1) if r0.get('kind')=='motion' else None,round(r0.get('unknown_f',0),2))]
    C[(cause,fl)]+=1
    if not fl: print('MISS',u['key'],cause,kinds[:4])
print(C)
