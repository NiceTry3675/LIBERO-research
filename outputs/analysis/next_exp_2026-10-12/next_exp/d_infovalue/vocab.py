import json, collections, sys
from pathlib import Path
sys.path.insert(0,'.')
COLAB = (Path(__file__).resolve().parents[5]/'outputs/robodawn_colab')
rows = json.load(open('../g3_scale/ep_table.json'))
def find_trace(pool, task, ep):
    pats = {'B10': ['robotwin', 'robotwin2'], 'B8': ['rt8b', 'rt8c', 'rt8a'], 'D': ['rt9b']}[pool]
    for vm in pats:
        for p in sorted(COLAB.glob(f'{vm}/*/*/{task}/shard_*/episode_{ep:03d}/trace.json')):
            if 'gateclef' in str(p): continue
            return p
voc = collections.Counter(); notes=collections.Counter()
for r in rows:
    p = find_trace(r['pool'], r['task'], r['ep'])
    tr = [t for t in json.loads(p.read_text()) if 'turn' in t]
    for t in tr:
        for c in t.get('commands') or []:
            w = c.strip().lower().split()
            voc[' '.join(x for x in w[:3] if not any(ch.isdigit() for ch in x))] += 1
        for res in t.get('results') or []:
            if res.get('kind')=='gripper': notes[str(res.get('note',''))[:50]]+=1
print(voc.most_common(60))
print(notes.most_common(30))
