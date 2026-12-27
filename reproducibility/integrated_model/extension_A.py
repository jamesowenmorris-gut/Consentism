"""
extension_A.py — hardening the diffusion-fragility finding
============================================================
Experiment A in experiments.py found, at a single point (starting trust 0.60,
n=10 seeds), that peer diffusion moves the collapse rate from 10% to 90%.
That is a striking result from a small sample at one setting. This extends it
two ways:

  A1. A finer grid of starting trust x diffusion rate, more seeds, to map the
      actual shape and width of the affected band rather than one point.
  A2. WHO is distrustful, not just how much distrust exists: holding the
      population MEAN trust fixed, does concentrating low trust on
      high-degree hub nodes make collapse more likely than distributing the
      same low trust randomly across the network? This is the sharper,
      more policy-relevant version of the diffusion question — an aggregate
      model cannot represent it at all, because it has no concept of degree.
"""
import numpy as np
from abm_core import IntegratedModel, calibrate_infra
import calibration as cal
import time

INFRA, _ = calibrate_infra(target_coverage=1.2)


def run_batch(builder, months, n_seeds, **kw):
    out = []
    for s in range(n_seeds):
        m = builder(seed=2000 + s, **kw)
        m.run(months)
        out.append(m)
    return out


def mk_fixed_trust(seed, diffusion, start_trust):
    m = IntegratedModel(n=10000, n_regions=10, seed=seed, infra_per_agent=INFRA,
                        peer_diffusion_rate=diffusion)
    m.trust = np.clip(m.trust - m.trust.mean() + start_trust, 0.02, 0.98)
    return m


print("="*94)
print("A1 — MAPPING THE TIPPING BAND (finer grid, more seeds)")
print("="*94)
t0 = time.time()
grid = [0.52, 0.55, 0.58, 0.60, 0.62, 0.65, 0.68]
diffusion_rates = [0.0, 0.03, 0.06, 0.12]
print(f"\n  {'start trust':>12}" + "".join(f"{'diff='+str(d):>12}" for d in diffusion_rates))
results_A1 = {}
for st in grid:
    row = f"  {st:>12.2f}"
    for d in diffusion_rates:
        models = run_batch(mk_fixed_trust, months=36, n_seeds=12, diffusion=d, start_trust=st)
        ft = [m.hist["mean_trust"][-1] for m in models]
        rate = sum(1 for t in ft if t < 0.3) / len(ft)
        results_A1[(st, d)] = rate
        row += f"{rate:>12.0%}"
    print(row)
print(f"\n  ({time.time()-t0:.0f}s, {len(grid)*len(diffusion_rates)*12} model runs)")

# locate the band width for the no-diffusion and max-diffusion cases
def band_width(diff):
    on = [st for st in grid if 0.05 < results_A1[(st, diff)] < 0.95]
    return (min(on), max(on)) if on else (None, None)
print(f"\n  uncertain band (10-90% collapse rate), no diffusion:  {band_width(0.0)}")
print(f"  uncertain band (10-90% collapse rate), max diffusion: {band_width(0.12)}")
print("""
  Reading: if the band is similar width but SHIFTED to higher trust under
  diffusion, that means diffusion raises the trust level a population needs
  to reach before it is safe — a direct, quantifiable revision to Section
  III's staged-rollout target. If the band widens or sharpens instead, that
  is a different and separately important finding (more volatility rather
  than a higher bar).""")


print("\n"+"="*94)
print("A2 — DOES *WHERE* DISTRUST SITS MATTER, HOLDING THE MEAN FIXED?")
print("="*94)
print("""
  Same population mean trust in both conditions. In 'hub-concentrated', the
  lowest-trust agents are assigned preferentially to the highest-degree
  nodes. In 'random', trust is assigned independent of network position
  (the default). Both use diffusion, so any difference is attributable
  purely to WHO the distrustful agents are connected to.
""")

def mk_hub_correlated(seed, start_mean_trust, concentrate_on_hubs, diffusion=0.06):
    m = IntegratedModel(n=10000, n_regions=10, seed=seed, infra_per_agent=INFRA,
                        peer_diffusion_rate=diffusion)
    n = m.n
    target_std = 0.14
    if concentrate_on_hubs:
        # assign the LOWEST trust values to the HIGHEST-degree nodes:
        # sort agents by degree (descending), sort a fresh trust draw
        # ascending, and match them up rank-for-rank.
        order_by_degree_desc = np.argsort(-m.degree)
        sorted_trust_asc = np.sort(m.rng.normal(start_mean_trust, target_std, size=n))
        new_trust = np.empty(n)
        new_trust[order_by_degree_desc] = sorted_trust_asc
        m.trust = np.clip(new_trust, 0.02, 0.98)
    else:
        m.trust = np.clip(m.rng.normal(start_mean_trust, target_std, size=n), 0.02, 0.98)
    return m

print(f"  {'start mean trust':>18}{'random placement':>20}{'hub-concentrated':>20}{'difference':>13}")
for st in [0.55, 0.58, 0.60, 0.62, 0.65]:
    r_rand = run_batch(mk_hub_correlated, months=36, n_seeds=15, start_mean_trust=st, concentrate_on_hubs=False)
    r_hub = run_batch(mk_hub_correlated, months=36, n_seeds=15, start_mean_trust=st, concentrate_on_hubs=True)
    rate_rand = sum(1 for m in r_rand if m.hist["mean_trust"][-1] < 0.3) / len(r_rand)
    rate_hub = sum(1 for m in r_hub if m.hist["mean_trust"][-1] < 0.3) / len(r_hub)
    print(f"  {st:>18.2f}{rate_rand:>20.0%}{rate_hub:>20.0%}{rate_hub-rate_rand:>+13.0%}")

print("""
  Reading: a positive difference means concentrating the SAME amount of
  population-level distrust onto well-connected people is more dangerous
  than distributing it randomly — because hubs have outsized influence on
  their many neighbours' diffusion updates. If confirmed, this has a direct
  institutional implication the essay does not currently contain: reliability
  failures affecting well-connected community members (who by definition
  touch more of the social network) deserve disproportionate priority in
  the buffer and mitigation systems of Section III, not equal priority
  weighted only by number of people affected.""")
