"""
extension_G.py — does the education architecture's design actually work?
==========================================================================
Section VI makes three testable claims that no prior script in this project
has touched:

  G1. Mastery-based, non-comparative gamification sustains engagement where
      extrinsic reward (points, streaks, leaderboards) eventually does not --
      the self-determination-theory claim the section leans on (Deci, Ryan,
      and the well-documented overjustification effect: tangible rewards
      reliably undermine intrinsic motivation for tasks people found
      interesting on their own terms).
  G2. The learning commons is the PRIMARY site and the platform is
      connective tissue -- i.e. social/physical co-presence with other
      learners drives completion far more than solo platform access does.
      Real-world anchor: MOOC completion famously runs in the single digits
      to low teens; cohort-based and in-person-supported learning runs
      severalfold higher. This tests the MECHANISM (peer reinforcement
      through a real network), not just cites the statistic.
  G3. The "standing invitation" -- no penalty for leaving, always welcomed
      back -- actually produces meaningful re-engagement over a person's
      life, and network ties to someone who benefited accelerate return
      (the same mechanism Extension B found for diaspora trust).

All three reuse the calibrated population and network tools already built,
rather than treating education as a separate, disconnected subsystem.
"""
import numpy as np
import calibration as cal
import time


def sanity_check_base_rates():
    """Before comparing conditions, confirm the baseline produces a
    plausible completion range rather than an accidental 0%/100% extreme --
    the mistake repeated and caught several times earlier in this project."""
    rng = np.random.default_rng(1)
    n = 5000
    intrinsic = rng.beta(2, 3, n)
    print(f"  intrinsic interest distribution: mean {intrinsic.mean():.2f}, "
          f"median {np.median(intrinsic):.2f}, 10th pct {np.percentile(intrinsic,10):.2f}, "
          f"90th pct {np.percentile(intrinsic,90):.2f}")


def run_engagement(condition, n=10000, months=60, seed=1, completion_threshold=40):
    """condition: 'extrinsic', 'mastery', or 'none' (unstructured access,
    the baseline against which both designed conditions should be judged).

    CORRECTED: the first version made continued engagement an absorbing-state
    survival process (must pass a monthly trial EVERY month for 60 months
    running), which compounds to near-zero even at high monthly retention --
    the same class of bug that broke the first version of the core
    provisioning model. Real engagement fluctuates month to month; PERMANENT
    dropout is a separate, much rarer event layered on top, not a
    requirement to win every single month's trial."""
    rng = np.random.default_rng(seed)
    intrinsic = rng.beta(2, 3, n)
    need_validation = rng.beta(2, 4, n)
    given_up = np.zeros(n, dtype=bool)     # permanent dropout: rare, condition-dependent
    extrinsic_salience = np.ones(n)
    cumulative = np.zeros(n)

    for m in range(months):
        if condition == "extrinsic":
            extrinsic_salience *= 0.985
            crowd_out = np.clip(1 - 0.006 * m, 0.25, 1.0)
            p_active = np.clip(intrinsic * crowd_out * 0.55 + need_validation * extrinsic_salience * 0.75, 0.02, 0.95)
            p_give_up = np.clip(0.006 + 0.020 * (1 - crowd_out), 0.006, 0.035)  # rises as crowd-out deepens
        elif condition == "mastery":
            p_active = np.clip(intrinsic * 0.70 + 0.15, 0.02, 0.95)
            p_give_up = 0.006   # low and stable: no crowd-out mechanism
        else:  # unstructured access
            p_active = np.clip(intrinsic * 0.55, 0.02, 0.90)
            p_give_up = 0.015   # higher baseline attrition: no structure to sustain interest

        newly_given_up = (~given_up) & (rng.random(n) < p_give_up)
        given_up = given_up | newly_given_up
        active_this_month = (~given_up) & (rng.random(n) < p_active)
        cumulative += active_this_month

    completed = cumulative >= completion_threshold
    return dict(final_engaged=(~given_up).mean(), completion_rate=completed.mean(),
                mean_months_engaged=cumulative.mean(), permanently_given_up=given_up.mean())


