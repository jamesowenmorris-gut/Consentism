"""
extension_B.py — testing an existing essay claim that has never been simulated
================================================================================
Section XVII / XIX ("sequenced generosity") claims that diaspora relationships
carry a network's reliability reputation into low-trust regions FASTER than
infrastructure can travel. This is a specific, falsifiable, network-structural
claim, and until this model existed nothing in the reproducibility package
could test it — a population-scalar model has no concept of a "tie" at all.

Setup: two disconnected communities, a high-trust ORIGIN (already through
staged rollout, trust ~0.85) and a low-trust DESTINATION (founding-era,
trust ~0.30, structurally short of infrastructure — a deficit region in the
sense of Section III's planetary modelling). Both start with their own
internal dynamics. A small number of long-range cross-ties (0 to a few
hundred, against populations of thousands) represent diaspora relationships.

Question: how many cross-ties are needed before the destination community's
trust trajectory is measurably improved, and does the effect appear even at
counts too small to move any resource across the boundary (i.e. is this a
genuinely INFORMATIONAL effect, separate from material aid)?
"""
import numpy as np
from abm_core import IntegratedModel, calibrate_infra
import calibration as cal
import time

INFRA, _ = calibrate_infra(target_coverage=1.2)


def build_diaspora_scenario(seed, n_origin=6000, n_destination=6000,
                            origin_trust=0.85, destination_trust=0.58,
                            destination_infra_mult=1.0,  # isolate the TRUST channel;
                                                          # no material shortfall confound
                            n_cross_ties=0, diffusion=0.06):
    rng = np.random.default_rng(seed)
    net = cal.build_two_community_network(n_origin, n_destination, rng,
                                          n_cross_ties=n_cross_ties)
    n_total = n_origin + n_destination
    region = np.zeros(n_total, dtype=int)
    region[n_origin:] = 1  # region 0 = origin, region 1 = destination

    m = IntegratedModel(n=n_total, n_regions=2, seed=seed, infra_per_agent=INFRA,
                        peer_diffusion_rate=diffusion, network=net, region_override=region)
    # origin starts mature; destination starts JUST BELOW the tipping boundary
    # located in extension_A.py (~0.60), so an intervention has room to matter
    # -- placing it deep in the certain-collapse zone (as the first version of
    # this script did, at 0.30) makes any interv ention irrelevant by
    # construction, which is exactly what that run showed and taught nothing.
    m.trust[:n_origin] = np.clip(np.random.default_rng(seed+1).normal(origin_trust, 0.08, n_origin), 0.05, 0.98)
    m.trust[n_origin:] = np.clip(np.random.default_rng(seed+2).normal(destination_trust, 0.06, n_destination), 0.05, 0.98)
    m.capacity_shock[1] = 1 - destination_infra_mult
    return m


print("="*94)
print("DOES A HANDFUL OF DIASPORA TIES MEASURABLY HELP A LOW-TRUST DESTINATION?")
print("="*94)
print(f"\n  origin: trust~0.85, well-resourced | destination: trust~0.58 (near the ~0.60")
print(f"  tipping boundary located in extension_A.py), resources otherwise adequate")
print(f"  populations: 6,000 each | testing cross-tie counts against destination trust\n")

t0 = time.time()
print(f"  {'cross-ties':>12}{'dest. trust @12mo':>20}{'dest. trust @24mo':>20}{'dest. trust @36mo':>20}{'dest. collapsed?':>18}")
tie_counts = [0, 5, 20, 60, 150, 400]
results = {}
for ties in tie_counts:
    dest_traj = {12: [], 24: [], 36: []}
    n_collapsed = 0
    n_seeds = 8
    for s in range(n_seeds):
        m = build_diaspora_scenario(seed=3000 + s, n_cross_ties=ties)
        for month in range(36):
            m.step()
            if month + 1 in (12, 24, 36):
                dest_trust = m.trust[m.region == 1].mean()
                dest_traj[month + 1].append(dest_trust)
        if m.trust[m.region == 1].mean() < 0.3:
            n_collapsed += 1
    results[ties] = dest_traj
    print(f"  {ties:>12}{np.mean(dest_traj[12]):>17.3f}   {np.mean(dest_traj[24]):>17.3f}   "
          f"{np.mean(dest_traj[36]):>17.3f}   {n_collapsed}/{n_seeds:>13}")

print(f"\n  ({time.time()-t0:.0f}s, {len(tie_counts)*8} model runs of 36 months each)")

print(f"""
  Context: several of the tested tie counts are tiny relative to the
  population (400 ties among 6,000 people is under 7% of individuals having
  even ONE cross-community connection). If destination trust improves
  meaningfully even at the smallest counts (5-20 ties), that supports the
  essay's claim in its strongest form: a handful of relationships can matter
  disproportionately. If improvement only appears at hundreds of ties, the
  claim survives but should be qualified — 'a handful' would be doing less
  work than the essay implies, and the mechanism would look more like
  ordinary network connectivity than a special diaspora effect.""")

print("\n"+"="*94)
print("IS THIS A GENUINELY NEW EFFECT, OR JUST 'MORE NEIGHBOURS'?")
print("="*94)
print("""
  A sceptical reading: maybe any additional edges help, regardless of WHERE
  they connect to — i.e. this isn't about diaspora ties specifically, just
  about the destination community having a slightly denser network. Testing
  this by comparing cross-ties (origin-to-destination) against the SAME
  NUMBER of extra ties added WITHIN the destination community alone.
""")

def build_within_tie_scenario(seed, n_destination=6000, destination_trust=0.58,
                               destination_infra_mult=1.0, n_extra_ties=0, diffusion=0.06):
    rng = np.random.default_rng(seed)
    import networkx as nx
    m1 = max(2, cal.NETWORK_MEAN_DEGREE // 2)
    g = nx.powerlaw_cluster_graph(n_destination, m1, cal.NETWORK_REWIRE_PROB,
                                   seed=int(rng.integers(0, 1e9)))
    if n_extra_ties > 0:
        nodes = list(g.nodes)
        src = rng.choice(nodes, size=n_extra_ties)
        dst = rng.choice(nodes, size=n_extra_ties)
        g.add_edges_from(zip(src, dst))
    net = nx.to_scipy_sparse_array(g, format="csr", dtype=np.float32)
    m = IntegratedModel(n=n_destination, n_regions=1, seed=seed, infra_per_agent=INFRA,
                        peer_diffusion_rate=diffusion, network=net,
                        region_override=np.zeros(n_destination, dtype=int))
    m.trust[:] = np.clip(np.random.default_rng(seed+2).normal(destination_trust, 0.10, n_destination), 0.05, 0.98)
    m.capacity_shock[0] = 1 - destination_infra_mult
    return m

print(f"  {'extra ties':>12}{'cross-community (diaspora)':>30}{'within-community only':>25}")
for ties in [20, 150, 400]:
    within_traj = []
    for s in range(8):
        m = build_within_tie_scenario(seed=4000 + s, n_extra_ties=ties)
        m.run(36)
        within_traj.append(m.trust.mean())
    cross_val = np.mean(results[ties][36]) if ties in results else float('nan')
    print(f"  {ties:>12}{cross_val:>30.3f}{np.mean(within_traj):>25.3f}")

print("""
  Reading: if cross-community ties help substantially more than the same
  number of within-community ties, the effect is specifically about
  CONNECTING to an already-trusting population, not just general network
  density — which is the essay's actual claim. If they help about the same
  amount, the "diaspora" framing is not doing real work in the model; any
  source of extra connectivity would do, and the essay's claim should be
  revised to say so.""")
