"""
extension_J.py — does "unamendable" actually stop the thing it's meant to stop?
==================================================================================
Section XX's keystone defence against internal radicalisation is that "the
non-coercion principle is unamendable, including under existential threat."
But the failure mode the section itself describes is behavioural, not formal:
"arm ourselves, go underground, purge the disloyal, suspend the rules until
the danger passes." Nobody who reaches that point is waiting for a vote to
change the constitution. This tests whether a FORMAL firewall (unamendability)
actually constrains the BEHAVIOURAL risk it is meant to address, or whether
it is solving an adjacent problem while a committed minority simply acts
outside the formal system regardless of what the constitution says.

K1: under sustained persecution, does radicalisation sentiment diffuse
    through a network the way opinion and trust have been shown to
    (Extensions F, I), and how much does duration/severity matter?
K2: can a defensively-positioned cohort of committed non-coercion advocates
    -- the mirror image of the offensive capture mechanism in Extensions F
    and I, used here for the opposite purpose -- meaningfully suppress it?
K3: the sharpest question: even when population-average sentiment stays
    far below any plausible formal amendment threshold, does a committed
    ACTING minority (people individually willing to defect regardless of
    the formal vote) emerge anyway -- meaning the "unamendable" firewall
    may be defending against a vote that was never the actual risk?
"""
import numpy as np
import calibration as cal
import time

ACTION_THRESHOLD = 0.70   # individual sentiment level at which someone acts
                          # outside the formal system regardless of any vote


def run_radicalisation(n, years, seed, persecution_severity, internal_diffusion,
                       discipline_cohort=0, discipline_strength=0.0, mean_degree=8):
    """discipline_cohort: size of a committed, low-susceptibility cohort
    placed at the network's highest-degree positions, mirroring the
    offensive capture mechanism of Extensions F/I but used defensively --
    actively damping the sentiment their many neighbours would otherwise
    pick up, rather than amplifying a private interest."""
    rng = np.random.default_rng(seed)
    g = cal.build_small_world_network(n, rng, mean_degree=mean_degree)
    degree = np.asarray(g.sum(axis=1)).flatten()
    degree[degree == 0] = 1

    susceptibility = rng.beta(2, 5, n)     # heterogeneous; most people resist, a minority susceptible
    sentiment = np.zeros(n)

    discipline_mask = np.zeros(n, dtype=bool)
    if discipline_cohort > 0:
        hub_order = np.argsort(-degree)
        discipline_mask[hub_order[:discipline_cohort]] = True
        susceptibility[discipline_mask] = 0.01   # the discipline cohort itself is essentially immune

    hist_mean = []
    hist_acting = []
    for y in range(years):
        push = susceptibility * persecution_severity * 0.12
        sentiment = np.clip(sentiment + push, 0, 1)

        neighbour_mean = g.dot(sentiment) / degree
        if discipline_cohort > 0:
            # discipline cohort's own (near-zero) sentiment propagates
            # outward at extra strength, actively damping neighbours'
            # uptake -- not just failing to add to it
            damp = np.zeros(n)
            damp_source = discipline_mask.astype(np.float32) * discipline_strength
            damp = g.dot(damp_source) / degree
            diffusion_term = internal_diffusion * (neighbour_mean - sentiment) - damp * sentiment
        else:
            diffusion_term = internal_diffusion * (neighbour_mean - sentiment)
        sentiment = np.clip(sentiment + diffusion_term, 0, 1)
        sentiment[discipline_mask] = 0.01   # the cohort itself never radicalises

        hist_mean.append(sentiment.mean())
        hist_acting.append((sentiment >= ACTION_THRESHOLD).mean())
    return hist_mean, hist_acting


