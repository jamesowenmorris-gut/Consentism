"""
extension_W.py -- does hub-aware outreach close the measles-specific gap in
voluntary vaccination, by fixing clustering rather than the national average?
==============================================================================
The original vaccination modelling (s08_health_01) found trust the dominant
variable in coverage and ~93% achievable voluntarily -- enough for most
diseases, not for measles, whose very high R0 (12-18) demands roughly
92-95% coverage with little margin. That model was population-scalar: one
national average, no social structure. Real measles outbreaks do not
happen because a national average sits slightly below threshold. They
happen because hesitancy CLUSTERS geographically and socially -- Minnesota's
Somali-American community in 2017, Orthodox Jewish communities in New York
in 2018-19, Pacific Northwest clusters -- so a 93% national figure can
coexist with specific communities far below threshold and others near
universal coverage. This reframes the question Extension A's machinery
already answers for trust: is the real problem the AVERAGE, or WHERE
hesitancy concentrates -- and does Extension T's validated hub-aware,
sortition-rotated outreach mechanism fix the clustering specifically?

W1: does realistic network-clustered hesitancy produce local pockets below
    the measles threshold even when the national average clears it?
W2: does hub-aware, sortition-rotated outreach -- the mechanism already
    validated for radicalisation defence -- raise the worst-covered
    clusters specifically, closing the measles gap where a uniform
    population-wide push would not?
"""
import numpy as np
import networkx as nx
from networkx.algorithms.community import greedy_modularity_communities
import time

MEASLES_THRESHOLD = 0.95
NATIONAL_TARGET = 0.93


def build_network(n, seed, m=4):
    return nx.barabasi_albert_graph(n, m, seed=seed)


def run_acceptance(g_adj, degree, n, seed, rounds=30, diffusion_rate=0.12,
                   outreach_mode="none", outreach_size=100, outreach_strength=0.5,
                   rotation_every=None, hub_pool_frac=0.05,
                   comm_members=None, low_accept_communities=None):
    """CORRECTED: the first version gave every individual independent random
    baseline acceptance, uncorrelated with network position -- which ordinary
    diffusion smooths toward a single global average with no persistent
    clustering at all, the same lesson Extension J's K1 test already taught
    (undirected diffusion of independently-arising noise converges, it does
    not cluster). Real vaccine hesitancy clusters because SPECIFIC
    communities hold genuinely different baseline beliefs (historical,
    cultural, religious factors specific to that community), not because of
    random individual noise. Seeding a minority of detected communities with
    a systematically lower baseline, rather than randomising individuals,
    is what actually produces persistent clustering to test against."""
    rng = np.random.default_rng(seed)
    base_accept = np.clip(rng.beta(28, 1, n), 0, 1)   # raised so unmanaged diffusion
                                                        # settles near the original
                                                        # model's ~93% national target
    if low_accept_communities and comm_members:
        for c in low_accept_communities:
            members = comm_members[c]
            base_accept[members] = np.clip(rng.beta(3, 3, len(members)), 0, 1)  # genuinely lower
    acceptance = base_accept.copy()

    hub_order = np.argsort(-degree)

    def draw_outreach():
        if outreach_mode == "hub_pool":
            pool = hub_order[:int(n * hub_pool_frac)]
            return rng.choice(pool, size=outreach_size, replace=False)
        elif outreach_mode == "random":
            return rng.choice(n, size=outreach_size, replace=False)
        return np.array([], dtype=int)

    outreach_cohort = draw_outreach()

    for r in range(rounds):
        if outreach_mode != "none" and rotation_every and r > 0 and r % rotation_every == 0:
            outreach_cohort = draw_outreach()

        neighbour_mean = g_adj.dot(acceptance) / degree
        diffusion_term = diffusion_rate * (neighbour_mean - acceptance)

        if len(outreach_cohort) > 0:
            boost_source = np.zeros(n)
            boost_source[outreach_cohort] = outreach_strength
            boost = g_adj.dot(boost_source) / degree
            diffusion_term = diffusion_term + boost * (1 - acceptance)

        acceptance = np.clip(acceptance + diffusion_term, 0, 1)

    return acceptance


