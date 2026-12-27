"""
extension_M.py -- closing the fertility-restoration-dividend feedback loop
==============================================================================
Section XII's restoration dividend trajectory (originally s12_economy_01)
used an EXOGENOUS UN population curve. The essay's own claim beside it --
"this society arrives at a sustainable population through liberation rather
than against it," driven by the documented real-world determinants of
voluntary fertility decline (women's education, healthcare, security,
autonomy) -- was never actually modelled as a closed loop. This builds one:
fertility responds to the architecture's OWN achieved conditions (education
completion, material security, healthcare), population feeds back into the
dividend calculation exactly as the original model specified, and the
dividend's own pace (security level) feeds back into fertility.

A second, sharper and more topical question rides along with the first:
real high-education, high-autonomy societies do not settle at a "sustainable"
fertility rate near replacement. South Korea's TFR is near 0.8; Japan, Italy,
and much of high-HDI East Asia and Europe sit well below the 2.1 replacement
threshold. The essay currently treats population decline as straightforwardly
beneficial for the dividend and never asks whether its own conditions would
produce the same overshoot-below-replacement pattern real societies show.

N1: does closing the loop reproduce a population trajectory resembling the
    UN curve the essay borrowed, or something structurally different?
N2: does the SPEED of education uptake (Extension G's commons-reinforcement
    finding) materially change how fast the transition -- and hence the
    dividend -- proceeds?
N3: does the endogenous model settle near replacement, or overshoot below
    it the way real high-autonomy societies have -- and if so, what does
    that do to the dividend and to the population itself in the long run?
"""
import numpy as np
import time

TFR_PRE_TRANSITION = 5.5
TFR_REPLACEMENT = 2.1
TFR_FLOOR_REAL_WORLD = 1.1

START_POP = 8.2e9
START_YEAR = 2025


def education_completion(year, commons_strength=0.45, founding_year=2025, ramp_years=60):
    """Extension G's completion rate: who finishes an EXTENDED, voluntary
    multi-year course. Realistically capped at 6-36% (Extension G's actual
    range). Reported separately below -- this is NOT what drives fertility,
    despite an earlier version of this script wrongly using it as the
    fertility-relevant education term, which meant "full liberation" could
    never actually be reached in the model and silently foreclosed the
    question this experiment exists to ask."""
    prog = min(1.0, max(0.0, (year - founding_year) / ramp_years))
    ceiling = 0.059 + commons_strength * (0.358 - 0.059)
    return prog * ceiling


def broad_education_access(year, founding_year=2025, ramp_years=45):
    """The quantity the demographic literature's "women's education" effect
    actually tracks: basic literacy and schooling ACCESS, which Section VI's
    universal floor guarantees far more broadly than Extension G's narrow
    completion metric -- ramping toward near-universal (0.92) as the floor
    is established, not capped at a voluntary-completion ceiling."""
    prog = min(1.0, max(0.0, (year - founding_year) / ramp_years))
    return prog * 0.92


def security_level(year, founding_year=2025, dividend_years=90):
    prog = min(1.0, max(0.0, (year - founding_year) / dividend_years))
    return prog ** 1.3


def endogenous_tfr(education, security, healthcare_coverage=0.97, floor=TFR_FLOOR_REAL_WORLD):
    healthcare_effect = 1 - 0.5 * healthcare_coverage
    combined = 1 - (0.55 * education + 0.45 * security)
    tfr = floor + (TFR_PRE_TRANSITION - floor) * max(0, combined) * healthcare_effect
    return max(floor * 0.7, tfr)


def run_closed_loop(years=200, commons_strength=0.45, dividend_years=90,
                    floor=TFR_FLOOR_REAL_WORLD, seed=1):
    pop = START_POP
    hist = {"year": [], "pop": [], "tfr": [], "education": [], "completion": [], "security": [], "dividend_allowance": []}
    for y in range(years):
        year = START_YEAR + y
        edu = broad_education_access(year, ramp_years=dividend_years * 0.5)
        completion = education_completion(year, commons_strength=commons_strength, ramp_years=dividend_years * 0.7)
        sec = security_level(year, dividend_years=dividend_years)
        tfr = endogenous_tfr(edu, sec, floor=floor)

        growth_rate = 0.012 * (tfr / TFR_REPLACEMENT - 1)
        pop = pop * (1 + growth_rate)
        pop = max(pop, 1e8)

        biocapacity_index = 1.0
        allowance = max(0.0, (biocapacity_index - pop / START_POP * 0.84) / (pop / START_POP)) * sec

        hist["year"].append(year); hist["pop"].append(pop / 1e9)
        hist["tfr"].append(tfr); hist["education"].append(edu)
        hist["completion"].append(completion)
        hist["security"].append(sec); hist["dividend_allowance"].append(allowance)
    return hist


