"""
extension_P.py -- does delegation concentrate worse through a real network
than the original population-scalar model found?
==============================================================================
s10_identity_02_delegation_concentration.py found uncapped delegation
concentrating ~43% of effective voting weight in the top decile, using
"delegate prominence" as an ABSTRACT Pareto-distributed popularity score --
no actual social structure, no neighbours, no hubs. Every later extension
that added real network structure (A, D, F, I) found concentration sharper
than a population-scalar model implied, because real delegation happens
between people who actually know each other, and a real network's degree
distribution is far more skewed than a scalar popularity score, with the
added property that structural position compounds (Extension F).

This rebuilds delegation as citizens choosing among their ACTUAL network
neighbours, preferring neighbours who already hold more delegated weight --
the realistic mechanism ("delegate to whoever seems informed and trusted,"
which is how liquid democracy is actually described working) -- rather than
delegating toward an abstract population-wide prominence score.

P1: does real-network delegation concentrate worse than the original ~43%?
P2: does delegation itself compound through the network the way founder
    position did in Extension F -- an early, modestly-connected delegate
    snowballing into a super-delegate purely from receiving delegations?
P3: do the caps the original model found effective (~7x reduction in the
    leading delegate's share) still work against network-driven delegation?
"""
import numpy as np
import calibration as cal
import time


