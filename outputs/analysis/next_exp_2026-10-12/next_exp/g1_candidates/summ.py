import json, collections, numpy as np, sys
R = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'rows.json'))
def pct(x): return np.round(np.percentile(x, [25, 50, 75, 90, 95]), 1) if len(x) else None
A = [r for r in R if 'A_aim_err' in r]
print('A units', len(A), 'of', sum(r['valid_replay'] for r in R), 'replay-valid; skips', collections.Counter(r.get('A_skip') and r['A_skip'][:12] for r in R if r['valid_replay'] and 'A_aim_err' not in r))
print(' close', sum(r['kind']=='close' for r in A), 'descent', sum(r['kind']=='descent' for r in A))
print(' aim err pct(25,50,75,90,95):', pct([r['A_aim_err'] for r in A]))
for k in ('A_nearest_centroid_ok', 'A_nearest_footprint_ok', 'A_intended_has_blob'):
    print(' ', k, round(np.mean([r[k] for r in A]), 3), sum(not r[k] for r in A), 'wrong')
both_wrong = [r for r in A if not r['A_nearest_centroid_ok'] and not r['A_nearest_footprint_ok']]
either_wrong = [r for r in A if not r['A_nearest_centroid_ok'] or not r['A_nearest_footprint_ok']]
print(' both rules wrong', len(both_wrong), 'either wrong', len(either_wrong))
fpw = [r for r in A if not r['A_nearest_footprint_ok']]
print(' footprint-wrong breakdown: intended has no own blob', sum(not r['A_intended_has_blob'] for r in fpw),
      '| lookalike', sum(r['A_nearest_lookalike'] for r in fpw if r['A_intended_has_blob']),
      '| aim >3cm from any blob', sum(r['A_aim_to_any_blob'] > 3 for r in fpw if r['A_intended_has_blob']))
print(' gap (intended centroid to nearest other candidate centroid):', pct([r['A_gap_cm'] for r in A if 'A_gap_cm' in r]))
print(' gap footprint-footprint:', pct([r['A_gap_fp_cm'] for r in A if 'A_gap_fp_cm' in r]))
print(' aim within intended footprint (<=0.5cm):', np.mean([r['A_aim_on_intended'] <= 0.5 for r in A]).round(3))
for kind in ('close', 'descent'):
    S = [r for r in A if r['kind'] == kind]
    print(' ', kind, len(S), 'aim err med', np.median([r['A_aim_err'] for r in S]).round(1), 'fp-ok', np.mean([r['A_nearest_footprint_ok'] for r in S]).round(3), 'c-ok', np.mean([r['A_nearest_centroid_ok'] for r in S]).round(3))
print(' by task:')
for t in sorted({r['task'] for r in A}):
    S = [r for r in A if r['task'] == t]
    print(f'   {t:22s} n={len(S):3d} eps={len({r["ep"] for r in S}):2d} aim med {np.median([r["A_aim_err"] for r in S]):4.1f} p90 {np.percentile([r["A_aim_err"] for r in S],90):4.1f} fp-ok {np.mean([r["A_nearest_footprint_ok"] for r in S]):.3f} c-ok {np.mean([r["A_nearest_centroid_ok"] for r in S]):.3f} wrong(fp) {sum(not r["A_nearest_footprint_ok"] for r in S)} wrong(c) {sum(not r["A_nearest_centroid_ok"] for r in S)} gap med {np.median([r.get("A_gap_cm",99) for r in S]):.1f}')
print(' by outcome:')
for s in (True, False):
    S = [r for r in A if r['success'] == s]
    print(f'   success={s} n={len(S)} eps={len({(r["task"],r["ep"]) for r in S})} aim med {np.median([r["A_aim_err"] for r in S]):.1f} fp-ok {np.mean([r["A_nearest_footprint_ok"] for r in S]):.3f} c-ok {np.mean([r["A_nearest_centroid_ok"] for r in S]):.3f}')
N = [r for r in A if 'A_named_err' in r and r['named_to_aim'] < 10]
print(' named point (<10cm from aim):', len(N), 'named err', pct([r['A_named_err'] for r in N]), 'named->aim', pct([r['named_to_aim'] for r in N]),
      'named nearest fp-ok', np.mean([r['A_named_nearest_footprint_ok'] for r in N]).round(3), 'c-ok', np.mean([r['A_named_nearest_centroid_ok'] for r in N]).round(3))
print()
Bv = [r for r in R if 'B_aim_err' in r]
print('B units (GT proxy, 6 tasks, all turns)', len(Bv), 'skips', collections.Counter(r.get('B_skip') for r in R if 'B_aim_err' not in r and r.get('B_skip')))
print(' aim err', pct([r['B_aim_err'] for r in Bv]))
print(' nearest ok', np.mean([r['B_nearest_ok'] for r in Bv]).round(3), 'wrong', sum(not r['B_nearest_ok'] for r in Bv))
print(' with static clutter from turn 1:', sum(r['B_static_clutter'] for r in Bv))
for t in sorted({r['task'] for r in Bv}):
    S = [r for r in Bv if r['task'] == t]
    print(f'   {t:22s} n={len(S):3d} aim med {np.median([r["B_aim_err"] for r in S]):4.1f} p90 {np.percentile([r["B_aim_err"] for r in S],90):4.1f} ok {np.mean([r["B_nearest_ok"] for r in S]):.3f} wrong {sum(not r["B_nearest_ok"] for r in S)} wrong-eps {len({r["ep"] for r in S if not r["B_nearest_ok"]})}')
for s in (True, False):
    S = [r for r in Bv if r['success'] == s]
    print(f'   success={s} n={len(S)} aim med {np.median([r["B_aim_err"] for r in S]):.1f} ok {np.mean([r["B_nearest_ok"] for r in S]):.3f} wrong {sum(not r["B_nearest_ok"] for r in S)}')
for kind in ('close', 'descent'):
    S = [r for r in Bv if r['kind'] == kind]
    print(f'   {kind} n={len(S)} aim med {np.median([r["B_aim_err"] for r in S]):.1f} ok {np.mean([r["B_nearest_ok"] for r in S]):.3f}')
S = [r for r in Bv if r['kind']=='close']
for o in ('grasped','empty'):
    T=[r for r in S if r['outcome']==o]; print(f'   close {o} n={len(T)} aim med {np.median([r["B_aim_err"] for r in T]):.1f} p90 {np.percentile([r["B_aim_err"] for r in T],90):.1f} ok {np.mean([r["B_nearest_ok"] for r in T]):.3f}')
NB = [r for r in Bv if 'B_named_err' in r and r['B_named_to_aim'] < 10]
print(' named point', len(NB), 'err', pct([r['B_named_err'] for r in NB]), 'nearest ok', np.mean([r['B_named_nearest_ok'] for r in NB]).round(3))
print(' wrong-nearest cases (B):')
for r in Bv:
    if not r['B_nearest_ok']:
        print('   ', r['task'], r['ep'], 'S' if r['success'] else 'F', 't%d' % r['turn'], r['arm'], r['kind'], r['outcome'], 'aim_err %.1f' % r['B_aim_err'], '->', r['B_nearest'], 'gap %.1f' % r['B_gap_cm'], 'h %.0f' % r['height'])
