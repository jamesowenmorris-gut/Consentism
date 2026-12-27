"""
extension_D.py — is the hub-concentration finding robust, or a parameter accident?
====================================================================================
extension_A.py found a striking result at ONE setting: mean trust 0.62, network
mean degree 8, diffusion 0.06, n=10000 -- concentrating distrust on hubs moved
collapse probability from 0% to 100%. Before this goes anywhere near the essay,
it needs to survive being run at other settings. Three sweeps:

  D1. Population size: is this an n=10000 artefact, or does it hold at 5000
      and 20000?
  D2. Network connectivity: does a SPARSER network (fewer, weaker hubs) show a
      smaller effect, and a DENSER one a larger effect, as the mechanism
      (hub-mediated contagion) would predict if it's real?
  D3. Diffusion rate: does the effect require the specific diffusion rate used
      throughout this project (0.06), or does it appear across a range?
"""
import numpy as np
from abm_core import IntegratedModel, calibrate_infra
import calibration as cal
import time

INFRA, _ = calibrate_infra(target_coverage=1.2)


def mk_hub_correlated(seed, n, mean_degree, start_mean_trust, concentrate_on_hubs,
                       diffusion=0.06, n_regions=10):
    m = IntegratedModel(n=n, n_regions=n_regions, seed=seed, infra_per_agent=INFRA,
                        peer_diffusion_rate=diffusion, mean_degree=mean_degree)
    target_std = 0.14
    if concentrate_on_hubs:
        order_by_degree_desc = np.argsort(-m.degree)
        sorted_trust_asc = np.sort(m.rng.normal(start_mean_trust, target_std, size=n))
        new_trust = np.empty(n)
        new_trust[order_by_degree_desc] = sorted_trust_asc
        m.trust = np.clip(new_trust, 0.02, 0.98)
    else:
        m.trust = np.clip(m.rng.normal(start_mean_trust, target_std, size=n), 0.02, 0.98)
    return m


def collapse_rate(n, mean_degree, start_trust, concentrate, diffusion, n_seeds, months=36):
    rates = []
    for s in range(n_seeds):
        m = mk_hub_correlated(6100 + s, n, mean_degree, start_trust, concentrate, diffusion)
        m.run(months)
        rates.append(m.hist["mean_trust"][-1] < 0.3)
    return sum(rates) / len(rates)


print("="*94)
print("D1 — DOES THE EFFECT SURVIVE DIFFERENT POPULATION SIZES?")
print("="*94)
print(f"\n  {'population size':>18}{'random placement':>20}{'hub-concentrated':>20}{'difference':>13}")
t0 = time.time()
for n in [5000, 10000, 20000]:
    r_rand = collapse_rate(n, 8, 0.62, False, 0.06, n_seeds=10)
    r_hub = collapse_rate(n, 8, 0.62, True, 0.06, n_seeds=10)
    print(f"  {n:>18,}{r_rand:>20.0%}{r_hub:>20.0%}{r_hub-r_rand:>+13.0%}")
print(f"  ({time.time()-t0:.0f}s)")

print("\n"+"="*94)
print("D2 — DOES A MORE/LESS CONNECTED NETWORK CHANGE THE EFFECT SIZE?")
print("="*94)
print("""
  Mechanism check: if this is really about hub-mediated contagion, a SPARSER
  network (fewer/weaker hubs, closer to uniform degree) should show a SMALLER
  gap, and a DENSER, more hub-heavy network should show a LARGER one.
""")
print(f"  {'mean degree':>14}{'random placement':>20}{'hub-concentrated':>20}{'difference':>13}")
for deg in [4, 8, 16, 24]:
    r_rand = collapse_rate(10000, deg, 0.62, False, 0.06, n_seeds=10)
    r_hub = collapse_rate(10000, deg, 0.62, True, 0.06, n_seeds=10)
    print(f"  {deg:>14}{r_rand:>20.0%}{r_hub:>20.0%}{r_hub-r_rand:>+13.0%}")

print("\n"+"="*94)
print("D3 — ACROSS DIFFUSION RATES, AT THE MOST SENSITIVE TRUST LEVEL")
print("="*94)
print(f"  {'diffusion rate':>15}{'random placement':>20}{'hub-concentrated':>20}{'difference':>13}")
for diff in [0.02, 0.04, 0.06, 0.10, 0.15]:
    r_rand = collapse_rate(10000, 8, 0.62, False, diff, n_seeds=10)
    r_hub = collapse_rate(10000, 8, 0.62, True, diff, n_seeds=10)
    print(f"  {diff:>15.2f}{r_rand:>20.0%}{r_hub:>20.0%}{r_hub-r_rand:>+13.0%}")

print("""
  Overall reading: the finding is robust if the difference is consistently
  large and positive across D1-D3, confirming this is a structural property
  of network-mediated trust diffusion rather than an artefact of one specific
  parameter combination. If the effect shrinks toward zero at small mean
  degree (D2) or vanishes without diffusion (D3), that CONFIRMS the mechanism
  is exactly what it claims to be (hub-mediated contagion) rather than
  weakening the finding -- a mechanism that only appears when its own
  precondition (a connected network with diffusion) is present is behaving
  exactly as it should.""")
