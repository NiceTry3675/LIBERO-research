"""Per-command ground-truth disturbance labels from replay command logs (offline labels only)."""
import sys, json, math, pickle
sys.path.insert(0,'.')
from load import *

FIXTURES={'wall'}
def held(st, o, rest_z):
    for arm in ('left','right'):
        a=st[arm]
        if a.get('gripper_real',1)<0.9 and o['position_cm'][2]>rest_z+2 and math.dist(a['position_cm'],o['position_cm'])<15:
            return arm
    return None

def cmd_events(task,ep):
    info=digest_info(task,ep); m=replay_meta(task,ep)
    if m is None or info['replay_valid_turn'] is None: return None
    vt=info['replay_valid_turn']
    caps={c['turn']:c for c in m['captures'] if c['kind']=='turn'}
    rest={}
    out=[]
    prev=None; prevturn=None
    for c in m['command_log']:
        t=c['turn']
        if t>vt: break
        if c['cmd_index']==0 and t in caps:
            prev={'objects':caps[t]['state']['objects'],'left':caps[t]['state']['left'],'right':caps[t]['state']['right']}
        cur={'objects':c['objects'],'left':c['arms']['left'],'right':c['arms']['right']}
        if prev is None:
            prev=cur; continue
        if not rest:
            rest={r:o['position_cm'][2] for r,o in prev['objects'].items()}
        ev={'task':task,'ep':ep,'turn':t,'k':c['cmd_index'],'command':c['command'],'ok':c['ok'],'note':c['note'],
            'arms_before':{a:prev[a] for a in ('left','right')},'arms_after':{a:c['arms'][a] for a in ('left','right')},
            'objs':{}}
        for r,o in c['objects'].items():
            if r in FIXTURES or r not in prev['objects']: continue
            p=prev['objects'][r]
            d=math.dist(o['position_cm'],p['position_cm']); dxy=math.dist(o['position_cm'][:2],p['position_cm'][:2])
            tot,tilt,yaw=rel_angles(o['quat_wxyz'],p['quat_wxyz'])
            # carried: moved together with a closed gripper (co-motion within 1.5 cm)
            carried=None
            for arm in ('left','right'):
                a0=prev[arm]; a1=cur[arm]
                if a0.get('gripper_real',1)<0.9 and a1.get('gripper_real',1)<0.9 and a1.get('gripper_real',1)>0.03:
                    dv=np.subtract(o['position_cm'],p['position_cm']); da=np.subtract(a1['position_cm'],a0['position_cm'])
                    if np.linalg.norm(da)>0.5 and np.linalg.norm(dv-da)<1.5 and math.dist(a0['position_cm'][:2],p['position_cm'][:2])<20: carried=arm
            ev['objs'][r]={'carried':carried,'d':d,'dxy':dxy,'dtilt':tilt,'dyaw':yaw,'dtot':tot,'held_before':held(prev,p,rest.get(r,p['position_cm'][2])),
                           'held_after':held(cur,o,rest.get(r,p['position_cm'][2])),'pos_before':p['position_cm'],'pos_after':o['position_cm'],
                           'quat_before':p['quat_wxyz'],'model':p.get('model')}
        out.append(ev)
        prev=cur
    return out

if __name__=='__main__':
    allev={}
    for task in TASKS:
        for ep in range(10):
            try:
                e=cmd_events(task,ep)
            except FileNotFoundError:
                e=None
            allev[(task,ep)]=e
    pickle.dump(allev,open('cmd_events.pkl','wb'))
    n=sum(len(v) for v in allev.values() if v); print('episodes with events',sum(1 for v in allev.values() if v),'commands',n)
