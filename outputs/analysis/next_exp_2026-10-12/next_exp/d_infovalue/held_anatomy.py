"""Free analysis: what Gemini's held-phase calls do in successful episodes (B10, B8). No model calls."""
import json, collections, re, statistics as st
from pathlib import Path
COLAB = (Path(__file__).resolve().parents[5]/'outputs/robodawn_colab')
rows = json.load(open('../g3_scale/ep_table.json'))
PRESS = {"click_bell"}
def find_trace(pool, task, ep):
    pats = {'B10': ['robotwin', 'robotwin2'], 'B8': ['rt8b', 'rt8c', 'rt8a'], 'D': ['rt9b']}[pool]
    for vm in pats:
        for p in sorted(COLAB.glob(f'{vm}/*/*/{task}/shard_*/episode_{ep:03d}/trace.json')):
            if 'gateclef' in str(p): continue
            return p
def call_type(rec, task):
    cmds = [c.lower() for c in rec.get("commands") or []]
    res = rec.get("results") or []
    empty = any(r.get("kind") == "gripper" and str(r.get("note", "")).startswith("fingers closed fully") for r in res)
    if not cmds or rec.get("error") or rec.get("parse_error") or any(r.get("ok") is False and r.get("kind") != "done" for r in res) \
            or (empty and task not in PRESS) or any(" home" in c for c in cmds) or rec.get("command_errors"):
        return "retry"
    if any(" gripper " in c for c in cmds):
        return "new"
    return "continuation"
def classify(cmds):
    cmds=[c.strip().lower() for c in cmds]
    if any(' gripper open' in c or c.endswith('gripper open') for c in cmds): return 'release'
    if any(' gripper close' in c for c in cmds): return 'close'
    if any(' rotate ' in c or ' point ' in c for c in cmds): return 'rotate'
    if any(' home' in c for c in cmds): return 'home'
    dx=dy=dz=0.0
    for c in cmds:
        m=re.match(r'(left|right) move ([xyz]) ([+-]?[\d.]+)',c)
        if m:
            v=float(m.group(3))
            if m.group(2)=='x':dx+=v
            elif m.group(2)=='y':dy+=v
            else: dz+=v
    xy=(dx*dx+dy*dy)**.5
    if xy>=5: return 'transport'
    if dz<=-2: return 'descend'
    if dz>=2: return 'lift'
    if not cmds: return 'none'
    if all(c in('wait','done') or c.endswith(' wait') for c in cmds): return 'wait/done'
    return 'fine'
out=collections.Counter(); per_ep=[]; runs=[]
for r in rows:
    if r['pool']=='D' or not r['success']: continue
    p=find_trace(r['pool'],r['task'],r['ep'])
    tr=sorted([t for t in json.loads(p.read_text()) if 'turn' in t], key=lambda t:t['turn'])
    held={'left':False,'right':False}
    n_held=0; n_calls=0; cats=collections.Counter()
    run=None
    for i,t in enumerate(tr):
        if i>0:
            n_calls+=1
            h=any(held.values())
            kind=call_type(tr[i-1],r['task'])
            if h:
                n_held+=1
                c=classify(t.get('commands') or [])
                cats[c]+=1
                out[(r['pool'],'held',kind,c)]+=1
                if run is not None: run['calls'].append((t['turn'],c,kind))
            else:
                out[(r['pool'],'free',kind,classify(t.get('commands') or []))]+=1
        prevheld=any(held.values())
        for c,res in zip(t.get('commands') or [], t.get('results') or []):
            if res.get('kind')!='gripper': continue
            arm='left' if c.strip().lower().startswith('left') else 'right'
            note=str(res.get('note',''))
            if 'between them' in note: held[arm]=True
            elif note.startswith('fingers closed fully') or 'opened' in note: held[arm]=False
        nowheld=any(held.values())
        if not prevheld and nowheld:
            run={'ep':(r['pool'],r['task'],r['ep']),'start':t['turn'],'calls':[]}
        if prevheld and not nowheld and run is not None:
            run['end']=t['turn']; runs.append(run); run=None
    per_ep.append(dict(key=(r['pool'],r['task'],r['ep']),calls=n_calls,held=n_held,cats=dict(cats)))
for pool in ['B10','B8']:
    eps=[e for e in per_ep if e['key'][0]==pool]
    tot=sum(e['calls'] for e in eps); held=sum(e['held'] for e in eps)
    cats=collections.Counter()
    for e in eps: cats.update(e['cats'])
    print(pool,'success eps',len(eps),'non-first calls',tot,'held',held, f"{held/tot:.0%}")
    print('  held call categories', cats.most_common())
    nonretry=collections.Counter()
    for k,v in out.items():
        if k[0]==pool and k[1]=='held' and k[2]!='retry': nonretry[k[3]]+=v
    print('  held non-retry categories', nonretry.most_common(), sum(nonretry.values()))
    hs=[e['held'] for e in eps]
    print('  held calls per success ep: median',st.median(hs),'mean',round(st.mean(hs),2),'max',max(hs))
    # by task
    bt=collections.defaultdict(list)
    for e in eps: bt[e['key'][1]].append((e['held'],e['calls']))
    for k,v in sorted(bt.items()):
        print('   ',k,'n',len(v),'held/calls',sum(a for a,b in v),'/',sum(b for a,b in v))
# run lengths
rl=[len(r['calls']) for r in runs]
print('held runs ending in release (success eps):',len(runs),'calls inside run (after the grasp turn) median',st.median(rl),'dist',collections.Counter(rl).most_common())
json.dump(dict(per_ep=per_ep,runs=runs),open('held_anatomy.json','w'),default=str)
