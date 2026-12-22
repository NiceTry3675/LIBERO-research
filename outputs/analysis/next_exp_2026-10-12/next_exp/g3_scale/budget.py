import json, collections
import numpy as np
rows = json.load(open('ep_table.json'))
from pathlib import Path as _Path; _REPO = str(_Path(__file__).resolve().parents[5])
cod = json.load(open(_REPO+'/outputs/analysis/failure_ceiling/coding.json'))['post_skeptic']
for pool in ('B10', 'B8', 'D'):
    rs = [r for r in rows if r['pool'] == pool]
    print(pool)
    for lo, hi in [(1, 10), (11, 20), (21, 30), (31, 40), (41, 45)]:
        alive = [r for r in rs if r['turns'] >= lo]
        succ = [r for r in alive if r['success'] and lo <= r['turns'] <= hi]
        fell = [r for r in alive if not r['success'] and r['reason'] != 'max_turns' and lo <= r['turns'] <= hi]
        print(f"   turns {lo:2d}-{hi:2d}: alive {len(alive):3d}, succeed in window {len(succ):2d} ({len(succ)/max(1,len(alive)):.1%}), other ends {len(fell)}")
    mt = [r for r in rs if r['reason'] == 'max_turns']
    print('   max_turns failures', len(mt), '| step use of those: max', max(r['steps']/r['step_limit'] for r in mt))
    # per-success step use
    s = [r for r in rs if r['success']]
    print('   success steps/limit: median %.2f max %.2f; failures max %.2f' % (np.median([r['steps']/r['step_limit'] for r in s]),
          max(r['steps']/r['step_limit'] for r in s), max(r['steps']/r['step_limit'] for r in rs if not r['success'])))
# decisive turn of B8 failures that ran to max_turns
dec = []
for k, v in cod.items():
    if v['outcome'] != 'failure':
        continue
    r = next(x for x in rows if x['pool'] == 'B8' and x['task'] == v['task'] and x['ep'] == v['episode'])
    dec.append((r['reason'], v.get('decisive_turn'), v['primary_cause'], v['end_state'].get('off_table'), v['end_state'].get('toppled')))
mt = [d for d in dec if d[0] == 'max_turns']
dt = [d[1] for d in mt if isinstance(d[1], int)]
print('B8 max_turns failures', len(mt), 'decisive turn median', np.median(dt), 'quartiles', np.percentile(dt, [25, 75]),
      '<=10:', sum(x <= 10 for x in dt), '<=20:', sum(x <= 20 for x in dt), '>30:', sum(x > 30 for x in dt), 'missing', len(mt) - len(dt))
print(collections.Counter(d[2] for d in mt))
print('late decisive (>30):', [(d[1], d[2]) for d in mt if isinstance(d[1], int) and d[1] > 30])
