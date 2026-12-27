"""
extension_FF.py -- can a founding community fail from growing too SLOWLY,
combining Extension EE's growth dynamics, Extension DD's coverage-risk
curve, and Extension CC's real allowance trajectory into one test?
==============================================================================
Extension EE tested only the upper bound on growth. A critique proposed the
lower bound is untested and asymmetric: a community growing too slowly
might never climb past Extension DD's minimum-viable-size threshold before
some other failure catches it -- not the trust-bistability mechanism EE
found (which is driven by too MANY new joiners relative to the contributing
base, and if anything favours slow growth), but a genuinely different
mechanism: natural attrition during the founding period, racing against a
too-slow join rate, combined with cumulative exposure to the coverage-gap
risk DD already quantified for every period spent below safe scale.

This reuses DD's actual coverage-risk function directly rather than
re-deriving it, and reuses CC's real, anchored allowance trajectory
(section XII's established dividend curve) to drive attrition -- the
founding period is genuinely harder, thinner allowances plausibly mean
more people leave, and that isn't invented, it's the same real curve
Extension CC already used.

INVENTED, flagged: the baseline attrition rate, the hardship multiplier
linking thin allowances to elevated attrition, and the probability that a
zero-coverage event actually converts into a founding-ending crisis rather
than a survivable close call. All are swept across a range rather than
asserted at a single value.

FF1: is there a real lower bound on join rate below which a founding
     community fails to reach safe scale before attrition or coverage
     crisis catches it?
FF2: is the growth corridor (safe range between the floor and Extension
     EE's already-established ceiling) actually narrow, or comfortable?
"""
import numpy as np
import sys
sys.path.insert(0, ".")
from extension_DD import sweep_population as dd_sweep_population

def allowance_fraction(t, t_parity=90, floor=0.20):
    return min(1.0, floor + (1 - floor) * (t / t_parity) ** 3)


_DD_CACHE = {}
def zero_coverage_probability(n):
    n_int = int(round(n / 10) * 10)
    n_int = max(10, min(500, n_int))
    if n_int not in _DD_CACHE:
        r = dd_sweep_population(n_int, n_trials=800, seed_offset=n_int * 7)
        _DD_CACHE[n_int] = r["p_zero_sector"]
    return _DD_CACHE[n_int]


def run_founding_corridor(seed, join_rate_annual, start_pop=30, safe_threshold=250,
                          max_years=40, base_attrition_annual=0.03,
                          hardship_multiplier=0.25, crisis_conversion_prob=0.35):
    rng = np.random.default_rng(seed)
    population = float(start_pop)
    monthly_join = (1 + join_rate_annual) ** (1/12) - 1
    monthly_attrition_base = 1 - (1 - base_attrition_annual) ** (1/12)

    for month in range(max_years * 12):
        year = month / 12
        if population >= safe_threshold:
            return {"outcome": "reached_safety", "year": year, "population": population}

        joiners = population * monthly_join
        hardship = 1 - allowance_fraction(year)
        attrition_rate = monthly_attrition_base * (1 + hardship_multiplier * hardship * 10)
        leavers = population * attrition_rate

        population = max(5, population + joiners - leavers)

        # CORRECTED: DD's coverage-risk figure represents a snapshot of the
        # population's skill/interest composition, not something that
        # re-rolls independently every month. Checking it monthly compounded
        # an already-substantial risk into near-certainty regardless of
        # growth rate (100% crisis rate at every join rate from 3% to 50%,
        # the kind of zero-differentiation result that should trigger
        # suspicion rather than be reported). Checked annually instead,
        # matching a natural "does this community's current composition
        # have a gap" checkpoint.
        if month % 12 == 0:
            p_gap = zero_coverage_probability(population)
            if rng.random() < p_gap:
                if rng.random() < crisis_conversion_prob:
                    return {"outcome": "coverage_crisis", "year": year, "population": population}

    return {"outcome": "stalled", "year": max_years, "population": population}


if __name__ == "__main__":
    print("="*94)
    print("FF1 — IS THERE A REAL LOWER BOUND ON JOIN RATE?")
    print("="*94)
    print(f"\n  {'annual join rate':>18}{'reached safety':>16}{'coverage crisis':>17}{'stalled':>10}{'median years to safety':>24}")
    for rate in [0.03, 0.05, 0.08, 0.10, 0.15, 0.20, 0.30, 0.50]:
        outcomes = [run_founding_corridor(seed=1000+s, join_rate_annual=rate) for s in range(30)]
        n_safe = sum(1 for o in outcomes if o["outcome"] == "reached_safety")
        n_crisis = sum(1 for o in outcomes if o["outcome"] == "coverage_crisis")
        n_stalled = sum(1 for o in outcomes if o["outcome"] == "stalled")
        safe_years = [o["year"] for o in outcomes if o["outcome"] == "reached_safety"]
        median_years = np.median(safe_years) if safe_years else float("nan")
        print(f"  {rate:>18.0%}{n_safe:>13}/30{n_crisis:>14}/30{n_stalled:>7}/30{median_years:>24.1f}")

    print("""
  Reading: this is the core threshold question for the lower bound. If low
  join rates fail (via stalling or coverage crisis) and high join rates
  succeed, that confirms a genuine floor exists, distinct from Extension
  EE's ceiling and from Extension DD's static size threshold -- a dynamic
  failure mode nothing has tested before.""")

    print("\n"+"="*94)
    print("FF2 — HOW WIDE IS THE ACTUAL SAFE CORRIDOR, GIVEN EXTENSION EE'S ALREADY-ESTABLISHED CEILING?")
    print("="*94)
    print("""
  Extension EE found steady growth above roughly 20-25% annually risks the
  trust-bistability collapse. This checks whether the floor found above
  and that ceiling leave a comfortable safe range or a narrow corridor.
""")
    for rate in [0.10, 0.15, 0.20, 0.25]:
        outcomes = [run_founding_corridor(seed=2000+s, join_rate_annual=rate) for s in range(30)]
        n_safe = sum(1 for o in outcomes if o["outcome"] == "reached_safety")
        print(f"  join rate {rate:.0%}: {n_safe}/30 reach safety before EE's ceiling would apply")
    print("""
  Reading: if the successful floor rates sit comfortably below EE's
  ceiling, there is a genuine safe corridor a real founding effort could
  target. If the floor and ceiling are close together, the corridor is
  narrow enough to be a real design constraint worth stating explicitly.""")
