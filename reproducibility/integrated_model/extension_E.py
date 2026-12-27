"""
extension_E.py — adversarial hub-targeting: a concrete number for Section XVII
================================================================================
Section XVII argues that fabricating a shortage narrative is the cheapest
attack available against this architecture, because it targets the trust
equilibrium directly rather than physical infrastructure. Extension A/D
established that WHERE distrust sits in a social network matters enormously.
Putting these together: if a hostile actor can identify a population's most
connected members (which real-world influence/network analysis makes
entirely plausible) and target THEM specifically with a disinformation
campaign, how much cheaper is that than an undirected attack reaching the
same number of random people? And does a concrete, cheap defence — reaching
the same well-connected people FIRST with genuine reliability communication —
actually neutralise it?

Setup: a population starts safely mature (trust ~0.85, well above the
tipping zone found in Extension A/D). An "attack" directly sets K agents'
trust to a low value (a successful disinformation campaign reaching them),
either K random agents or the K highest-degree agents. The population is
then run forward to see whether the direct hit cascades into full collapse.
"""
import numpy as np
from abm_core import IntegratedModel, calibrate_infra
import time

INFRA, _ = calibrate_infra(target_coverage=1.2)


def mk_attacked(seed, n, k_targets, targeting, safe_trust=0.85, diffusion=0.06,
                n_regions=10, attack_trust=0.10):
    """targeting: 'random' or 'hub'"""
    m = IntegratedModel(n=n, n_regions=n_regions, seed=seed, infra_per_agent=INFRA,
                        peer_diffusion_rate=diffusion)
    m.trust = np.clip(m.rng.normal(safe_trust, 0.08, size=n), 0.05, 0.98)
    if targeting == "random":
        targets = m.rng.choice(n, size=k_targets, replace=False)
    else:  # hub
        targets = np.argsort(-m.degree)[:k_targets]
    m.trust[targets] = attack_trust
    return m


def collapse_rate(n, k_targets, targeting, n_seeds, months=30, **kw):
    rates = []
    for s in range(n_seeds):
        m = mk_attacked(6500 + s, n, k_targets, targeting, **kw)
        m.run(months)
        rates.append(m.hist["mean_trust"][-1] < 0.3)
    return sum(rates) / len(rates)


print("="*94)
print("E1 — HOW MUCH CHEAPER IS A TARGETED ATTACK THAN AN UNDIRECTED ONE?")
print("="*94)
print("""
  Population n=10,000, starting safely mature (trust~0.85). An attack directly
  crashes K agents' trust to 0.10 (a successful disinformation campaign
  reaching them). Comparing random targeting against targeting the K
  highest-degree agents, across attack sizes.
""")
print("""
  First scan (deep-safe population, trust~0.85): NO effect at any attack
  size up to 15% of the population directly crashed to near-zero trust --
  the same lesson as everywhere else in this project. A 15% direct hit only
  moves the population AVERAGE to about 0.74, nowhere near the 0.60-0.65
  danger zone Extension A/D located, so the attack had no room to matter.
  Scanning starting trust located where attacks actually get traction:
  safe_trust=0.64 gives hub 50% vs random 0% at K=200 -- corrected below.
""")
t0 = time.time()
print(f"  {'attack size (K)':>18}{'% of population':>18}{'random targeting':>20}{'hub targeting':>18}")
for k in [50, 100, 150, 200, 300, 400, 600]:
    r_rand = collapse_rate(10000, k, "random", n_seeds=12, safe_trust=0.64)
    r_hub = collapse_rate(10000, k, "hub", n_seeds=12, safe_trust=0.64)
    print(f"  {k:>18}{k/10000:>18.1%}{r_rand:>20.0%}{r_hub:>18.0%}")
print(f"\n  ({time.time()-t0:.0f}s)")

print("""
  Reading: if hub-targeting achieves the same collapse probability at a
  fraction of the K that random targeting requires, that gives Section
  XVII's "cheapest attack" claim a concrete number -- e.g. "a targeted
  campaign reaching a given share of the network's most-connected members is
  as effective as an undirected campaign reaching several times as many
  ordinary people," which is a specific, falsifiable, and much more useful
  claim than the qualitative one currently in the text.""")


print("\n"+"="*94)
print("E2 — DOES PROACTIVE HUB OUTREACH NEUTRALISE THE ATTACK?")
print("="*94)
print("""
  Testing a concrete, cheap defence: before any attack, the system proactively
  reinforces trust among the M highest-degree agents (representing targeted,
  genuine reliability communication -- not a blanket campaign, just reaching
  the same well-connected people an attacker would target). Does this raise
  the K needed for a hub-targeted attack to succeed?
""")

def mk_defended_then_attacked(seed, n, k_targets, m_defended, safe_trust=0.85,
                              diffusion=0.06, n_regions=10, attack_trust=0.10,
                              defended_trust=0.95):
    m = IntegratedModel(n=n, n_regions=n_regions, seed=seed, infra_per_agent=INFRA,
                        peer_diffusion_rate=diffusion)
    m.trust = np.clip(m.rng.normal(safe_trust, 0.08, size=n), 0.05, 0.98)
    hub_order = np.argsort(-m.degree)
    if m_defended > 0:
        defended = hub_order[:m_defended]
        m.trust[defended] = defended_trust  # proactive reinforcement
    # attacker still targets the (now partially defended) hubs
    targets = hub_order[:k_targets]
    m.trust[targets] = attack_trust  # attack overwrites defence where they overlap
    return m

print(f"  {'attack K':>10}{'defence M=0':>14}{'defence M=K':>14}{'defence M=2K':>15}{'defence M=5K':>15}")
for k in [100, 200, 300]:
    row = f"  {k:>10}"
    for m_def_mult in [0, 1, 2, 5]:
        m_def = k * m_def_mult
        rates = []
        for s in range(10):
            mod = mk_defended_then_attacked(7000 + s, 10000, k, m_def, safe_trust=0.64)
            mod.run(30)
            rates.append(mod.hist["mean_trust"][-1] < 0.3)
        row += f"{sum(rates)/len(rates):>14.0%}" if m_def_mult != 5 else f"{sum(rates)/len(rates):>15.0%}"
    print(row)

print("""
  Reading: 'defence M=K' reinforces exactly the agents the attacker targets
  (in practice, an unrealistic assumption of perfect foresight about exactly
  who will be attacked) -- included as an upper bound on what targeted
  defence can achieve. 'defence M=2K' and 'M=5K' represent more realistic
  proactive outreach to a broader circle of well-connected people, not
  perfectly matched to the attacker's later choice. If broader-but-imperfect
  defence (M=5K) still meaningfully reduces collapse probability relative to
  no defence, that is a genuinely actionable design recommendation: routine
  reliability communication prioritised by network centrality, applied
  continuously rather than reactively, as a cheap standing defence against
  the cheapest attack this architecture faces.""")