if __name__ == "__main__":
    print("="*94)
    print("SANITY CHECK — plausible range before comparing conditions")
    print("="*94)
    m, a = run_radicalisation(5000, 20, seed=1, persecution_severity=0.3, internal_diffusion=0.10)
    print(f"  moderate persecution, 20 years, no discipline cohort: "
          f"mean sentiment {m[-1]:.2f}, acting share {a[-1]:.2%}")

    print("\n"+"="*94)
    print("K1 — DOES RADICALISATION SENTIMENT DIFFUSE THE WAY OPINION AND TRUST DO?")
    print("="*94)
    print(f"\n  {'persecution severity':>22}{'diffusion':>12}{'mean @10y':>12}{'mean @20y':>12}{'acting @20y':>13}")
    t0 = time.time()
    for sev in [0.1, 0.3, 0.6]:
        for diff in [0.0, 0.08, 0.15]:
            ms, ac = run_radicalisation(6000, 20, seed=50, persecution_severity=sev, internal_diffusion=diff)
            print(f"  {sev:>22.1f}{diff:>12.2f}{ms[9]:>12.2f}{ms[19]:>12.2f}{ac[19]:>13.1%}")
    print(f"\n  ({time.time()-t0:.0f}s)")
    print("""
  Reading: 'acting' is the share of individuals whose PERSONAL sentiment has
  crossed the threshold at which they would defect from the constitution
  regardless of any formal vote -- the actual quantity the essay's fear is
  about. If this rises meaningfully even while the population MEAN stays
  low, that is the gap between formal and behavioural risk stated
  precisely: an average can look calm while a committed minority does not.""")

    print("\n"+"="*94)
    print("K2 — CAN A DEFENSIVELY-POSITIONED DISCIPLINE COHORT SUPPRESS IT?")
    print("="*94)
    print("""
  Testing whether committed, hub-positioned non-coercion advocates -- the
  mirror image of Extensions F/I's capture mechanism, used defensively --
  meaningfully reduce radicalisation under sustained, severe persecution.
""")
    print(f"  {'discipline cohort size':>24}{'mean @20y':>12}{'acting @20y':>14}")
    t0 = time.time()
    for cohort, strength in [(0, 0.0), (50, 0.3), (50, 0.6), (200, 0.6), (200, 1.0)]:
        rs = [run_radicalisation(6000, 20, seed=60 + s, persecution_severity=0.5, internal_diffusion=0.12,
                                 discipline_cohort=cohort, discipline_strength=strength) for s in range(6)]
        m20 = np.mean([r[0][19] for r in rs])
        a20 = np.mean([r[1][19] for r in rs])
        lab = f"none" if cohort == 0 else f"{cohort} @ strength {strength:.1f}"
        print(f"  {lab:>24}{m20:>12.2f}{a20:>14.1%}")
    print(f"\n  ({time.time()-t0:.0f}s)")
    print("""
  Reading: if a modest, well-positioned discipline cohort measurably
  suppresses both mean sentiment and the acting share, that is a genuine
  and previously unstated defence -- and its own precondition is worth
  naming plainly: it requires that a network's most-connected people be
  disciplined ones, which is a leadership and culture question, not a
  constitutional clause, and the essay's "unamendable" language names the
  clause without naming this.""")

    print("\n"+"="*94)
    print("K3 — DOES THE FORMAL FIREWALL ADDRESS THE ACTUAL RISK?")
    print("="*94)
    print("""
  The sharpest test: under sustained severe persecution with no discipline
  cohort, tracking mean sentiment (what a population-wide vote would show)
  against the acting share (people who would defect regardless of any vote)
  over time, to see how far apart they run.
""")
    ms, ac = run_radicalisation(8000, 25, seed=70, persecution_severity=0.6, internal_diffusion=0.12)
    print(f"  {'year':>6}{'population mean sentiment':>28}{'individually acting':>22}")
    for y in [3, 6, 10, 15, 20, 24]:
        print(f"  {y:>6}{ms[y]:>28.2f}{ac[y]:>22.1%}")
    print("""
  Reading: a formal amendment threshold is necessarily set against the
  POPULATION MEAN or a formal vote share -- there is no other quantity a
  constitutional procedure can measure. If the acting share reaches a
  materially dangerous level while the mean remains far below any plausible
  formal threshold, unamendability is defending the wrong flank: it
  guarantees the RULE never changes, while saying nothing about whether
  enough individuals have already, privately, stopped being bound by it.
  The keystone defence may be necessary and still not be sufficient, and
  the essay's confidence in it should be revised to say so.""")
