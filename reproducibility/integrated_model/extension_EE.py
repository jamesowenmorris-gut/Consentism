"""
extension_EE.py -- does new-member consumption-before-contribution create a
real growth-rate ceiling via the trust-bistability mechanism already
established in Section III, and does the essay's own "tipping" scenario
(lumpy mass-exit growth) risk triggering it?
==============================================================================
The unconditional floor means new joiners are provisioned immediately, with
no waiting period, by design. But joiners plausibly do not become full
contributing members immediately; learning local systems and building the
relationships that make contribution effective takes time. If growth is
fast enough, the population drawing on the floor can outpace the
population able to supply it, straining the same buffer-and-trust
mechanism Section III already established as bistable: a visible shortfall
breaks a promise, breaking a promise erodes trust, eroded trust increases
hoarding and reduces willing labour, which deepens the next shortfall.
This has never been tested against population growth specifically, only
against demand shocks and capacity shortfalls.

ANCHORED: the buffer-absorption and trust-erosion mechanics mirror
abm_core.py's established IntegratedModel structure, rebuilt fresh here
rather than subclassed, since dynamic population growth does not fit the
fixed-n array structure the shared model was built around. The "half the
population supplies everyone" ratio is the essay's own real, established
figure. The ramp-up delay before a new joiner contributes and the specific
growth rates tested are invented, flagged as such, and swept across a wide
range rather than asserted at one value.

EE1: does fast growth trigger the same trust-erosion spiral demand shocks
     and capacity shortfalls already do, and slow growth does not?
EE2: where is the actual threshold, and does the essay's own "tipping"
     scenario (large, lumpy influxes) sit on the dangerous side of it?
EE3: does a longer or shorter ramp-up period change where the threshold
     sits, and is there a real design lever here?
"""
import numpy as np
import time

# CORRECTED: originally set to 2.0, reasoning that each contributor
# supplies '2 people's worth' since only half the population contributes.
# But this model treats the STARTING population as already fully settled
# (100% ramped-up), so a ratio calibrated for a half-contributing population
# applied to a fully-settled one produced a permanent ~2x supply surplus --
# large enough that no growth rate up to 100%/year moved trust at all,
# which is exactly the kind of null result that should trigger suspicion
# rather than being reported as a finding. A settled population supplies
# its own demand at equilibrium; the ratio should be near 1.0, not 2.0.
# Solved exactly for equilibrium at the starting trust level (0.90):
# demand_mult(1.06) / supply_mult(0.955) = 1.1099, then given a modest
# 10% real-world safety margin a stable, well-functioning system should
# plausibly carry rather than operate exactly at the knife's edge.
CONTRIBUTOR_SUPPLY_RATIO = 1.22
DEFAULT_RAMPUP_MONTHS = 12


def run_growth_scenario(months, seed, growth_mode="steady", growth_rate_annual=0.0,
                        lumpy_events=None, rampup_months=DEFAULT_RAMPUP_MONTHS,
                        buffer_months=12, start_pop=10000):
    rng = np.random.default_rng(seed)
    population = float(start_pop)
    cohorts = []
    contributing = population

    buffer = buffer_months / 12.0
    trust = 0.90
    hist = {"month": [], "population": [], "contributing": [], "trust": [], "buffer": [], "gap": []}

    monthly_rate = (1 + growth_rate_annual) ** (1/12) - 1 if growth_rate_annual > 0 else 0.0

    for m in range(months):
        new_joiners = 0
        if growth_mode == "steady":
            new_joiners = population * monthly_rate
        elif growth_mode == "lumpy" and lumpy_events and m in lumpy_events:
            new_joiners = lumpy_events[m]
        if new_joiners > 0:
            cohorts.append([0, new_joiners])
            population += new_joiners

        still_ramping = []
        for c in cohorts:
            c[0] += 1
            if c[0] >= rampup_months:
                contributing += c[1]
            else:
                still_ramping.append(c)
        cohorts = still_ramping

        hoard_factor = max(0, 0.6 * (1 - trust))
        declared_demand = population * (1 + hoard_factor)
        supply = contributing * CONTRIBUTOR_SUPPLY_RATIO * (0.55 + 0.45 * trust)
        gap = declared_demand - supply

        if gap > 0:
            absorbed = min(gap, buffer)
            buffer = max(0, buffer - absorbed)
            residual = gap - absorbed
            if residual > 0:
                broken_fraction = min(1.0, residual / max(population, 1e-9) * 2.5)
                trust = max(0.02, trust - 0.05 * broken_fraction)
            else:
                trust = min(0.98, trust + 0.01)
        else:
            buffer = min(buffer_months / 12.0, buffer + 0.05)
            trust = min(0.98, trust + 0.01)

        hist["month"].append(m); hist["population"].append(population)
        hist["contributing"].append(contributing); hist["trust"].append(trust)
        hist["buffer"].append(buffer); hist["gap"].append(gap / max(population, 1))

    return hist


