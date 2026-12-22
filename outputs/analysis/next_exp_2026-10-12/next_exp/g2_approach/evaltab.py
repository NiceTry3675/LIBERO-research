"""Turn-level and command-level table: code features (sweep_rows.pkl) + labels (cmd_events.pkl, seg_track.pkl)."""
import sys, pickle, math, numpy as np
sys.path.insert(0,'.')
from load import *
rows=pickle.load(open('sweep_rows.pkl','rb'))
ev=pickle.load(open('cmd_events.pkl','rb'))
seg=pickle.load(open('seg_track.pkl','rb'))
cod=coding()
NOGT={'put_bottles_dustbin','place_bread_basket'}
FIXED_SKIP=set()   # count fixtures too (scale, shoe_box, dustbin, scanner, basket, mat) -- a pushed fixture is a contact

def cmd_label(e, prev_e):
    """max displacement / tilt of objects not carried, during this command; 'release' motions excluded."""
    best=(0.0,0.0,None); 
    cmd=e['command']
    if 'gripper 1' in cmd: return None   # release: object motion is the drop
    if prev_e is not None and 'gripper 1' in prev_e['command']: return None  # settling after a release
    for r,o in e['objs'].items():
        if o['held_before'] or o['held_after']: continue
        if o['model'] in ('box',) and r=='target_block': pass
        sc=(o['d'],o['dtilt'],r)
        if o['d']>best[0] or o['dtilt']>best[1]: best=(max(best[0],o['d']),max(best[1],o['dtilt']),r)
    return best

T={}   # (task,ep,turn) -> dict
cmdtab=[]
for (task,ep),E in ev.items():
    if not E: continue
    # rest state per object before each command
    lastmove={}
    prev=None
    for e in E:
        lab=cmd_label(e,prev)
        key=(task,ep,e['turn'])
        d=T.setdefault(key,{'task':task,'ep':ep,'turn':e['turn'],'pos':False,'neg':True,'amb':False,'onset':False,'objs':set(),'release':False})
        if lab is None:
            d['release']=True
        else:
            dd,tt,r=lab
            if dd>=1.0 or tt>=10:
                d['pos']=True; d['neg']=False; d['objs'].add(r)
                # onset: the object was at rest before (last motion of this object > 1 command ago and small)
                o=e['objs'][r]
                if lastmove.get(r,(0,0))[0]<0.3 and lastmove.get(r,(0,0))[1]<2: d['onset']=True
            elif dd>=0.5 or tt>=5:
                d['neg']=False; d['amb']=True
        for r,o in e['objs'].items(): lastmove[r]=(o['d'],o['dtilt'])
        cmdtab.append({'task':task,'ep':ep,'turn':e['turn'],'k':e['k'],'lab':lab,'command':e['command']})
        prev=e
# seg-labelled tasks: turn-level from seg tracks (bottle/bread); thresholds looser for occlusion noise
for (task,ep),R in seg.items():
    vt=digest_info(task,ep)['replay_valid_turn']
    turns=[r for r in R if r['kind']=='turn']
    for a,b in zip(turns,turns[1:]):
        if a['turn']>vt: break
        key=(task,ep,a['turn'])
        if key not in T: continue
        d=T[key]
        for oid,oa in a['objs'].items():
            ob=b['objs'].get(oid)
            if oa is None or ob is None: continue
            held=(oa['top']-73.3>oa['ext'][2]+1.5) or (ob['cen'][2]-oa['cen'][2]>2.5)   # lifted -> carried
            if held: continue
            dd=math.dist(oa['cen'],ob['cen']); tt=abs(ob['tilt']-oa['tilt'])
            if dd>=2.0 or tt>=15:
                d['pos']=True; d['neg']=False; d['objs'].add(f'seg{oid}'); d['onset']=True if dd<30 else d['onset']
            elif dd>=1.0 or tt>=8:
                if not d['pos']: d['neg']=False; d['amb']=True
# attach features
for r in rows:
    key=(r['task'],r['ep'],r['turn'])
    if key not in T: continue
    d=T[key]
    d.setdefault('cmds',[]).append(r)
pickle.dump((T,cmdtab),open('evaltab.pkl','wb'))
import collections
print('turns',len(T),'pos',sum(d['pos'] for d in T.values()),'onset',sum(d['pos'] and d['onset'] for d in T.values()),'neg',sum(d['neg'] for d in T.values()),'amb',sum(d['amb'] for d in T.values()))