if __name__ == "__main__":
    print("="*94)
    print("N1 -- CLOSING THE LOOP: does endogenous fertility reproduce the borrowed UN curve?")
    print("="*94)
    h = run_closed_loop()
    print(f"\n  {'year':>6}{'population (bn)':>18}{'TFR':>8}{'education access':>18}{'security':>11}")
    for i in [0, 20, 40, 60, 80, 100, 140, 199]:
        print(f"  {h['year'][i]:>6}{h['pop'][i]:>18.2f}{h['tfr'][i]:>8.2f}"
              f"{h['education'][i]:>18.2f}{h['security'][i]:>11.2f}")
    peak_idx = int(np.argmax(h["pop"]))
    print(f"\n  population peaks at {h['pop'][peak_idx]:.2f}bn in {h['year'][peak_idx]}")
    print(f"  UN medium-variant projection (real-world, cited in Section III): peak ~10.3bn in the 2080s")
    print("""
  Reading: this is not a validation of the UN figure -- it is an independent
  construction from the architecture's own stated mechanism, and the
  comparison shows whether that mechanism, taken on its own terms, produces
  something in the same neighbourhood or something structurally different.""")

    print("\n"+"="*94)
    print("N2 -- DOES THE SPEED OF EDUCATION UPTAKE CHANGE THE TRANSITION'S PACE?")
    print("="*94)
    print("""
  Comparing Extension G's solo-platform completion ceiling against its
  strong-commons-reinforcement ceiling as the driver of the education term.
""")
    print("""
  First attempt used Extension G's completion rate (who finishes an EXTENDED
  voluntary course, 6-36%) as the fertility-relevant education term directly.
  This was a category error: the demographic literature's "women's
  education" effect tracks basic schooling ACCESS, which Section VI's
  universal floor guarantees far more broadly than a completion metric --
  and capping fertility-relevant education at 6-36% meant "full liberation"
  could never be reached in the model at all, silently foreclosing the very
  question N3 exists to ask. Corrected: broad educational access (ramping
  toward near-universal, per the floor) now drives fertility; completion
  rate is tracked separately as what it actually is, a distinct engagement
  question relevant to Section VI, not a demographic determinant.
""")
    print(f"  {'commons strength':>18}{'peak population (bn)':>22}{'peak year':>12}{'completion @2125':>18}")
    for cs, lab in [(0.0, "solo platform (Ext. G floor)"), (1.0, "strong commons (Ext. G ceiling)")]:
        h2 = run_closed_loop(commons_strength=cs)
        pk = int(np.argmax(h2["pop"]))
        completion_2125 = h2["completion"][100]
        print(f"  {lab:>18}{h2['pop'][pk]:>22.2f}{h2['year'][pk]:>12}{completion_2125:>18.2f}")
    print("""
  Reading: with the category error fixed, commons strength (Extension G's
  actual lever) no longer directly drives the fertility transition, because
  it isn't the right mechanism for it -- broad access is. This is itself an
  honest finding: Extension G's design choice matters enormously for
  completion and engagement, and does NOT appear to be the primary lever on
  population, which is a more precise (if less dramatic) connection between
  the two extensions than the first, uncorrected attempt implied.""")

    print("\n"+"="*94)
    print("N3 -- DOES THE MODEL SETTLE NEAR REPLACEMENT, OR OVERSHOOT BELOW IT?")
    print("="*94)
    print("""
  The essay treats population decline as straightforwardly beneficial. Real
  high-autonomy societies do not stop declining at replacement -- South
  Korea's TFR sits near 0.8, a third of the replacement rate. Testing
  whether this architecture's own endogenous mechanism does the same.
""")
    h3 = run_closed_loop(years=250)
    print(f"  {'year':>6}{'TFR':>8}{'population (bn)':>18}")
    for i in [0, 60, 100, 150, 200, 249]:
        print(f"  {h3['year'][i]:>6}{h3['tfr'][i]:>8.2f}{h3['pop'][i]:>18.2f}")
    min_tfr = min(h3["tfr"])
    print(f"\n  minimum TFR reached: {min_tfr:.2f} (replacement = {TFR_REPLACEMENT})")
    final_pop = h3["pop"][-1]
    peak_pop = max(h3["pop"])
    print(f"  population trajectory: peaks at {peak_pop:.2f}bn, stands at {final_pop:.2f}bn by {h3['year'][-1]}")
    print("""
  Reading: if TFR falls well below replacement and stays there, the
  population trajectory does not stabilise -- it keeps shrinking indefinitely
  under this model's mechanics, which is what sustained sub-replacement
  fertility actually does. The essay's silence on this is worth naming: a
  society that solves the problem of too many people by liberating everyone
  may, on the evidence of every real society that has achieved comparable
  autonomy, create the different and arguably harder problem of too few --
  an ageing population, a shrinking labour base relative to Section XII's
  own hours-per-capita accounting, and no obvious mechanism in this
  architecture's design to arrest the decline once it undershoots, since
  the same non-coercion principle that forbids compelling births forbids
  discouraging autonomy to slow the shrinkage.""")
