"""
extension_X.py -- does removing structural friction (not reducing desire)
change the population-decline finding of Extension M?
==============================================================================
Extension M found this architecture's own endogenous fertility mechanism
overshoots below replacement and keeps shrinking for two centuries, with no
coercive lever available in either direction. That model had ONE channel:
autonomy and education reducing DESIRED fertility, anchored to real achieved
TFR in societies like South Korea (floor ~1.1). But real achieved TFR
already bundles two separate things: genuine desire-reduction from autonomy,
and a well-documented FRICTION GAP between what people want and what they
achieve, driven by cost, career penalty, and childcare burden that most
real welfare states have not eliminated. Fertility-desire surveys in South
Korea and Japan -- the lowest-achieved-TFR societies in the world --
consistently show DESIRED family size well above achieved, often not far
below replacement, implying a friction gap in the most extreme real cases
of roughly 0.6-1.0 children. This architecture removes cost (unconditional
provisioning), childcare burden (communal learning commons), and career
penalty (no compulsory labour) more completely than any real welfare state
Extension M's floor was anchored to. This tests whether closing that
specific gap -- not reducing desire, which stays as Extension M modelled it
-- changes the population trajectory.

X1: decomposed into desired fertility and a closeable friction gap, does
    this architecture's own achieved TFR floor sit meaningfully higher than
    Extension M's undifferentiated 1.1?
X2: at realistic (not assumed-complete) friction closure, does the
    population trajectory stabilise, merely decline more slowly, or remain
    essentially unchanged from Extension M's finding?
"""
import numpy as np

TFR_PRE_TRANSITION = 5.5
TFR_REPLACEMENT = 2.1

TFR_DESIRED_FLOOR = 1.55
REAL_WORLD_FRICTION_GAP = 1.10

START_POP = 8.2e9
START_YEAR = 2025


def broad_education_access(year, founding_year=2025, ramp_years=45):
    prog = min(1.0, max(0.0, (year - founding_year) / ramp_years))
    return prog * 0.92


def security_level(year, founding_year=2025, dividend_years=90):
    prog = min(1.0, max(0.0, (year - founding_year) / dividend_years))
    return prog ** 1.3


def tfr_desired(education, security, healthcare_coverage=0.97):
    healthcare_effect = 1 - 0.5 * healthcare_coverage
    combined = 1 - (0.40 * education + 0.30 * security)
    tfr = TFR_DESIRED_FLOOR + (TFR_PRE_TRANSITION - TFR_DESIRED_FLOOR) * max(0, combined) * healthcare_effect
    return max(TFR_DESIRED_FLOOR * 0.9, tfr)


def friction_gap_here(security, closure_rate=1.0):
    return REAL_WORLD_FRICTION_GAP * (1 - closure_rate * security)


def run_closed_loop(years=200, dividend_years=90, friction_closure_rate=1.0, seed=1):
    pop = START_POP
    hist = {"year": [], "pop": [], "tfr_desired": [], "tfr_achieved": [],
            "friction_gap": [], "security": []}
    for y in range(years):
        year = START_YEAR + y
        edu = broad_education_access(year, ramp_years=dividend_years * 0.5)
        sec = security_level(year, dividend_years=dividend_years)
        desired = tfr_desired(edu, sec)
        gap = friction_gap_here(sec, closure_rate=friction_closure_rate)
        achieved = max(0.5, desired - gap)

        growth_rate = 0.012 * (achieved / TFR_REPLACEMENT - 1)
        pop = pop * (1 + growth_rate)
        pop = max(pop, 1e8)

        hist["year"].append(year); hist["pop"].append(pop / 1e9)
        hist["tfr_desired"].append(desired); hist["tfr_achieved"].append(achieved)
        hist["friction_gap"].append(gap); hist["security"].append(sec)
    return hist


if __name__ == "__main__":
    print("="*94)
    print("X1 — DECOMPOSED, DOES THIS ARCHITECTURE'S ACHIEVED FLOOR SIT ABOVE EXTENSION M'S?")
    print("="*94)
    print(f"""
  Extension M's undifferentiated floor (real achieved TFR, bundling desire
  reduction AND unremoved friction): 1.10
  This decomposition's desired-fertility floor (before any friction):
  {TFR_DESIRED_FLOOR}
  Real-world friction gap in the least supportive societies: {REAL_WORLD_FRICTION_GAP}
""")
    print(f"  {'friction closure rate':>22}{'achieved TFR at maturity':>26}{'vs Extension M floor (1.10)':>30}")
    for closure in [0.0, 0.3, 0.6, 0.85, 1.0]:
        h = run_closed_loop(years=150, friction_closure_rate=closure)
        final_achieved = h["tfr_achieved"][-1]
        print(f"  {closure:>22.0%}{final_achieved:>26.2f}{final_achieved - 1.10:>+30.2f}")
    print("""
  Reading: closure_rate=0.0 (no friction removed at all) should reproduce
  something close to a real-world low-support-society outcome; closure_rate
  =1.0 tests the optimistic case that this architecture's structural
  supports eliminate the friction gap completely. The realistic range is
  likely between these extremes, since some friction (time, the biological
  realities of pregnancy and early childrearing) may not be removable by
  any structural support this or any architecture can provide.""")

    print("\n"+"="*94)
    print("X2 — DOES THE POPULATION TRAJECTORY CHANGE QUALITATIVELY?")
    print("="*94)
    print(f"\n  {'scenario':<38}{'peak pop (bn)':>15}{'pop @2225 (bn)':>16}{'still declining?':>18}")
    for closure, lab in [(0.0, "no friction removed (Ext. M reproduction)"),
                        (0.5, "half the real-world friction gap closed"),
                        (0.85, "most of the gap closed (this architecture's plausible reach)"),
                        (1.0, "all removable friction closed")]:
        h = run_closed_loop(years=200, friction_closure_rate=closure)
        peak = max(h["pop"])
        final = h["pop"][-1]
        declining = h["pop"][-1] < h["pop"][-20]
        print(f"  {lab:<38}{peak:>15.2f}{final:>16.2f}{'yes' if declining else 'no, stabilised':>18}")
    print("""
  Reading: this is the finding that matters for the essay. If even
  substantial (0.85) friction closure still leaves the population declining
  -- just more slowly, or stabilising at a lower level rather than
  continuing to shrink -- that is a meaningfully different, more precise
  claim than Extension M's original "no lever exists in either direction."
  If it fully stabilises the population near or above replacement, that
  would substantially revise Extension M's finding rather than merely
  narrow it, and should be checked carefully rather than accepted on one
  run.""")