if __name__ == "__main__":
    print("="*94)
    print("VALIDATION — a population that never grows should stay in the good equilibrium")
    print("="*94)
    h = run_growth_scenario(months=120, seed=1, growth_mode="steady", growth_rate_annual=0.0)
    print(f"  no growth: final trust {h['trust'][-1]:.3f}, final buffer {h['buffer'][-1]:.2f}"
          f" (should stay high and stable)")

    print("\n"+"="*94)
    print("EE1 — DOES GROWTH RATE ALONE DETERMINE WHETHER THE TRUST SPIRAL TRIGGERS?")
    print("="*94)
    t0 = time.time()
    print(f"\n  {'annual growth rate':>20}{'final trust':>14}{'final buffer':>15}{'collapsed?':>12}")
    for rate in [0.0, 0.05, 0.10, 0.20, 0.35, 0.50, 0.75, 1.0]:
        h = run_growth_scenario(months=180, seed=1, growth_mode="steady", growth_rate_annual=rate)
        collapsed = h["trust"][-1] < 0.3
        print(f"  {rate:>20.0%}{h['trust'][-1]:>14.3f}{h['buffer'][-1]:>15.2f}{'YES' if collapsed else 'no':>12}")
    print(f"\n  ({time.time()-t0:.0f}s)")
    print("""
  Reading: this is the core threshold question. If low growth rates stay
  in the good equilibrium and high ones collapse into the bad one, that
  confirms a real growth-rate ceiling exists through exactly the mechanism
  Point 6 proposed -- and gives it an actual number.""")

    print("\n"+"="*94)
    print("EE2 — DOES THE ESSAY'S OWN 'TIPPING' SCENARIO (LARGE LUMPY INFLUX) SIT ON THE DANGEROUS SIDE?")
    print("="*94)
    print("""
  The essay's tipping passage describes mass exit from failing legacy
  systems -- a lumpy, not steady, growth process. Testing a single large
  influx event at varying size relative to the existing population.
""")
    print(f"  {'influx size (% of pop)':>24}{'final trust':>14}{'recovered?':>13}")
    for pct in [0.05, 0.10, 0.20, 0.35, 0.50, 0.75, 1.0]:
        h = run_growth_scenario(months=180, seed=1, growth_mode="lumpy",
                                lumpy_events={12: 10000 * pct})
        recovered = h["trust"][-1] > 0.7
        print(f"  {pct:>24.0%}{h['trust'][-1]:>14.3f}{'yes' if recovered else 'NO':>13}")
    print("""
  Reading: if even large single-wave influxes recover (trust returns to a
  high level given enough subsequent time), that suggests lumpy tipping
  -point growth is survivable even though steady rapid growth is not --
  an important distinction the essay's own "tipping" language does not
  currently draw, if true.""")

    print("\n"+"="*94)
    print("EE3 — DOES THE RAMP-UP PERIOD ITSELF CHANGE WHERE THE THRESHOLD SITS?")
    print("="*94)
    print(f"\n  {'rampup (months)':>17}{'threshold annual growth rate (approx)':>40}")
    for rampup in [3, 6, 12, 24]:
        threshold = None
        for rate in [0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50, 0.70, 1.0, 1.5]:
            h = run_growth_scenario(months=180, seed=1, growth_mode="steady",
                                    growth_rate_annual=rate, rampup_months=rampup)
            if h["trust"][-1] < 0.3:
                threshold = rate
                break
        label = ('<' + format(threshold, '.0%')) if threshold else 'no collapse to 1.5x/yr'
        print(f"  {rampup:>17}{label:>40}")
    print("""
  Reading: if a shorter ramp-up meaningfully raises the safe growth
  ceiling, that is a genuine, actionable design lever -- faster onboarding
  and integration support directly buys more tolerance for rapid growth,
  which is a different and more useful conclusion than either "grow slowly"
  or "growth doesn't matter.\"""")
