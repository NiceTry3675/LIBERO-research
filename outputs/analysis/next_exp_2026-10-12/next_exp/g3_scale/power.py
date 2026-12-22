"""Minimum detectable success difference (80% power, two-sided alpha 0.05).

Paired (same seeds, McNemar): the discordance psi = P(arms differ on a seed). Measured psi:
  0.31 B10 vs site, 0.41 B8 vs site, 0.40 monitor A/B (58); all equal to the within-task independence expectation
  (task explains the agreement, the seed adds nothing measurable). So psi depends on the task mix:
  10-task mix ~0.31, 8-task mix ~0.44, 18-task mix ~0.37, a mix of mid-range tasks ~0.48.
Unpaired: two-proportion z-test at baseline p0 (unstratified). A task-stratified unpaired test (CMH) has about the
paired variance because seeds carry nothing beyond task.
Effect-size reference: 8-task coded ceilings (expected flips if the judgment were answered perfectly) on 80 episodes:
 alignment ~7, collision ~6, placement ~4, facing ~3, union of nine ~15.
"""
import math
import numpy as np
from scipy import stats, optimize

Z = stats.norm.ppf
NS = [80, 100, 180, 260, 400]


def mcnemar_mde(n, psi, alpha=0.05, power=0.8):
    za, zb = Z(1 - alpha/2), Z(power)
    f = lambda d: math.sqrt(n)*d - (za*math.sqrt(psi) + zb*math.sqrt(max(psi - d*d, 1e-12)))
    return optimize.brentq(f, 1e-6, psi - 1e-9)


def mcnemar_power_exact(n, psi, delta, alpha=0.05, sims=4000, rng=np.random.default_rng(1)):
    p10 = (psi + delta)/2; p01 = (psi - delta)/2
    hits = 0
    counts = rng.multinomial(n, [p10, p01, 1 - psi], size=sims)
    for b, c, _ in counts:
        m = b + c
        if m == 0:
            continue
        p = stats.binomtest(int(b), int(m), 0.5).pvalue
        hits += p < alpha
    return hits/sims


def mcnemar_mde_exact(n, psi, alpha=0.05):
    lo, hi = 0.0, psi
    for _ in range(14):
        mid = (lo + hi)/2
        if mcnemar_power_exact(n, psi, mid, alpha) >= 0.8:
            hi = mid
        else:
            lo = mid
    return hi


def unpaired_mde(n, p0, alpha=0.05, power=0.8):
    za, zb = Z(1 - alpha/2), Z(power)
    def f(d):
        p1 = p0 + d; pb = (p0 + p1)/2
        return math.sqrt(n)*d - (za*math.sqrt(2*pb*(1-pb)) + zb*math.sqrt(p0*(1-p0) + p1*(1-p1)))
    return optimize.brentq(f, 1e-6, 1 - p0 - 1e-6)


print("Paired McNemar MDE (percentage points; in episodes = MDE x N), Connor formula / exact-binomial simulation")
for psi in (0.31, 0.37, 0.40, 0.44, 0.48):
    out = []
    for n in NS:
        d = mcnemar_mde(n, psi)
        de = mcnemar_mde_exact(n, psi)
        out.append(f"N={n}: {d*100:.1f}pp ({d*n:.0f} ep) / exact {de*100:.1f}pp")
    print(f"  psi {psi:.2f}: " + "; ".join(out))

print("\nSame, alpha 0.025 (two comparisons in a 3-arm design, Bonferroni)")
for psi in (0.37, 0.44):
    print(f"  psi {psi:.2f}: " + "; ".join(f"N={n}: {mcnemar_mde(n, psi, alpha=0.025)*100:.1f}pp" for n in NS))

print("\nUnpaired two-proportion MDE (pp), per-arm N")
for p0 in (0.41, 0.50, 0.57):
    print(f"  p0 {p0:.2f}: " + "; ".join(f"N={n}: {unpaired_mde(n, p0)*100:.1f}pp" for n in NS))

print("\nEpisodes per arm needed (paired, psi 0.40) for a given true gain")
for d in (0.05, 0.075, 0.10, 0.15, 0.19):
    za, zb = Z(0.975), Z(0.8)
    n = (za*math.sqrt(0.40) + zb*math.sqrt(0.40 - d*d))**2/d**2
    print(f"  +{d*100:.1f}pp -> N = {math.ceil(n)}")

# what the coded ceilings imply (8-task pool, 80 episodes, baseline 33/80)
print("\nCoded ceilings as true gains (perfect judgment; real Clef accuracy delivers a fraction):")
for name, flips in [('union of nine', 15), ('approach geometry (alignment+collision, overlap removed ~)', 10),
                    ('alignment', 7), ('collision', 6), ('placement', 4), ('facing', 3)]:
    d = flips/80
    za, zb = Z(0.975), Z(0.8)
    psi = 0.44 + d/2   # gains add discordance
    n = (za*math.sqrt(psi) + zb*math.sqrt(psi - d*d))**2/d**2
    pw = {N: stats.norm.cdf((math.sqrt(N)*d - za*math.sqrt(psi))/math.sqrt(psi - d*d)) for N in NS}
    print(f"  {name}: +{d*100:.1f}pp on the 8-task pool -> N for 80% power {math.ceil(n)}; power at N " +
          ", ".join(f"{N}: {p:.2f}" for N, p in pw.items()))
    for frac in (0.5,):
        d2 = d*frac; psi2 = 0.44 + d2/2
        n2 = (za*math.sqrt(psi2) + zb*math.sqrt(psi2 - d2*d2))**2/d2**2
        print(f"      at half the ceiling (+{d2*100:.1f}pp): N for 80% power {math.ceil(n2)}")
