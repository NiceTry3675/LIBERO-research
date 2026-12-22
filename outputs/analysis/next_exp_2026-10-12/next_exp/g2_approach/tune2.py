"""Rule tuning on even episodes, report on odd. Command level (tasks with GT poses) and turn level (all tasks;
bottle/bread labels from segmentation tracks)."""
import sys, os, pickle, math, numpy as np, itertools, collections
sys.path.insert(0,'.')
import metrics as M
from load import *
cod=coding()
seg=pickle.load(open('seg_track.pkl','rb'))
def newv(r,key):
    v0=r.get(key+'0',-99); vm=r.get(key+'max',-99)
    return vm if v0<=0 else vm-v0
def flag(r,rule):
    feat,m,base,delta=rule
    if r.get('kind')!='motion' or r.get('holding'): return False
    kf={'pen':'pf','intr':'if'}[feat]; kb={'pen':'pb','intr':'ib'}[feat]
    vf=newv(r,kf) if delta else r.get(kf+'max',-99); vb=newv(r,kb) if delta else r.get(kb+'max',-99)
    return vf>m or (base and vb>m)
# ---- turn-level labels
def seg_turn_labels():
    out={}
    for (task,ep),R in seg.items():
        vt=digest_info(task,ep)['replay_valid_turn']
        turns=[r for r in R if r['kind']=='turn']
        lastd={}
        for a,b in zip(turns,turns[1:]):
            if a['turn']>vt: break
            pos=False; neg=True; cen=[]
            for oid,oa in a['objs'].items():
                ob=b['objs'].get(oid)
                if oa is None or ob is None: neg=False; continue
                cen.append(oa['cen'])
                lifted=(oa['cen'][2]-oa['ext'][2]/2-73.3>2.0) or (ob['cen'][2]-oa['cen'][2]>2.5) or (ob['cen'][2]<60)
                if lifted: continue
                dd=math.dist(oa['cen'],ob['cen']); tt=abs(ob['tilt']-oa['tilt'])
                rest=lastd.get(oid,0)<1.0
                if (dd>=2.0 or tt>=15):
                    neg=False
                    if rest: pos=True
                elif dd>=1.0 or tt>=8: neg=False
                lastd[oid]=dd
            out[(task,ep,a['turn'])]=(pos,neg,cen)
    return out
SEGL=seg_turn_labels()
def turn_units(rows):
    by=collections.defaultdict(list)
    for r in rows: by[(r['task'],r['ep'],r['turn'])].append(r)
    units=[]
    for key,rs in by.items():
        task,ep,t=key
        if task in ('put_bottles_dustbin','place_bread_basket'):
            if key not in SEGL: continue
            pos,neg,cen=SEGL[key]
            # approach: a non-holding arm ends below 25 cm within 12 cm of a tracked object
            near=any(r.get('kind')=='motion' and not r.get('holding') and r['z1']<25 and any(math.dist(c[:2],[0,0])>=0 for c in cen) for r in rs)
            near=False
            ev=pickle_ev.get((task,ep))
            for r in rs:
                if r.get('kind')!='motion' or r.get('holding'): continue
                E=[e for e in ev if e['turn']==t and e['k']==r['k']][0]
                p=E['arms_after'][r['arm']]['position_cm']
                if r['z1']<25 and any(math.dist(p[:2],c[:2])<12 for c in cen): near=True
        else:
            labs=[M.LAB[(task,ep,t,r['k'])] for r in rs]
            pos=any((d>=1 or tt>=10) and on and not rel for d,tt,o,on,rel,nr in labs)
            neg=all((d<0.5 and tt<5) or rel for d,tt,o,on,rel,nr in labs)
            near=any(r.get('kind')=='motion' and not r.get('holding') and M.near(r)<12 and r['z1']<25 for r in rs)
        units.append({'key':key,'pos':pos,'neg':neg and not pos,'near':near,'rows':rs,'succ':cod[f'{task}#{ep}']['outcome']=='success'})
    return units
pickle_ev=pickle.load(open('cmd_events.pkl','rb'))
RULES=[(feat,m,base,delta) for feat in ('pen','intr') for m in (0,0.5,1,1.5,2,3) for base in (False,True) for delta in (True,False)]
def evaluate(rows,units,rule,split):
    sel=lambda ep: split=='all' or (ep%2==0)==(split=='even')
    S=[r for r in rows if r['task'] not in ('put_bottles_dustbin','place_bread_basket') and r.get('kind')=='motion' and not r.get('holding') and sel(r['ep'])]
    P=[r for r in S if M.klass(r)=='pos']; NA=[r for r in S if M.klass(r)=='neg' and M.near(r)<12 and r['z1']<25]
    ND=[r for r in NA if r['dz']<-2]
    U=[u for u in units if sel(u['key'][1])]
    UP=[u for u in U if u['pos']]; UN=[u for u in U if u['neg'] and u['near']]; US=[u for u in UN if u['succ']]
    uf=lambda u: any(flag(r,rule) for r in u['rows'])
    return dict(c_rec=np.mean([flag(r,rule) for r in P]),c_fa=np.mean([flag(r,rule) for r in NA]),c_fad=np.mean([flag(r,rule) for r in ND]),
                t_rec=np.mean([uf(u) for u in UP]),t_fa=np.mean([uf(u) for u in UN]),t_fas=np.mean([uf(u) for u in US]),
                nP=len(P),nNA=len(NA),nND=len(ND),nUP=len(UP),nUN=len(UN),nUS=len(US))
if __name__=='__main__':
    out=[]
    for mem in ('sweep_rows.pkl','sweep_rows_mem.pkl'):
        rows=pickle.load(open(mem,'rb')); units=turn_units(rows)
        for rule in RULES:
            e=evaluate(rows,units,rule,'even'); o=evaluate(rows,units,rule,'odd'); a=evaluate(rows,units,rule,'all')
            out.append((mem,rule,e,o,a))
    pickle.dump(out,open('tune2.pkl','wb'))
    # selection on EVEN: maximise turn-level recall - FA (Youden)
    best=sorted(out,key=lambda x:-(x[2]['t_rec']-x[2]['t_fa']))[:10]
    for mem,rule,e,o,a in best:
        print(f"{mem[:14]:<14} {rule} | EVEN turn rec {e['t_rec']:.2f} FA {e['t_fa']:.3f} FAsucc {e['t_fas']:.3f} cmd rec {e['c_rec']:.2f} FA {e['c_fa']:.3f} | ODD turn rec {o['t_rec']:.2f} ({o['nUP']}) FA {o['t_fa']:.3f} ({o['nUN']}) FAsucc {o['t_fas']:.3f} ({o['nUS']}) cmd rec {o['c_rec']:.2f} ({o['nP']}) FA {o['c_fa']:.3f} FAdesc {o['c_fad']:.3f}")