def run_delegation(n, mean_degree, transitive, cap, rounds, seed,
                   direct_engagement=0.65, preferential_strength=2.0):
    """direct_engagement raised from an earlier, backwards attempt: the
    condition below is engagement > threshold -> votes directly, so a LOW
    threshold means MORE people exceed it and vote directly, the opposite
    of what was intended. Raised well above the engagement distribution's
    mean (~0.33) so most citizens delegate, matching what liquid democracy
    proposals are actually concerned about (mass delegation), and avoiding
    the large tied-weight-1 direct-voter block that swamped the top-decile
    metric at the original 0.35 threshold, freezing it near 65-67%
    regardless of any other parameter."""
    rng = np.random.default_rng(seed)
    g = cal.build_small_world_network(n, rng, mean_degree=mean_degree)
    g_csr = g.tocsr()
    neighbours = [g_csr.indices[g_csr.indptr[i]:g_csr.indptr[i+1]] for i in range(n)]

    engagement = rng.beta(2, 4, n)
    delegate_to = np.full(n, -1, dtype=int)
    received = np.zeros(n)

    for r in range(rounds):
        order = rng.permutation(n)
        for i in order:
            if engagement[i] > direct_engagement or len(neighbours[i]) == 0:
                delegate_to[i] = -1
                continue
            nbrs = neighbours[i]
            if cap is not None:
                nbrs = np.array([j for j in nbrs if received[j] < cap])
                if len(nbrs) == 0:
                    delegate_to[i] = -1
                    continue
            weights = (received[nbrs] + 1.0) ** preferential_strength
            weights = weights / weights.sum()
            choice = rng.choice(nbrs, p=weights)
            if delegate_to[i] != -1:
                received[delegate_to[i]] = max(0, received[delegate_to[i]] - 1)
            delegate_to[i] = choice
            received[choice] += 1

    effective = np.zeros(n)
    for i in range(n):
        target = i
        seen = set()
        while delegate_to[target] != -1 and target not in seen:
            seen.add(target)
            target = delegate_to[target]
        effective[target] += 1

    sorted_eff = np.sort(effective)[::-1]
    top1 = sorted_eff[0] / n
    top_decile = sorted_eff[:n // 10].sum() / n
    s = np.sort(effective)
    cum = np.cumsum(s)
    gini = (n + 1 - 2 * np.sum(cum) / cum[-1]) / n if cum[-1] > 0 else 0
    return dict(top1=top1, top_decile=top_decile, gini=gini, effective=effective)


if __name__ == "__main__":
    print("="*94)
    print("SANITY CHECK")
    print("="*94)
    r = run_delegation(3000, mean_degree=8, transitive=False, cap=None, rounds=150, seed=1, direct_engagement=0.33)
    print(f"  uncapped, real network, threshold=0.33 (near-even split): top-1 {r['top1']:.2%}, top-decile {r['top_decile']:.1%}, gini {r['gini']:.3f}")
    print(f"  reference point: one-person-one-vote baseline would give top decile exactly 10.0%")

    print("\n"+"="*94)
    print("P1 -- DOES REAL-NETWORK DELEGATION CONCENTRATE WORSE THAN THE SCALAR MODEL?")
    print("="*94)
    t0 = time.time()
    print(f"\n  {'mean degree':>12}{'top-1 share':>13}{'top-decile share':>18}{'gini':>8}")
    for deg in [4, 8, 16, 24]:
        rs = [run_delegation(3000, mean_degree=deg, transitive=False, cap=None, rounds=150,
                             seed=2000+s, direct_engagement=0.33) for s in range(3)]
        top1 = np.mean([r['top1'] for r in rs]); topd = np.mean([r['top_decile'] for r in rs])
        gini = np.mean([r['gini'] for r in rs])
        print(f"  {deg:>12}{top1:>13.2%}{topd:>18.1%}{gini:>8.3f}")
    print(f"\n  ({time.time()-t0:.0f}s)")
    print("""
  Reading: the original population-scalar model found top-decile
  concentration around 43% under uncapped delegation. If real-network
  delegation exceeds that at realistic mean degree, that confirms the
  pattern every other network-structure retest has shown: a population
  -scalar model understates concentration, because real delegation choices
  are constrained to actual acquaintance, and actual acquaintance networks
  are more skewed than an abstract popularity score.""")

    print("\n"+"="*94)
    print("P2 -- DOES DELEGATION ITSELF COMPOUND, THE WAY FOUNDER POSITION DID?")
    print("="*94)
    print("""
  Tracking whether a modestly-connected early recipient of delegations
  snowballs into a super-delegate purely from the preferential mechanism,
  independent of their underlying network degree -- comparing top-1 share
  under weak versus strong preferential weighting of who receives further
  delegations.
""")
    print(f"  {'preferential strength':>24}{'top-1 share':>15}{'top-decile share':>19}")
    for pref in [0.5, 1.0, 2.0, 3.0, 4.0]:
        rs = [run_delegation(3000, mean_degree=8, transitive=False, cap=None, rounds=150,
                             seed=3000+s, preferential_strength=pref, direct_engagement=0.33) for s in range(3)]
        top1 = np.mean([r['top1'] for r in rs]); topd = np.mean([r['top_decile'] for r in rs])
        print(f"  {pref:>24.1f}{top1:>15.2%}{topd:>19.1%}")
    print("""
  Reading: if top-1 share grows sharply with preferential strength alone,
  holding network structure fixed, that confirms delegation compounds on
  top of whatever advantage the underlying network already provides --
  two multiplying mechanisms rather than one, which the original scalar
  model (a single popularity draw, no compounding) could not represent.""")

    print("\n"+"="*94)
    print("P3 -- DO THE ORIGINAL CAPS STILL WORK AGAINST NETWORK-DRIVEN DELEGATION?")
    print("="*94)
    print(f"\n  {'cap':>8}{'top-1 share':>15}{'top-decile share':>19}{'reduction vs uncapped':>23}")
    base_rs = [run_delegation(3000, mean_degree=8, transitive=False, cap=None, rounds=150,
                              seed=4000+s, direct_engagement=0.33) for s in range(3)]
    base_top1 = np.mean([r['top1'] for r in base_rs]); base_topd = np.mean([r['top_decile'] for r in base_rs])
    print(f"  {'none':>8}{base_top1:>15.2%}{base_topd:>19.1%}{'--':>23}")
    for cap in [500, 200, 100, 50]:
        rs = [run_delegation(3000, mean_degree=8, transitive=False, cap=cap, rounds=150,
                             seed=4000+s, direct_engagement=0.33) for s in range(3)]
        top1 = np.mean([r['top1'] for r in rs]); topd = np.mean([r['top_decile'] for r in rs])
        reduction = base_top1 / max(1e-6, top1)
        print(f"  {cap:>8}{top1:>15.2%}{topd:>19.1%}{reduction:>22.2f}x")
    print("""
  Reading: the original scalar model found caps cut the leading delegate's
  share roughly sevenfold. If caps achieve a similar or better reduction
  here, the safeguard transfers to the more realistic model. If caps
  achieve much less, that is a real gap: a cap on how many delegations one
  person may RECEIVE does not obviously block the underlying network
  -structural advantage from expressing itself some other way, such as a
  well-connected person's neighbours each receiving smaller but still
  numerous delegations that a per-person cap does not aggregate.""")
