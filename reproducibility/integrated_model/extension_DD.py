"""
extension_DD.py -- is there a real population threshold below which a
community risks having nobody in a critical sector at all, purely from
small-sample variance rather than any aggregate labour shortfall?
==============================================================================
Extension CC modelled ability and task fit at large population (n=20,000),
where the tails of any distribution are always populated in practice. The
essay's own skill-mix passage establishes real, anchored sector proportions
(care roughly a third of all remaining work, at four-fifths of requirement;
research at nearly twice requirement; restoration a third above; sanitation
and difficult maintenance at two-thirds) -- but this was never tested at
small scale. A genuinely different risk exists there: a community needs at
least some capable people in each of many distinct sectors, and at small
population sizes, pure sampling variance can leave a sector with nobody
drawn to it at all, even when the community's AGGREGATE labour supply looks
perfectly adequate on paper. This is a coverage problem, not a capacity
problem, and it has never been tested.

ANCHORED: sector requirement shares and the research/restoration/
sanitation/care over- and under-supply ratios are drawn directly from the
essay's own established skill-mix finding. The remaining six sector
categories and their exact interest levels are invented, flagged as such,
and set near parity (neither notably over- nor under-subscribed) as the
simplest defensible assumption absent a specific anchor.

DD1: does the probability of at least one sector having literally zero
     people drawn to it become material at small population sizes, and
     where does it become negligible?
DD2: which sectors are most at risk, and does it match intuition (the
     smallest-requirement sectors are most exposed to variance)?
"""
import numpy as np
import time

SECTORS = ["care", "restoration", "sanitation_maintenance", "research", "food",
          "energy_water_transport", "materials_manufacturing", "clinical_care",
          "education", "governance"]

REQUIREMENT = np.array([0.35, 0.08, 0.10, 0.02, 0.10, 0.10, 0.08, 0.08, 0.06, 0.03])
assert abs(REQUIREMENT.sum() - 1.0) < 1e-9

RAW_INTEREST = np.array([0.28, 0.106, 0.067, 0.04, 0.10, 0.10, 0.08, 0.08, 0.06, 0.03])
INTEREST = RAW_INTEREST / RAW_INTEREST.sum()


def run_coverage_trial(n, seed):
    rng = np.random.default_rng(seed)
    assignments = rng.choice(len(SECTORS), size=n, p=INTEREST)
    counts = np.bincount(assignments, minlength=len(SECTORS))
    required_units = REQUIREMENT * n
    coverage = counts / np.maximum(required_units, 1e-9)
    return coverage, counts


def sweep_population(n, n_trials, seed_offset=0):
    zero_sector_trials = 0
    severe_shortfall_trials = 0
    worst_sector_counts = np.zeros(len(SECTORS))
    for t in range(n_trials):
        coverage, counts = run_coverage_trial(n, seed=seed_offset + t)
        if (counts == 0).any():
            zero_sector_trials += 1
            worst_sector_counts[np.argmin(coverage)] += 1
        if (coverage < 0.3).any():
            severe_shortfall_trials += 1
    return {
        "p_zero_sector": zero_sector_trials / n_trials,
        "p_severe_shortfall": severe_shortfall_trials / n_trials,
        "worst_sector_counts": worst_sector_counts,
    }


if __name__ == "__main__":
    print("="*94)
    print("VALIDATION — does the calibration reproduce the essay's real anchored ratios at large N?")
    print("="*94)
    coverage, counts = run_coverage_trial(200000, seed=1)
    for label, idx in [("care (target ~0.80x)", 0), ("restoration (target ~1.33x)", 1),
                       ("sanitation_maintenance (target ~0.67x)", 2), ("research (target ~2.0x)", 3)]:
        print(f"  {label}: {coverage[idx]:.2f}x")

    print("\n"+"="*94)
    print("DD1 — AT WHAT POPULATION SIZE DOES ZERO-COVERAGE RISK BECOME MATERIAL?")
    print("="*94)
    t0 = time.time()
    print(f"\n  {'population':>12}{'p(any sector = 0 people)':>27}{'p(any sector < 30% coverage)':>31}")
    for n in [10, 20, 30, 50, 75, 100, 150, 200, 300, 500, 1000, 2000]:
        r = sweep_population(n, n_trials=2000, seed_offset=n * 1000)
        print(f"  {n:>12}{r['p_zero_sector']:>27.1%}{r['p_severe_shortfall']:>31.1%}")
    print(f"\n  ({time.time()-t0:.0f}s)")
    print("""
  Reading: this is the actual threshold question. If zero-coverage
  probability is high at small N and falls to negligible by some specific
  population size, that is a real, previously untested lower bound on
  viable community size -- distinct from and additional to anything the
  essay's adoption-pace modelling already covers.""")

    print("\n"+"="*94)
    print("DD2 — WHICH SECTORS ARE MOST AT RISK WHEN ZERO-COVERAGE OCCURS?")
    print("="*94)
    r = sweep_population(50, n_trials=3000, seed_offset=99000)
    print(f"\n  At n=50, sector most often at zero coverage when it happens at all:")
    for label, idx in zip(SECTORS, range(len(SECTORS))):
        if r["worst_sector_counts"][idx] > 0:
            print(f"    {label}: {r['worst_sector_counts'][idx]:.0f} of {r['p_zero_sector']*3000:.0f} zero-coverage trials")
    print("""
  Reading: if the smallest-requirement sectors (research, governance)
  dominate the failures, that confirms the mechanism is about requirement
  share interacting with population size, not about any sector being
  specifically unpopular -- exactly the kind of thing a community could
  not fix by wanting it to be otherwise, only by growing past the
  threshold or deliberately recruiting for the thin sectors specifically.""")