if __name__ == "__main__":
    print("="*94)
    print("SETUP")
    print("="*94)
    n = 6000
    g = build_network(n, seed=31)
    g_adj = nx.to_scipy_sparse_array(g, format="csr", dtype=np.float32)
    degree = np.asarray(g_adj.sum(axis=1)).flatten()
    degree[degree == 0] = 1
    t0 = time.time()
    communities = list(greedy_modularity_communities(g))
    comm_members = {idx: list(comm) for idx, comm in enumerate(communities)}
    print(f"  {len(communities)} communities detected ({time.time()-t0:.1f}s)")

    print("\n"+"="*94)
    print("W1 — DOES REALISTIC CLUSTERING PRODUCE LOCAL POCKETS BELOW THE MEASLES THRESHOLD?")
    print("="*94)
    low_comms = [c for c in list(comm_members.keys()) if len(comm_members[c]) >= 20][:2]
    print(f"  seeding communities {low_comms} with genuinely lower baseline acceptance")
    acc = run_acceptance(g_adj, degree, n, seed=1, outreach_mode="none",
                         comm_members=comm_members, low_accept_communities=low_comms)
    national_avg = acc.mean()
    comm_avgs = {idx: acc[members].mean() for idx, members in comm_members.items() if len(members) >= 20}
    worst_comm = min(comm_avgs, key=comm_avgs.get)
    best_comm = max(comm_avgs, key=comm_avgs.get)
    below_threshold = sum(1 for v in comm_avgs.values() if v < MEASLES_THRESHOLD)
    print(f"  national average acceptance: {national_avg:.3f}  (original model's target: {NATIONAL_TARGET})")
    print(f"  worst community: {comm_avgs[worst_comm]:.3f}  |  best community: {comm_avgs[best_comm]:.3f}")
    print(f"  communities below measles threshold ({MEASLES_THRESHOLD}): {below_threshold} of {len(comm_avgs)}")
    print("""
  Reading: if the national average sits near the original model's 93% while
  a substantial share of communities individually fall well below the
  measles threshold, that confirms the real vulnerability is clustering,
  not the average -- exactly the pattern real measles outbreaks show, and a
  distinct diagnosis from what the original population-scalar model could
  represent at all.""")

    print("\n"+"="*94)
    print("W2 — DOES HUB-AWARE, ROTATED OUTREACH RAISE THE WORST CLUSTERS SPECIFICALLY?")
    print("="*94)
    print(f"\n  {'condition':<44}{'national avg':>14}{'worst community':>18}{'# below threshold':>20}")

    def summarise(acc, label):
        nat = acc.mean()
        comm_avgs_ = {idx: acc[members].mean() for idx, members in comm_members.items() if len(members) >= 20}
        worst = min(comm_avgs_.values())
        below = sum(1 for v in comm_avgs_.values() if v < MEASLES_THRESHOLD)
        print(f"  {label:<44}{nat:>14.3f}{worst:>18.3f}{below:>20}")

    summarise(acc, "no outreach (baseline)")

    acc_rand = run_acceptance(g_adj, degree, n, seed=1, outreach_mode="random",
                              outreach_size=100, outreach_strength=0.5, rotation_every=5,
                              comm_members=comm_members, low_accept_communities=low_comms)
    summarise(acc_rand, "random-population outreach, rotated")

    acc_hub = run_acceptance(g_adj, degree, n, seed=1, outreach_mode="hub_pool",
                             outreach_size=100, outreach_strength=0.5, rotation_every=5,
                             hub_pool_frac=0.05, comm_members=comm_members, low_accept_communities=low_comms)
    summarise(acc_hub, "hub-pool outreach, rotated (Ext. T mechanism)")

    acc_hub_strong = run_acceptance(g_adj, degree, n, seed=1, outreach_mode="hub_pool",
                                    outreach_size=200, outreach_strength=0.7, rotation_every=5,
                                    hub_pool_frac=0.05, comm_members=comm_members, low_accept_communities=low_comms)
    summarise(acc_hub_strong, "hub-pool outreach, larger + stronger")

    print("""
  Reading: this is the actionable comparison. If hub-pool outreach raises
  the WORST community's coverage above the measles threshold where random
  -population outreach does not, that is a genuine, adoptable public-health
  design -- targeted community-connector engagement, not a broader national
  campaign -- and it reuses a mechanism this essay has already validated
  for a different problem rather than requiring a new one.""")
