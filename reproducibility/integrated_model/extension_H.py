"""
extension_H.py — how real is the exit right, mechanically?
==============================================================================
Section V's central claim is that a funded, unconditional re-entry pathway
converts exit from a formal permission into a live option -- and it explicitly
concedes the limit: "this society can guarantee to receive anyone who reaches
it. It cannot guarantee that everyone can reach it." That limit has never
been modelled, only stated. Three separate questions:

  H1. Does AWARENESS that the door exists actually propagate through a
      sealed community's own internal network, on top of the slow external
      leak already specified in s03 (rare "sealing failure" events)?
  H2. Can community gatekeepers -- plausibly sitting at the same structural
      hub positions that made distrust so effective in Extension A/D --
      actively suppress that spread, and how much does it matter?
  H3. Given awareness, does FUNDING actually change whether people act on
      it, and does social proof from others who already left and are known
      to be thriving add anything on top?

Reuses the calibrated network tools throughout, and the same leak mechanic
s03_provisioning_01 already specified for external contact, rather than
inventing a disconnected new one.
"""
import numpy as np
import calibration as cal
import time

BASE_LEAK = 0.004     # s03's external leak rate: slow background contact
JUMP_LEAK = 0.02       # s03's "rare sealing failure" magnitude
JUMP_PROB = 0.03       # s03's rare sealing failure probability, per year


def run_awareness(n, years, seed, internal_diffusion=0.0, suppress_on_hubs=False,
                  mean_degree=8):
    rng = np.random.default_rng(seed)
    g = cal.build_small_world_network(n, rng, mean_degree=mean_degree)
    degree = np.asarray(g.sum(axis=1)).flatten()
    degree[degree == 0] = 1
    aware = np.zeros(n, dtype=bool)

    if suppress_on_hubs:
        # gatekeepers -- plausibly the same well-connected figures Extension
        # A/D found so consequential for trust -- actively dampen the spread
        # of awareness through their own high-degree position
        suppression = np.clip(1 - (degree / degree.max()) * 0.85, 0.15, 1.0)
    else:
        suppression = np.ones(n)

    hist = []
    for y in range(years):
        leak = BASE_LEAK + (JUMP_LEAK if rng.random() < JUMP_PROB else 0.0)
        aware = aware | ((~aware) & (rng.random(n) < leak))
        if internal_diffusion > 0:
            aware_neighbour_share = g.dot(aware.astype(np.float32)) / degree
            p_learn = internal_diffusion * aware_neighbour_share * suppression
            aware = aware | ((~aware) & (rng.random(n) < p_learn))
        hist.append(aware.mean())
    return hist, g, degree


def run_departure(n, years, seed, funded=True, social_proof=0.0, internal_diffusion=0.15):
    rng = np.random.default_rng(seed)
    g = cal.build_small_world_network(n, rng, mean_degree=8)
    degree = np.asarray(g.sum(axis=1)).flatten()
    degree[degree == 0] = 1
    aware = np.zeros(n, dtype=bool)
    departed = np.zeros(n, dtype=bool)
    push = rng.beta(2, 5, n)          # heterogeneous dissatisfaction/desire to leave; most people low

    offer_strength = 0.16 if funded else 0.035   # the actual comparison this experiment tests

    for y in range(years):
        leak = BASE_LEAK + (JUMP_LEAK if rng.random() < JUMP_PROB else 0.0)
        aware = aware | ((~aware) & (rng.random(n) < leak))
        aware_neighbour_share = g.dot(aware.astype(np.float32)) / degree
        aware = aware | ((~aware) & (rng.random(n) < internal_diffusion * aware_neighbour_share))

        departed_neighbour_share = g.dot(departed.astype(np.float32)) / degree
        p_leave = np.clip(push * offer_strength + social_proof * departed_neighbour_share, 0, 0.6)
        newly = aware & (~departed) & (rng.random(n) < p_leave)
        departed = departed | newly

    return departed.mean(), aware.mean()


