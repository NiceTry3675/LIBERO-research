"""Free: how many held runs (grasp->release) fall inside the replay-valid prefix of the rt8d replays (branching sample size).
Divergence = first turn-start capture where a fingertip differs >1 cm or a tracked object >1.5 cm from the original trace state."""
import json, collections
from pathlib import Path
RP=(Path(__file__).resolve().parents[6]/'outputs/robodawn_colab/rt8d/replay/eval_baseline')
COLAB=(Path(__file__).resolve().parents[6]/'outputs/robodawn_colab')
rec=json.load(open('dest_commit_R3.json'))
def find_trace(task, ep):
    for vm in ['rt8b','rt8c','rt8a']:
        for p in sorted(COLAB.glob(f'{vm}/*/*/{task}/shard_*/episode_{ep:03d}/trace.json')):
            if 'gateclef' in str(p): continue
            return p
div={}
for d in sorted(RP.glob('*/episode_*')):
    m=json.load(open(d/'meta.json'))
    task=m['task']; ep=m['episode']
    tr={t['turn']:t for t in json.loads(find_trace(task,ep).read_text()) if 'turn' in t}
    first=None
    for c in m['captures']:
        if c['kind']!='turn': continue
        t=tr.get(c['turn'])
        if t is None: continue
        bad=False
        for arm in ('left','right'):
            a=c['state'][arm]['position_cm']; b=t['state'][arm]['position_cm']
            if sum((x-y)**2 for x,y in zip(a,b))**.5>1.0: bad=True
        for k,o in t['state']['objects'].items():
            oc=c['state'].get('objects',{}).get(k)
            if oc is None: continue
            if sum((x-y)**2 for x,y in zip(o['position_cm'],oc['position_cm']))**.5>1.5: bad=True
        if bad: first=c['turn']; break
    last_turn=max(c['turn'] for c in m['captures'] if c['kind']=='turn')
    div[(task,ep)]=(first if first is not None else last_turn+1, m['success'])
cnt=collections.Counter()
for x in rec:
    if x['pool']!='B8': continue
    key=(x['task'],x['ep'])
    if key not in div: cnt[('no_replay',x['success'])]+=1; continue
    D=div[key][0]
    ok = x['E']+1 <= D   # state after release still valid
    okstart = x['S']+1 <= D
    cnt[('valid_full' if ok else ('valid_start' if okstart else 'invalid'), x['success'])]+=1
    if okstart and x['exec_after']>0: cnt[('branchable_with_exec', x['success'])]+=1
print(sorted(cnt.items()))
import statistics
print('median divergence turn', statistics.median(v[0] for v in div.values()), 'n replays', len(div))
