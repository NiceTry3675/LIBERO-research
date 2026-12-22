import sys,pickle,numpy as np; sys.path.insert(0,'.')
import metrics as M
rows=pickle.load(open('sweep_rows.pkl','rb'))
C=[r for r in rows if r.get('kind')=='close' and not r.get('holding') and ('closed fully' in r['note'] or 'something is between' in r['note'])]
def auc(pos,neg):
    pos=np.array(pos);neg=np.array(neg)
    return ((pos[:,None]>neg[None,:]).mean()+0.5*(pos[:,None]==neg[None,:]).mean())
def score(r):  # higher = more likely empty: low occupancy, off-centre
    return -r.get('occ_n',0)
for split in ('even','odd'):
    S=[r for r in C if (r['ep']%2==0)==(split=='even')]
    E=[score(r) for r in S if 'closed fully' in r['note']]; G=[score(r) for r in S if 'something is between' in r['note']]
    print(split,'n empty',len(E),'grasp',len(G),'AUC occupancy->empty %.2f'%auc(E,G))
# threshold tuned on even
S=[r for r in C if r['ep']%2==0]
best=None
for T in (0,3,25,50,100,150,200,300,400,500):
    tp=np.mean([r.get('occ_n',0)<=T for r in S if 'closed fully' in r['note']]); fp=np.mean([r.get('occ_n',0)<=T for r in S if 'something is between' in r['note']])
    print(' even T',T,'recall empty %.2f'%tp,'false flag on grasps %.2f'%fp)
O=[r for r in C if r['ep']%2==1]
for T in (3,100,200):
    tp=np.mean([r.get('occ_n',0)<=T for r in O if 'closed fully' in r['note']]); fp=np.mean([r.get('occ_n',0)<=T for r in O if 'something is between' in r['note']])
    print(' odd T',T,'recall empty %.2f'%tp,'false flag on grasps %.2f'%fp, 'n',sum('closed fully' in r['note'] for r in O),sum('something' in r['note'] for r in O))
