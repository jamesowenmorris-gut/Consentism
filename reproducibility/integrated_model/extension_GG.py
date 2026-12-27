"""
extension_GG.py -- does partial delivery of the education dividend degrade
the labour economy gracefully, or does it fail as a step function through
the same trust-bistability mechanism Extension EE already validated?
==============================================================================
The essay's real figures: 429 hours per capita per year is the baseline
labour requirement; education is claimed to cut this by roughly 30%, toward
roughly 290-300 hours at full delivery; roughly half the population
contributing is the real, established participation figure. A critique
proposed that intermediate points -- partial education delivery, meaning a
requirement somewhere between 429 and 290 -- do not produce proportionally
intermediate outcomes, but fail completely, just as the undelivered
baseline would, because the underlying mechanism is the same trust
bistability Extension EE already found governs growth: bistable systems
do not degrade gracefully near their tipping point, they are in one basin
or the other with a narrow, unstable boundary between them.

This reuses the identical trust-bistability structure validated in
Extension EE (declared demand inflated by a hoarding factor that rises as
trust falls, supply reduced as trust falls, buffer absorption, trust
updated by the residual gap) rather than inventing a new mechanism, and
calibrates the equilibrium exactly at the real baseline (429 hours, ~50%
participation) the way EE's own calibration bug taught this project to do
-- solving for balance rather than asserting a plausible-looking ratio.

GG1: at the real baseline (429h, 50% participation), does the system sit
     at a genuine, stable equilibrium, confirming the calibration before
     anything downstream is trusted?
GG2: sweeping BOTH requirement level and participation rate together, is
     the boundary between stable and collapsed a smooth gradient or a
     sharp step -- and does partial education delivery sit on the wrong
     side of it?
"""
import numpy as np
import time

BASELINE_REQUIREMENT = 429.0
FULL_EDUCATION_REQUIREMENT = 290.0
BASELINE_PARTICIPATION = 0.50


def solve_equilibrium_supply_rate(requirement, participation, start_trust=0.90):
    hoard_factor = 0.6 * (1 - start_trust)
    demand_mult = requirement * (1 + hoard_factor)
    supply_trust_mult = 0.55 + 0.45 * start_trust
    rate = demand_mult / (participation * supply_trust_mult)
    return rate


def run_labour_economy(months, seed, requirement, participation, supply_rate,
                       buffer_months=12, start_trust=0.90):
    trust = start_trust
    buffer = buffer_months / 12.0
    hist_trust = []
    for m in range(months):
        hoard_factor = max(0, 0.6 * (1 - trust))
        declared_demand = requirement * (1 + hoard_factor)
        supply = participation * supply_rate * (0.55 + 0.45 * trust)
        gap = declared_demand - supply

        if gap > 0:
            absorbed = min(gap, buffer * requirement)
            buffer_used_fraction = absorbed / max(requirement, 1e-9)
            buffer = max(0, buffer - buffer_used_fraction)
            residual = gap - absorbed
            if residual > 0:
                severity = min(1.0, residual / max(requirement, 1e-9) * 2.5)
                trust = max(0.02, trust - 0.05 * severity)
            else:
                trust = min(0.98, trust + 0.01)
        else:
            buffer = min(buffer_months / 12.0, buffer + 0.05)
            trust = min(0.98, trust + 0.01)
        hist_trust.append(trust)
    return hist_trust


if __name__ == "__main__":
    print("="*94)
    print("GG1 — VALIDATION: is the real baseline (429h, 50% participation) a genuine equilibrium?")
    print("="*94)
    baseline_rate = solve_equilibrium_supply_rate(BASELINE_REQUIREMENT, BASELINE_PARTICIPATION)
    print(f"\n  solved per-contributor supply rate: {baseline_rate:.1f} hours/year")
    print(f"  (real range implied by 'twelve to eighteen hours a week': {12*52:.0f}-{18*52:.0f} hours/year"
          f" -- solved rate should land near or above this range)")
    trust_hist = run_labour_economy(months=120, seed=1, requirement=BASELINE_REQUIREMENT,
                                    participation=BASELINE_PARTICIPATION, supply_rate=baseline_rate)
    print(f"  120-month trust trajectory: starts {trust_hist[0]:.3f}, ends {trust_hist[-1]:.3f}"
          f" (should stay stable near the start)")

    print("\n"+"="*94)
    print("GG2 — SWEEPING REQUIREMENT LEVEL AND PARTICIPATION TOGETHER: SLOPE OR STEP?")
    print("="*94)
    t0 = time.time()
    requirements = [429, 400, 370, 340, 310, 290]
    participations = [0.37, 0.42, 0.46, 0.50, 0.55, 0.60]
    print(f"\n  {'requirement':>12}", end="")
    for p in participations:
        print(f"{p:>9.0%}", end="")
    print()
    grid = {}
    for req in requirements:
        print(f"  {req:>12}", end="")
        for part in participations:
            trust_hist = run_labour_economy(months=120, seed=1, requirement=req,
                                            participation=part, supply_rate=baseline_rate)
            final = trust_hist[-1]
            grid[(req, part)] = final
            symbol = "OK " if final > 0.7 else ("mid" if final > 0.3 else "X  ")
            print(f"{symbol:>9}", end="")
        print()
    print(f"\n  ({time.time()-t0:.0f}s) -- OK = stable (trust>0.7), mid = intermediate, X = collapsed (trust<0.3)")
    print("""
  Reading: this is the actual shape question. A smooth gradient would show
  a diagonal band of "mid" results separating OK from X. A step function
  would show almost no "mid" cells at all -- everything is either clearly
  OK or clearly collapsed, with the boundary a sharp line rather than a
  gradient. If partial education delivery (requirement between 429 and
  290) at real participation levels lands mostly on the collapsed side
  even where the naive expectation is that SOME improvement over the
  429-hour baseline should help SOME, that confirms the critique's core
  claim precisely.""")

    print("\n"+"="*94)
    print("GG3 — HOW SHARP IS THE BOUNDARY, MEASURED DIRECTLY?")
    print("="*94)
    print("""
  Fine-grained sweep along the diagonal a real transition would follow --
  requirement and participation improving together, roughly matching how
  education delivery and participation might realistically co-evolve.
""")
    print(f"  {'requirement':>12}{'participation':>15}{'final trust':>14}")
    for req, part in [(429, 0.50), (400, 0.51), (370, 0.52), (340, 0.53),
                     (310, 0.54), (290, 0.55), (290, 0.60)]:
        trust_hist = run_labour_economy(months=120, seed=1, requirement=req,
                                        participation=part, supply_rate=baseline_rate)
        print(f"  {req:>12}{part:>15.0%}{trust_hist[-1]:>14.3f}")
    print("""
  Reading: if trust drops sharply from near-1.0 to near-0.0 across a
  narrow band of this diagonal rather than declining gradually, that is
  the step function measured directly along the path a real, improving
  transition would actually take.""")
