# First-fire branching estimator vs live A/B: precision under assumed rates (no model calls).
import numpy as np
rng=np.random.default_rng(0)
N=180
def sim(n_fired_branch=60, K=2, frac_fail=0.75, pO_fail=0.10, pG_fail=0.35, pO_succ=0.9, pG_succ=0.85, reps=20000):
    nf=int(round(n_fired_branch*frac_fail)); ns=n_fired_branch-nf
    pO=np.r_[np.full(nf,pO_fail),np.full(ns,pO_succ)]; pG=np.r_[np.full(nf,pG_fail),np.full(ns,pG_succ)]
    true=(pG-pO).sum()/N
    est=(rng.binomial(K,pG,(reps,len(pG))).sum(1)/K - rng.binomial(K,pO,(reps,len(pO))).sum(1)/K)/N
    return true, est.std(), (np.abs(est)/est.std()>1.96).mean() if True else None
for nb in (40,60,90):
    for K in (1,2,3):
        t,sd,_=sim(nb,K)
        # power to reject 0 two-sided
        print(f'fired&branchable={nb} K={K}: true gain {100*t:.1f}pp, SE {100*sd:.2f}pp, 95% half-width {196*sd:.1f}pp, z={t/sd:.2f}')
