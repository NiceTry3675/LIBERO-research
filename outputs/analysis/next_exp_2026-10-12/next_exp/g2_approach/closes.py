import sys,pickle,numpy as np,collections; sys.path.insert(0,'.')
import metrics as M
from load import coding
cod=coding()
rows=pickle.load(open('sweep_rows.pkl','rb'))
C=[r for r in rows if r.get('kind')=='close' and not r.get('holding')]
def lab(r):
    if r['task'] in ('put_bottles_dustbin','place_bread_basket'): push=None
    else:
        d,t,o,on,rel,nr=M.LAB[(r['task'],r['ep'],r['turn'],r['k'])]; push=(d>=1 or t>=10)
    empty='closed fully' in r['note']; grasp='something is between' in r['note']
    return empty,grasp,push
print('closes',len(C))
tab=collections.Counter()
for r in C:
    e,g,p=lab(r)
    occ=r.get('occ_n',0)>=3
    tab[('empty' if e else 'grasp' if g else 'other', 'occ' if occ else 'noocc')]+=1
print(tab)
# among occupied closes: offset of the occupied span centre along f vs outcome / push
for name,sel in (('empty',lambda e,g,p:e),('grasp-nopush',lambda e,g,p:g and p is False),('grasp-push',lambda e,g,p:g and p),('empty-push',lambda e,g,p:e and p)):
    v=[r for r in C if sel(*lab(r)) and r.get('occ_n',0)>=3]
    fc=np.array([abs(r['occ_fc']) for r in v]); cf=np.array([abs(r.get('obj_cf',np.nan)) for r in v]); cn=np.array([abs(r.get('obj_cn',np.nan)) for r in v])
    span=np.array([r['occ_fmax']-r['occ_fmin'] for r in v])
    if len(v): print(f'{name:<14} n={len(v)} |occ centre f| med {np.median(fc):.1f} p75 {np.percentile(fc,75):.1f} | |obj cf| med {np.nanmedian(cf):.1f} | |obj cn| med {np.nanmedian(cn):.1f} | occ span med {np.median(span):.1f} | occ_n med {np.median([r["occ_n"] for r in v]):.0f}')
# empty closes without occupancy: near_cell distance
v=[r for r in C if lab(r)[0] and r.get('occ_n',0)<3]
print('empty & no occupancy n',len(v),'near cell med',np.nanmedian([r.get('near_cell',np.nan) for r in v]))
v=[r for r in C if lab(r)[1] and r.get('occ_n',0)<3]
print('grasp & no occupancy n',len(v),'unknown med',np.median([r.get('occ_unknown',0) for r in v]))
