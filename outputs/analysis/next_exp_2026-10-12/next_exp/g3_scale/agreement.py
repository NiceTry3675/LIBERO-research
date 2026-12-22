"""Same-seed agreement between two executions and how much of it the task alone explains.

Pairs available locally:
  ours B10 (flex, 10-07) vs RoboDawn site run (same seeds, same harness commit, Gemini 3.8 Flash)
  ours B8 (mostly standard, 10-09/10) vs site
  monitor live A/B (58 eps): per-task counts and gained/lost from reports/Clef_객체_모니터_결과.md
Also: within-seed variability of turns for episodes that succeeded in both executions (ours vs site).
"""
import json, collections, math
import numpy as np

rows = json.load(open('ep_table.json'))
from pathlib import Path as _Path; _REPO = str(_Path(__file__).resolve().parents[5])
man = json.load(open(_REPO+'/robodawn_site/reproduction_manifest.json'))
site = {(t['task'], e['episode']): e for t in man['tasks'] for e in t['episodes']}


def analyse(pool):
    rs = [r for r in rows if r['pool'] == pool]
    pairs = []
    for r in rs:
        s = site.get((r['task'], r['ep']))
        if s is None:
            continue
        pairs.append((r['task'], int(r['success']), int(s['site_outcome'] == 'success'), r['turns'], s['site_turns']))
    n = len(pairs)
    disc = sum(a != b for _, a, b, _, _ in pairs)
    gained = sum(a == 1 and b == 0 for _, a, b, _, _ in pairs)
    lost = sum(a == 0 and b == 1 for _, a, b, _, _ in pairs)
    # expected discordance if, within each task, the two executions were independent draws at their own task rates
    by = collections.defaultdict(list)
    for t, a, b, _, _ in pairs:
        by[t].append((a, b))
    exp = 0.0
    exp_pooled = 0.0
    for t, ab in by.items():
        k = len(ab)
        pa = sum(a for a, _ in ab)/k; pb = sum(b for _, b in ab)/k
        exp += k*(pa*(1-pb) + pb*(1-pa))
        pp = (pa + pb)/2
        exp_pooled += k*2*pp*(1-pp)
    pa_all = sum(a for _, a, _, _, _ in pairs)/n; pb_all = sum(b for _, _, b, _, _ in pairs)/n
    exp_global = n*(pa_all*(1-pb_all) + pb_all*(1-pa_all))
    # permutation within task: distribution of discordance if seeds carried no information beyond task
    rng = np.random.default_rng(0)
    sims = []
    for _ in range(20000):
        d = 0
        for t, ab in by.items():
            b = [x for _, x in ab]
            rng.shuffle(b)
            d += sum(a != bb for (a, _), bb in zip(ab, b))
        sims.append(d)
    sims = np.array(sims)
    p_lower = (sims <= disc).mean()
    # agreement among both-success pairs on turns
    both = [(ta, tb) for _, a, b, ta, tb in pairs if a and b]
    lr = np.log(np.array([ta for ta, _ in both])/np.array([tb for _, tb in both]))
    print(f"{pool} vs site: n {n}, ours {pa_all:.2f}, site {pb_all:.2f}, discordant {disc} ({disc/n:.0%}; ours-only {gained}, site-only {lost})")
    print(f"   expected discordance if no task or seed effect {exp_global:.1f} ({exp_global/n:.0%}); "
          f"if task only (own rates) {exp:.1f} ({exp/n:.0%}); task only (pooled rate) {exp_pooled:.1f}")
    print(f"   within-task permutation: mean {sims.mean():.1f}, 2.5-97.5% {np.percentile(sims, 2.5):.0f}-{np.percentile(sims, 97.5):.0f}; "
          f"P(perm <= observed) = {p_lower:.3f}  (small = seeds carry information beyond task)")
    print(f"   both-success pairs {len(both)}: log(turns ours/site) mean {lr.mean():+.2f}, SD {lr.std(ddof=1):.2f}; "
          f"median |ratio-1| {np.median(np.abs(np.exp(lr)-1)):.0%}")
    return pairs, lr


p10, lr10 = analyse('B10')
p8, lr8 = analyse('B8')

# monitor live A/B (report numbers; 9 tasks, n per task)
mon = {'handover_block': (10, 1, 1), 'lift_pot': (4, 0, 0), 'move_can_pot': (9, 5, 5), 'open_laptop': (10, 5, 7),
       'place_a2b_right': (1, 0, 1), 'place_empty_cup': (5, 3, 4), 'place_fan': (7, 1, 3),
       'place_object_stand': (10, 9, 6), 'adjust_bottle': (2, 2, 2)}
n = sum(v[0] for v in mon.values())
exp = sum(k*((a/k)*(1-b/k) + (b/k)*(1-a/k)) for k, a, b in mon.values())
print(f"monitor A/B: n {n}, discordant 23 (gained 13, lost 10) = {23/n:.0%}; task-only independent expectation {exp:.1f} ({exp/n:.0%})")

# within-task success-turn spread (all successes, ours) as another view of turn variability
for pool in ('B10', 'B8'):
    rs = [r for r in rows if r['pool'] == pool and r['success']]
    by = collections.defaultdict(list)
    for r in rs:
        by[r['task']].append(math.log(r['turns']))
    resid = [x - np.mean(v) for v in by.values() if len(v) > 1 for x in v]
    dof = sum(len(v) - 1 for v in by.values() if len(v) > 1)
    print(f"{pool}: within-task SD of log(turns) among successes {math.sqrt(sum(x*x for x in resid)/dof):.2f} (dof {dof})")