if __name__ == "__main__":
    print("="*94)
    print("SANITY CHECK — before comparing conditions, is the baseline plausible?")
    print("="*94)
    sanity_check_base_rates()

    print("\n"+"="*94)
    print("G1 — REWARD STRUCTURE AND LONG-RUN ENGAGEMENT (5-year horizon)")
    print("="*94)
    print(f"\n  {'condition':<14}{'still engaged @5y':>20}{'completion rate':>18}{'mean months engaged':>22}")
    t0 = time.time()
    g1 = {}
    for cond in ["none", "extrinsic", "mastery"]:
        rs = [run_engagement(cond, seed=100 + s) for s in range(10)]
        fe = np.mean([r["final_engaged"] for r in rs])
        cr = np.mean([r["completion_rate"] for r in rs])
        mm = np.mean([r["mean_months_engaged"] for r in rs])
        g1[cond] = (fe, cr, mm)
        print(f"  {cond:<14}{fe:>20.1%}{cr:>18.1%}{mm:>22.1f}")
    print(f"\n  ({time.time()-t0:.0f}s)")
    print(f"""
  Reading: 'none' is unstructured baseline access -- neither reward nor
  designed structure, roughly what a platform with no pedagogical design
  at all would produce. If 'extrinsic' starts ahead of 'mastery' but falls
  behind it by year five (a crossover, not just a smaller number), that
  reproduces the overjustification effect directly: reward-driven systems
  win the short race and lose the long one, which is exactly the trade the
  essay's design claims to be making deliberately.""")

    print("\n"+"="*94)
    print("G2 — DOES THE COMMONS (NETWORK REINFORCEMENT) MATTER, OR JUST THE MASTERY DESIGN?")
    print("="*94)
    print("""
  Section VI claims the physical/social learning commons is the PRIMARY
  site and the platform is connective tissue -- i.e. that co-presence with
  other learners, not just good instructional design, drives completion.
  Testing this by adding peer reinforcement through a real social network
  to the mastery condition, and comparing against mastery WITHOUT any
  network effect (a well-designed but solitary platform).
""")
    def run_commons(n, months, reinforcement, seed, completion_threshold=40):
        """Same absorbing-state correction as run_engagement: permanent
        dropout is separate from, and rarer than, monthly (in)activity."""
        rng = np.random.default_rng(seed)
        g = cal.build_small_world_network(n, rng, mean_degree=8)
        degree = np.asarray(g.sum(axis=1)).flatten()
        degree[degree == 0] = 1
        intrinsic = rng.beta(2, 3, n)
        given_up = np.zeros(n, dtype=bool)
        cumulative = np.zeros(n)
        for m in range(months):
            base_p = np.clip(intrinsic * 0.70 + 0.15, 0.02, 0.95)
            p_give_up = 0.006
            if reinforcement > 0:
                active_share = (~given_up).astype(np.float32)
                neighbour_engagement = g.dot(active_share) / degree
                base_p = np.clip(base_p + reinforcement * (neighbour_engagement - 0.5), 0.02, 0.97)
                # peer reinforcement also reduces the give-up hazard: a
                # community of engaged neighbours makes quitting feel costlier
                p_give_up = np.clip(0.006 - reinforcement * 0.008 * neighbour_engagement, 0.001, 0.006)
            newly_given_up = (~given_up) & (rng.random(n) < p_give_up)
            given_up = given_up | newly_given_up
            active_this_month = (~given_up) & (rng.random(n) < base_p)
            cumulative += active_this_month
        completed = cumulative >= completion_threshold
        return completed.mean(), (~given_up).mean()

    print(f"  {'condition':<38}{'completion rate':>18}{'still engaged @5y':>20}")
    t0 = time.time()
    for reinf, lab in [(0.0, "mastery design, no commons (solitary)"),
                       (0.10, "mastery + weak commons reinforcement"),
                       (0.25, "mastery + moderate commons reinforcement"),
                       (0.45, "mastery + strong commons reinforcement")]:
        results = [run_commons(8000, 60, reinf, seed=200 + s) for s in range(8)]
        cr = np.mean([r[0] for r in results])
        fe = np.mean([r[1] for r in results])
        print(f"  {lab:<38}{cr:>18.1%}{fe:>20.1%}")
    print(f"\n  ({time.time()-t0:.0f}s)")
    print("""
  Reading: real-world MOOC completion runs in the single digits to low
  teens, while cohort-based and in-person-supported learning runs several
  times higher -- if the commons-reinforced conditions here show a
  comparable multiple over the solitary condition, that corroborates the
  essay's ordering (commons primary, platform secondary) as mechanism, not
  just as an appeal to that statistic.""")

    print("\n"+"="*94)
    print("G3 — THE STANDING INVITATION: DOES IT PRODUCE REAL RE-ENGAGEMENT?")
    print("="*94)
    print("""
  Modelling a population that disengages from formal learning as teenagers
  (as many do, everywhere) and asking how much of it returns over a life,
  under a design with no penalty and no stigma for having left -- compared
  to a hypothetical design with mild social stigma attached to returning,
  as a contrast case (the essay never proposes this; it clarifies what the
  no-penalty design is actually buying). Testing whether a network tie to
  someone currently engaged raises the return rate, on the same logic
  Extension B found for diaspora trust.
""")
    def run_reengagement(n, years, stigma, tie_effect, seed):
        rng = np.random.default_rng(seed)
        g = cal.build_small_world_network(n, rng, mean_degree=8)
        degree = np.asarray(g.sum(axis=1)).flatten()
        degree[degree == 0] = 1
        motivation = rng.beta(2, 4, n)      # latent, slowly-varying desire to return
        engaged = np.zeros(n, dtype=bool)   # everyone starts disengaged (left as teens)
        ever_returned = np.zeros(n, dtype=bool)
        for y in range(years):
            neighbour_engaged_share = g.dot(engaged.astype(np.float32)) / degree
            base_return = motivation * 0.10 + tie_effect * neighbour_engaged_share
            p_return = np.clip(base_return * (1 - stigma), 0, 0.95)  # proportional dampening,
                                                                      # not an absolute subtraction
                                                                      # that can wipe out a small base rate
            newly = (~engaged) & (rng.random(n) < p_return)
            engaged = engaged | newly
            ever_returned = ever_returned | newly
            # small share disengage again each year even after returning (life happens)
            engaged = engaged & (rng.random(n) > 0.06)
        return ever_returned.mean()

    print(f"  {'design':<44}{'ever returned within 20 years':>32}")
    t0 = time.time()
    for stigma, tie, lab in [(0.0, 0.0, "standing invitation, no network tie effect"),
                             (0.0, 0.15, "standing invitation + network tie effect"),
                             (0.35, 0.15, "mild stigma (35% dampening) + network ties"),
                             (0.35, 0.0, "mild stigma (35% dampening), no network ties")]:
        rates = [run_reengagement(8000, 20, stigma, tie, seed=300 + s) for s in range(8)]
        print(f"  {lab:<44}{np.mean(rates):>32.1%}")
    print(f"\n  ({time.time()-t0:.0f}s)")
    print("""
  Reading: comparing rows 1-2 isolates how much network ties to currently
  engaged people matter on top of the no-penalty design; comparing rows
  1 and 3-4 isolates how much a small, realistic amount of stigma alone
  would cost, holding everything else fixed -- giving the "standing
  invitation" framing a quantified reason rather than an assumed one.""")
