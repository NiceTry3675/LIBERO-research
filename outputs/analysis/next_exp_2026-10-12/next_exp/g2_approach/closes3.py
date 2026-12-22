import sys,pickle,numpy as np; sys.path.insert(0,'.')
rows=pickle.load(open('sweep_rows.pkl','rb'))
C=[r for r in rows if r.get('kind')=='close' and not r.get('holding') and ('closed fully' in r['note'] or 'something is between' in r['note'])]
def dc(r):
    if r.get('occ_n',0)<=100: return 99.0
    if 'obj_cf' not in r: return 50.0
    # offset of the object's footprint centroid; along the long axis only the part beyond a quarter of the extent counts
    cf=abs(r['obj_cf']); cn=abs(r['obj_cn'])
    cn_ex=max(0,cn-max(0,r['obj_ext_n']/2-3.5))   # long objects: allow off-centre along n up to ext/2-3.5
    cf_ex=max(0,cf-max(0,r['obj_ext_f']/2-3.5))
    return float(np.hypot(cf_ex,cn_ex))
def auc(p,n):
    p=np.array(p);n=np.array(n); return ((p[:,None]>n[None,:]).mean()+0.5*(p[:,None]==n[None,:]).mean())
for split in ('even','odd'):
    S=[r for r in C if (r['ep']%2==0)==(split=='even')]
    E=[dc(r) for r in S if 'closed fully' in r['note']]; G=[dc(r) for r in S if 'something' in r['note']]
    print(split,'AUC',round(auc(E,G),2),'n',len(E),len(G))
    for X in (1.0,1.5,2.0,2.5,3.0):
        print('   X',X,'recall empty %.2f'%np.mean([v>X for v in E]),'false flag grasps %.2f'%np.mean([v>X for v in G]))
