import json, collections, numpy as np
R = json.load(open('rows_b.json'))
def pct(x): return np.round(np.percentile(x, [25, 50, 75, 90, 95]), 1) if len(x) else None
A = [r for r in R if 'A_aim_err' in r]
print('A (depth, arm-clear capture):', len(A), 'units;', len({(r['task'], r['ep']) for r in A}), 'episodes; skipped', collections.Counter(r.get('A_skip') for r in R if 'A_skip' in r))
print('  capture age (turns)', pct([r['A_cap_age'] for r in A]))
print('  aim err', pct([r['A_aim_err'] for r in A]))
for k in ('A_c_ok', 'A_f_ok', 'A_has_blob'):
    print('  ', k, np.mean([r[k] for r in A]).round(3), 'wrong', sum(not r[k] for r in A))
arm = [r for r in A if r['A_c_ok_arm'] is not None and r['task'] in ('place_dual_shoes', 'pick_diverse_bottles', 'scan_object')]
print('   sided tasks: c_ok_arm', np.mean([r['A_c_ok_arm'] for r in arm]).round(3) if arm else None, len(arm))
print('  gap', pct([r['A_gap'] for r in A if 'A_gap' in r]))
print('  moved since capture >3cm', sum(r.get('A_moved', 0) > 3 for r in A))
for t in sorted({r['task'] for r in A}):
    S = [r for r in A if r['task'] == t]
    print(f'   {t:22s} n={len(S):3d} eps={len({r["ep"] for r in S}):2d} aim med {np.median([r["A_aim_err"] for r in S]):4.1f} p90 {np.percentile([r["A_aim_err"] for r in S],90):5.1f} c-ok {np.mean([r["A_c_ok"] for r in S]):.3f} f-ok {np.mean([r["A_f_ok"] for r in S]):.3f} wrong c/f {sum(not r["A_c_ok"] for r in S)}/{sum(not r["A_f_ok"] for r in S)}')
for s in (True, False):
    S = [r for r in A if r['success'] == s]
    print(f'   success={s} n={len(S)} eps={len({(r["task"],r["ep"]) for r in S})} aim med {np.median([r["A_aim_err"] for r in S]):.1f} c-ok {np.mean([r["A_c_ok"] for r in S]):.3f} f-ok {np.mean([r["A_f_ok"] for r in S]):.3f}')
for k in ('close', 'descent'):
    S = [r for r in A if r['kind'] == k]
    print(f'   {k} n={len(S)} aim med {np.median([r["A_aim_err"] for r in S]):.1f} c-ok {np.mean([r["A_c_ok"] for r in S]):.3f}')
N = [r for r in A if 'A_named_err' in r and r['named_to_aim'] < 10]
print('  named', len(N), 'err', pct([r['A_named_err'] for r in N]), 'c-ok', np.mean([r['A_named_c_ok'] for r in N]).round(3))
print('  A wrong cases:')
for r in A:
    if not r['A_c_ok'] or not r['A_f_ok']:
        print('   ', r['task'][:18], r['ep'], 'S' if r['success'] else 'F', 't%d' % r['turn'], 'cap t%d' % r['A_cap_turn'], r['arm'][0], r['kind'][:5], r['outcome'], 'err %.1f' % r['A_aim_err'], 'c->', r['A_c_name'], 'f->', r['A_f_name'], 'gap %.1f' % r.get('A_gap', -1), 'hasblob' if r['A_has_blob'] else 'NOBLOB', 'merged' if r['A_merged'] else '', 'toblob %.1f' % r['A_aim_to_blob'], 'h', r['height'])
Bv = [r for r in R if 'B_aim_err' in r]
print()
print('B (GT proxy, all turns, 6 tasks):', len(Bv), 'units', len({(r['task'], r['ep']) for r in Bv}), 'eps; skipped', sum('B_skip' in r for r in R))
print('  aim err', pct([r['B_aim_err'] for r in Bv]))
print('  ok_any', np.mean([r['B_ok_any'] for r in Bv]).round(3), 'wrong', sum(not r['B_ok_any'] for r in Bv), '| ok_arm', np.mean([r['B_ok_arm'] for r in Bv]).round(3), 'wrong', sum(not r['B_ok_arm'] for r in Bv))
for t in sorted({r['task'] for r in Bv}):
    S = [r for r in Bv if r['task'] == t]
    print(f'   {t:22s} n={len(S):3d} eps={len({r["ep"] for r in S}):2d} aim med {np.median([r["B_aim_err"] for r in S]):4.1f} p90 {np.percentile([r["B_aim_err"] for r in S],90):5.1f} ok-any {np.mean([r["B_ok_any"] for r in S]):.3f} wrong {sum(not r["B_ok_any"] for r in S)} in {len({r["ep"] for r in S if not r["B_ok_any"]})} eps; ok-arm wrong {sum(not r["B_ok_arm"] for r in S)}')
for s in (True, False):
    S = [r for r in Bv if r['success'] == s]
    print(f'   success={s} n={len(S)} aim med {np.median([r["B_aim_err"] for r in S]):.1f} ok-any {np.mean([r["B_ok_any"] for r in S]):.3f} wrong {sum(not r["B_ok_any"] for r in S)} eps {len({(r["task"],r["ep"]) for r in S if not r["B_ok_any"]})}')
S = [r for r in Bv if r['kind'] == 'close']
for o in ('grasped', 'empty'):
    T = [r for r in S if r['outcome'] == o]
    print(f'   close {o} n={len(T)} aim med {np.median([r["B_aim_err"] for r in T]):.1f} p90 {np.percentile([r["B_aim_err"] for r in T],90):.1f} ok {np.mean([r["B_ok_any"] for r in T]):.3f}')
up = [r for r in Bv if r['B_tilt'] is not None and r['B_tilt'] < 20]
print('  upright intended:', len(up), 'aim', pct([r['B_aim_err'] for r in up]), 'ok', np.mean([r['B_ok_any'] for r in up]).round(3))
NB = [r for r in Bv if 'B_named_err' in r and r['B_named_to_aim'] < 10]
print('  named', len(NB), 'err', pct([r['B_named_err'] for r in NB]), 'ok', np.mean([r['B_named_ok_any'] for r in NB]).round(3))
print('  B wrong cases:')
for r in Bv:
    if not r['B_ok_any'] or not r['B_ok_arm']:
        print('   ', r['task'][:18], r['ep'], 'S' if r['success'] else 'F', 't%d' % r['turn'], r['arm'][0], r['kind'][:5], r['outcome'], 'err %.1f' % r['B_aim_err'], '->', r['B_near'], 'any-ok' if r['B_ok_any'] else 'WRONG', 'gap %.1f' % r['B_gap'], 'tilt %s' % (None if r['B_tilt'] is None else round(r['B_tilt'])), 'approx' if r['B_centre_approx'] else '', 'h', r['height'])