if __name__ == "__main__":
    print("="*94)
    print("SANITY CHECK — plausible range before comparing conditions")
    print("="*94)
    h, _, _ = run_awareness(5000, 40, seed=1, internal_diffusion=0.0)
    print(f"  external leak only, 40 years: {h[-1]:.1%} aware "
          f"(s03's original model reached ~85% by year 40 on the same leak mechanic)")

    print("\n"+"="*94)
    print("H1 — DOES AWARENESS PROPAGATE THROUGH THE ENCLAVE'S OWN NETWORK?")
    print("="*94)
    print(f"\n  {'internal diffusion rate':>26}{'aware @10y':>13}{'aware @20y':>13}{'aware @40y':>13}")
    t0 = time.time()
    for diff in [0.0, 0.02, 0.05, 0.10, 0.20]:
        rs = [run_awareness(8000, 40, seed=10 + s, internal_diffusion=diff)[0] for s in range(8)]
        a10 = np.mean([r[9] for r in rs])
        a20 = np.mean([r[19] for r in rs])
        a40 = np.mean([r[39] for r in rs])
        print(f"  {diff:>26.2f}{a10:>13.1%}{a20:>13.1%}{a40:>13.1%}")
    print(f"\n  ({time.time()-t0:.0f}s)")
    print("""
  Reading: at zero internal diffusion, awareness depends entirely on the
  slow external leak alone -- word of mouth WITHIN the enclave adds nothing.
  Any internal diffusion rate above zero means the people who learn from
  outside contact go on to tell others, which is what actually happens in
  real communities and is a mechanism the original population-scalar model
  had no way to represent at all.""")

    print("\n"+"="*94)
    print("H2 — CAN GATEKEEPERS SUPPRESS IT BY SITTING AT NETWORK HUBS?")
    print("="*94)
    print(f"\n  {'internal diffusion':>20}{'no suppression @40y':>22}{'hub suppression @40y':>23}{'difference':>13}")
    for diff in [0.05, 0.10, 0.20]:
        rs_none = [run_awareness(8000, 40, seed=20 + s, internal_diffusion=diff, suppress_on_hubs=False)[0][-1] for s in range(8)]
        rs_hub = [run_awareness(8000, 40, seed=20 + s, internal_diffusion=diff, suppress_on_hubs=True)[0][-1] for s in range(8)]
        m_none, m_hub = np.mean(rs_none), np.mean(rs_hub)
        print(f"  {diff:>20.2f}{m_none:>22.1%}{m_hub:>23.1%}{m_hub-m_none:>+13.1%}")
    print("""
  Reading: the same structural position that made distrust so effective at
  spreading (Extension A/D) plausibly makes suppression effective at
  blocking a message, for exactly the mirror-image reason -- a hub who
  actively counter-messages reaches disproportionately many people with the
  discouragement, not just the encouragement. If hub-based suppression
  measurably slows awareness relative to no suppression, that is a genuine,
  previously unstated cost: the same network property this essay has used
  to explain fragility elsewhere also explains how a sealed community's own
  leadership could keep it sealed without breaking any rule this framework
  could reach, since non-contact stewardship forbids intervening inside.""")

    print("\n"+"="*94)
    print("H3 — GIVEN AWARENESS, DOES FUNDING CHANGE WHETHER PEOPLE ACT ON IT?")
    print("="*94)
    print(f"\n  {'design':<44}{'departed @30y':>15}{'aware @30y':>13}{'departed | aware':>18}")
    t0 = time.time()
    for funded, proof, lab in [
        (True, 0.0, "funded welcome, no social proof"),
        (True, 0.12, "funded welcome + social proof from leavers"),
        (False, 0.0, "unfunded (formal permission only), no proof"),
        (False, 0.12, "unfunded + social proof from leavers"),
    ]:
        results = [run_departure(8000, 30, seed=30 + s, funded=funded, social_proof=proof) for s in range(8)]
        dep = np.mean([r[0] for r in results])
        aware_ = np.mean([r[1] for r in results])
        cond = dep / aware_ if aware_ > 0 else float('nan')
        print(f"  {lab:<44}{dep:>15.1%}{aware_:>13.1%}{cond:>18.1%}")
    print(f"\n  ({time.time()-t0:.0f}s)")
    print("""
  Reading: 'departed | aware' isolates the CONVERSION rate -- given that
  someone knows the door exists, how often do they actually walk through
  it, which is precisely the gap between a formal right and a live option
  that Section V's funded-welcome argument claims to close. If funding
  raises this conditional rate substantially, that is direct mechanistic
  support for the claim, not just the assertion that funded reception
  "matters enormously" -- and if social proof from people already known to
  be thriving adds a further, independent effect on top of funding, that
  supports treating awareness itself as something that compounds through
  relationships, not merely something that either exists or doesn't.""")
