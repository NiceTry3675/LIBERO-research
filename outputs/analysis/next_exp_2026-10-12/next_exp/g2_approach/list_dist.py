import sys,pickle; sys.path.insert(0,'.')
from load import *
ev=pickle.load(open('cmd_events.pkl','rb')); cod=coding()
def disturbed(o): return (o['d']>=1.0 or o['dtilt']>=10) and not o['held_before']
for (task,ep),E in sorted(ev.items()):
    if not E: continue
    k=f'{task}#{ep}'; c=cod[k]
    J={j['type']:j for j in c['judgments']}
    tag=f"{c['outcome'][:4]} dec={c.get('decisive_judgment')} dt={c.get('decisive_turn')} col={J['collision_risk']['ceiling']}@{J['collision_risk']['turn']} ali={J['alignment']['ceiling']}@{J['alignment']['turn']}" if c['outcome']=='failure' else 'SUCC'
    lines=[]
    for e in E:
        for r,o in e['objs'].items():
            if disturbed(o):
                lines.append(f"   t{e['turn']}.{e['k']} {e['command']:<24} {r:<14} d={o['d']:.1f} tilt={o['dtilt']:.0f} yaw={o['dyaw']:.0f} {'held_after' if o['held_after'] else ''} {e['note'][:50]}")
    print(k, tag, 'valid<=',digest_info(task,ep)['replay_valid_turn'])
    for l in lines[:14]: print(l)
