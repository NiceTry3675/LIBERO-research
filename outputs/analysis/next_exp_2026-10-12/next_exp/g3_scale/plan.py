"""Cost/time of live A/Bs, non-inferiority sizes, and power of an efficiency metric on successful episodes."""
import json, math
import numpy as np
from scipy import stats

Z = stats.norm.ppf
rows = json.load(open('ep_table.json'))
NS = [80, 100, 180, 260, 400]

# --- per-episode cost and time by pool (standard tier prices, measured tokens incl. implicit cache)
c = {p: np.mean([r['cost_std'] for r in rows if r['pool'] == p]) for p in ('B10', 'B8')}
turns = {p: np.mean([r['turns'] for r in rows if r['pool'] == p]) for p in ('B10', 'B8')}
per_turn = sum(r['cost_std'] for r in rows if r['pool'] in ('B10', 'B8'))/sum(r['turns'] for r in rows if r['pool'] in ('B10', 'B8'))
OTHER_TURNS = 20.2            # site mean turns on the 32 tasks outside B10/B8 (robodawn_site manifest)
c['other'] = OTHER_TURNS*per_turn
turns['other'] = OTHER_TURNS
print('cost/ep standard', {k: round(v, 3) for k, v in c.items()}, 'per turn', round(per_turn, 4))

# wall time per turn on standard tier: B8 measured (wall incl. robot, sim, retries)
B8 = [r for r in rows if r['pool'] == 'B8' and r['tier'] == 'standard']
s_per_turn = sum(r['wall_s'] for r in B8)/sum(r['turns'] for r in B8)
print('standard wall s/turn (B8 standard episodes)', round(s_per_turn, 1))
UTIL = 0.88                   # measured 0.79-0.95 on 3-worker L4 VMs
WORKERS_PER_VM = 3            # L4 24 GB; A100 40 GB takes 2
UNITS_PER_VM_H = 1.54         # Colab L4 compute units per hour (colab/robotwin/README.md)

compo = {80: {'B8': 80}, 100: {'B10': 100}, 180: {'B10': 100, 'B8': 80},
         260: {'B10': 100, 'B8': 80, 'other': 80}, 400: {'B10': 100, 'B8': 80, 'other': 220}}


def arm(n):
    k = compo[n]
    usd = sum(m*c[p] for p, m in k.items())
    sec = sum(m*turns[p]*s_per_turn for p, m in k.items())
    return usd, sec


print('\nPer arm: Vertex USD (standard; x0.9 with --prompt-cache), episode-hours, hours on 2 L4 VMs (6 workers)')
for n in NS:
    usd, sec = arm(n)
    h2 = sec/(2*WORKERS_PER_VM*UTIL)/3600
    print(f"  N={n}: ${usd:.0f} (cache ${usd*0.9:.0f}); {sec/3600:.0f} episode-h; {h2:.1f} h on 2 VMs; Colab {h2*2*UNITS_PER_VM_H:.0f} units")
print('\nDesigns (all arms run fresh; subtract one arm where an existing baseline is reused: N<=180)')
for arms in (2, 3):
    for n in NS:
        usd, sec = arm(n)
        h2 = arms*sec/(2*WORKERS_PER_VM*UTIL)/3600
        h4 = h2/2
        print(f"  {arms}-arm N={n}: episodes {arms*n}, Vertex ${arms*usd:.0f} (cache ${arms*usd*0.9:.0f}), "
              f"{h2:.0f} h on 2 L4 VMs / {h4:.0f} h on 4 VMs (quota risk), Colab ~{h2*2*UNITS_PER_VM_H:.0f} units")

# --- non-inferiority on success (paired, psi 0.40, one-sided alpha 0.025, true difference 0)
print('\nNon-inferiority (true diff 0, psi 0.40, one-sided 0.025): N per arm for 80% power / power at N')
for M in (0.05, 0.10, 0.15):
    nreq = 0.40*(Z(0.975) + Z(0.8))**2/M**2
    pw = {n: stats.norm.cdf(M/math.sqrt(0.40/n) - Z(0.975)) for n in NS}
    print(f"  margin {M*100:.0f}pp: N={math.ceil(nreq)}; " + ", ".join(f"{n}: {p:.2f}" for n, p in pw.items()))
print('  95% CI half-width of the paired success difference at psi 0.40: ' +
      ", ".join(f"N={n}: +-{1.96*math.sqrt(0.40/n)*100:.1f}pp" for n in NS))

# --- efficiency metric: log(turns) on successful episodes
SD_PAIR = 0.73     # SD of log(turns A / turns B) on both-success same-seed pairs (B10 0.68 n41, B8 0.83 n17)
SD_WITHIN = 0.56   # within-task SD of log(turns) among successes (both pools)
both = {'B10': 41/100, 'B8': 17/80, 'other': 0.45}   # both-success shares (measured; other: site success 0.69 -> ~0.45)
succ = {'B10': 0.57, 'B8': 0.41, 'other': 0.69}
print('\nEfficiency on successes: minimum detectable reduction in Gemini calls per successful episode (80%, two-sided 0.05)')
for n in NS:
    k = compo[n]
    npair = sum(m*both[p] for p, m in k.items())
    nsucc = sum(m*succ[p] for p, m in k.items())
    mde_pair = (Z(0.975) + Z(0.8))*SD_PAIR/math.sqrt(npair)
    mde_strat = (Z(0.975) + Z(0.8))*SD_WITHIN*math.sqrt(2/nsucc)
    print(f"  N={n}: both-success pairs ~{npair:.0f} -> {1-math.exp(-mde_pair):.0%} reduction; "
          f"task-stratified over all successes (~{nsucc:.0f}/arm) -> {1-math.exp(-mde_strat):.0%}")
print('  power for a true 10% / 15% / 25% reduction (paired both-success):')
for n in NS:
    k = compo[n]
    npair = sum(m*both[p] for p, m in k.items())
    out = []
    for red in (0.10, 0.15, 0.25):
        d = -math.log(1 - red)
        out.append(f"{red:.0%}: {stats.norm.cdf(d*math.sqrt(npair)/SD_PAIR - Z(0.975)):.2f}")
    print(f"    N={n}: " + ", ".join(out))
