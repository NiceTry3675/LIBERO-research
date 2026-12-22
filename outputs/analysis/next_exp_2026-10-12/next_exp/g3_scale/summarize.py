import json, sys, statistics as st, collections
import numpy as np
rows = json.load(open(sys.argv[1]))


def q(xs, f=np.mean):
    xs = [x for x in xs if x is not None]
    return round(float(f(xs)), 3) if xs else None


def block(name, rs):
    if not rs:
        return
    n = len(rs)
    tot_calls = sum(r['calls'] for r in rs)
    tot_cost = sum(r['cost_std'] for r in rs)
    tot_ptok = sum(r['ptok'] for r in rs); tot_cached = sum(r['cached'] for r in rs); tot_out = sum(r['otok'] for r in rs)
    lat = [x for r in rs for x in r['lat']]
    print(f"  {name:10s} n={n:3d} turns mean {q([r['turns'] for r in rs])} med {q([r['turns'] for r in rs], np.median)}"
          f" | calls/ep {tot_calls/n:.2f} | $std/ep {tot_cost/n:.3f} (total {tot_cost:.2f}) | $/call {tot_cost/tot_calls:.4f}"
          f" | cached {tot_cached/tot_ptok:.0%} | in/call {tot_ptok/tot_calls/1e3:.1f}k out/call {tot_out/tot_calls/1e3:.2f}k"
          f" | Gemini s/ep {q([r['model_s'] for r in rs])} wall s/ep {q([r['wall_s'] for r in rs])}"
          f" | call lat med {np.median(lat):.1f} p90 {np.percentile(lat, 90):.1f}"
          f" | steps mean {q([r['steps'] for r in rs])} max {max(r['steps'] for r in rs)} max steps/limit {max(r['steps']/r['step_limit'] for r in rs):.2f}"
          f" | turns==45 {sum(r['turns'] >= 45 for r in rs)} | reasons {dict(collections.Counter(r['reason'] for r in rs))}")


for pool in ('B10', 'B8', 'D'):
    rs = [r for r in rows if r['pool'] == pool]
    print(pool, 'tiers', collections.Counter(r['tier'] for r in rs))
    block('all', rs)
    block('success', [r for r in rs if r['success']])
    block('failure', [r for r in rs if not r['success']])

# turn kinds and verification/repeat in successes
print()
for pool in ('B10', 'B8', 'D'):
    for succ in (True, False):
        rs = [r for r in rows if r['pool'] == pool and r['success'] == succ]
        k = collections.Counter()
        for r in rs:
            k.update(r['kinds'])
        tot = sum(k.values())
        turns = sum(r['n_trace_turns'] for r in rs)
        print(pool, 'success' if succ else 'failure', 'calls', tot, {kk: f"{v} ({v/tot:.0%})" for kk, v in k.items()},
              '| verify-only turns', sum(r['verify_turns'] for r in rs), f"({sum(r['verify_turns'] for r in rs)/turns:.1%})",
              '| repeated identical cmd list', sum(r['repeat_turns'] for r in rs), f"({sum(r['repeat_turns'] for r in rs)/turns:.1%})",
              '| turns with done', sum(r['done_turns'] for r in rs), '| zero-cmd', sum(r['zero_cmd_turns'] for r in rs),
              '| cut at 8000', sum(r['cut'] for r in rs))

# success turn distribution
print()
for pool in ('B10', 'B8'):
    rs = [r for r in rows if r['pool'] == pool and r['success']]
    t = sorted(r['turns'] for r in rs)
    print(pool, 'success turns', t)
    print('   share of success-episode calls in successes with >=20 turns', sum(x for x in t if x >= 20)/sum(t))
    print('   successes at turn>=30', sum(x >= 30 for x in t), 'turn>=40', sum(x >= 40 for x in t))
    # share of total calls/cost in successes
    allr = [r for r in rows if r['pool'] == pool]
    print('   share of calls in successes', sum(r['calls'] for r in rs)/sum(r['calls'] for r in allr),
          'share of cost', sum(r['cost_std'] for r in rs)/sum(r['cost_std'] for r in allr))
    # per-task success turn medians
    bt = collections.defaultdict(list)
    for r in rs:
        bt[r['task']].append(r['turns'])
    print('   per-task success turns', {k: sorted(v) for k, v in bt.items()})
