"""
extension_Y.py -- is "wrongs go unreported" one problem or two, and does the
now-twice-validated hub-aware mechanism transfer a third time?
==============================================================================
The ledger states: "some wrongs go unreported, because personal records stay
private and no ledger complete enough to catch every hidden wrong is
compatible with the privacy this architecture otherwise guarantees." This
bundles two genuinely different things. Some wrongs are known only through
private information nobody chooses to disclose -- foreclosed by the privacy
commitment itself, a real ceiling no mechanism should try to remove. But
real underreporting research (crime victimisation surveys consistently show
large gaps between wrongs experienced and wrongs reported -- sexual assault
reporting commonly cited around 20-30%, workplace harassment similarly)
attributes most of the gap to fear of retaliation, distrust that reporting
helps, not knowing how or where to report, and social normalisation that
varies sharply by community -- a diffusion and trust problem, not an
information-invisibility problem. This is exactly the shape of problem the
hub-aware, sortition-rotated mechanism validated in Extensions T (radical
-isation defence) and W (measles outreach) was built for. Testing whether
it transfers a third time is itself informative about how general the
mechanism actually is, independent of whether this specific application
succeeds.

Y1: does reporting PROPENSITY (as opposed to the wrong itself) cluster by
    community the way vaccine hesitancy and radicalisation sentiment did,
    with real underreporting research suggesting the same community-level
    variation drives real-world gaps?
Y2: does hub-aware, sortition-rotated outreach raise reporting propensity
    in the worst-affected communities specifically, the way it did for
    Extensions T and W -- and does the pattern of success or failure look
    the same as those two, or different?
"""
import numpy as np
import networkx as nx
from networkx.algorithms.community import greedy_modularity_communities
import time

LOW_TRUST_REPORTING_RATE = 0.25
HIGH_TRUST_REPORTING_RATE = 0.85


def build_network(n, seed, m=4):
    return nx.barabasi_albert_graph(n, m, seed=seed)


def run_reporting_propensity(g_adj, degree, n, seed, rounds=30, diffusion_rate=0.12,
                             outreach_mode="none", outreach_size=100, outreach_strength=0.5,
                             rotation_every=None, hub_pool_frac=0.05,
                             comm_members=None, low_trust_communities=None):
    rng = np.random.default_rng(seed)
    base_propensity = np.clip(rng.beta(9, 2, n), 0, 1)
    if low_trust_communities and comm_members:
        for c in low_trust_communities:
            members = comm_members[c]
            base_propensity[members] = np.clip(rng.beta(2, 5, len(members)), 0, 1)
    propensity = base_propensity.copy()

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

        neighbour_mean = g_adj.dot(propensity) / degree
        diffusion_term = diffusion_rate * (neighbour_mean - propensity)

        if len(outreach_cohort) > 0:
            boost_source = np.zeros(n)
            boost_source[outreach_cohort] = outreach_strength
            boost = g_adj.dot(boost_source) / degree
            diffusion_term = diffusion_term + boost * (1 - propensity)

        propensity = np.clip(propensity + diffusion_term, 0, 1)

    return propensity


if __name__ == "__main__":
    print("="*94)
    print("SETUP")
    print("="*94)
    n = 6000
    g = build_network(n, seed=41)
    g_adj = nx.to_scipy_sparse_array(g, format="csr", dtype=np.float32)
    degree = np.asarray(g_adj.sum(axis=1)).flatten()
    degree[degree == 0] = 1
    t0 = time.time()
    communities = list(greedy_modularity_communities(g))
    comm_members = {idx: list(comm) for idx, comm in enumerate(communities)}
    print(f"  {len(communities)} communities detected ({time.time()-t0:.1f}s)")
    low_comms = [c for c in comm_members if len(comm_members[c]) >= 20][:2]
    print(f"  seeding communities {low_comms} with genuinely lower baseline reporting trust")

    print("\n"+"="*94)
    print("Y1 — DOES REPORTING PROPENSITY CLUSTER, THE WAY VACCINE HESITANCY DID?")
    print("="*94)
    prop = run_reporting_propensity(g_adj, degree, n, seed=1, outreach_mode="none",
                                    comm_members=comm_members, low_trust_communities=low_comms)
    national_avg = prop.mean()
    comm_avgs = {idx: prop[members].mean() for idx, members in comm_members.items() if len(members) >= 20}
    worst_comm = min(comm_avgs.values())
    best_comm = max(comm_avgs.values())
    print(f"  national average reporting propensity: {national_avg:.3f}")
    print(f"  worst community: {worst_comm:.3f}  |  best community: {best_comm:.3f}")
    print(f"  (real-world anchor range: roughly {LOW_TRUST_REPORTING_RATE}-{HIGH_TRUST_REPORTING_RATE} "
          f"across low- vs high-trust communities)")
    print("""
  Reading: if the national average looks reasonable while specific
  communities sit far below it, that is the same clustering pattern
  Extension W found for vaccine hesitancy -- a national or architecture
  -wide reporting rate can look adequate while specific communities remain
  functionally unreached.""")

    print("\n"+"="*94)
    print("Y2 — DOES HUB-AWARE, ROTATED OUTREACH RAISE THE WORST COMMUNITIES SPECIFICALLY?")
    print("="*94)
    print(f"\n  {'condition':<44}{'national avg':>14}{'worst community':>18}")

    def summarise(prop, label):
        nat = prop.mean()
        comm_avgs_ = {idx: prop[members].mean() for idx, members in comm_members.items() if len(members) >= 20}
        worst = min(comm_avgs_.values())
        print(f"  {label:<44}{nat:>14.3f}{worst:>18.3f}")

    summarise(prop, "no outreach (baseline)")

    prop_rand = run_reporting_propensity(g_adj, degree, n, seed=1, outreach_mode="random",
                                         outreach_size=100, outreach_strength=0.5, rotation_every=5,
                                         comm_members=comm_members, low_trust_communities=low_comms)
    summarise(prop_rand, "random-population outreach, rotated")

    prop_hub = run_reporting_propensity(g_adj, degree, n, seed=1, outreach_mode="hub_pool",
                                        outreach_size=100, outreach_strength=0.5, rotation_every=5,
                                        hub_pool_frac=0.05, comm_members=comm_members,
                                        low_trust_communities=low_comms)
    summarise(prop_hub, "hub-pool outreach, rotated (Ext. T/W mechanism)")

    prop_hub_strong = run_reporting_propensity(g_adj, degree, n, seed=1, outreach_mode="hub_pool",
                                               outreach_size=200, outreach_strength=0.7, rotation_every=5,
                                               hub_pool_frac=0.05, comm_members=comm_members,
                                               low_trust_communities=low_comms)
    summarise(prop_hub_strong, "hub-pool outreach, larger + stronger")

    print("""
  Reading: this is the third test of this mechanism against a genuinely
  different problem. If hub-pool outreach again outperforms random outreach
  by a wide margin, that is evidence the mechanism generalises -- trusted
  -connector engagement beating broadcast effort wherever the underlying
  barrier is trust and awareness rather than raw information access. If it
  does NOT transfer as cleanly here, that is equally informative: it would
  mean something about wrong-reporting specifically resists the pattern
  vaccine hesitancy and radicalisation sentiment both followed, which is
  worth knowing rather than assuming away.""")
