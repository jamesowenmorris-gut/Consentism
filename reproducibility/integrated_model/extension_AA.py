"""
extension_AA.py -- does combining cooldown rotation with a community
diversity cap beat either delegation fix alone?
==============================================================================
Extension R found cooldown rotation (barring current top-holders from
receiving NEW delegations for a period) cuts the single largest holder's
share four-to-fivefold at essentially no cost to delegation's usability --
excluded citizens simply choose a different neighbour, they are not forced
back to direct voting. Extension U found a community-level diversity cap
(capping total delegated weight per network-detected cluster) reaches the
aggregate concentration problem cooldown alone could not, but at a steep
cost: a third to three-quarters of delegation attempts fail and default to
direct voting, depending on how tight the cap is set. The two mechanisms
were tested separately and attack different parts of the same problem --
cooldown fixes WHO holds the top spot, the diversity cap fixes WHERE
support is allowed to accumulate. Never tested together.

The natural hypothesis: since cooldown's cost is close to zero (it changes
who a person delegates to, not whether they can delegate at all) while the
diversity cap's cost scales steeply with how tight it is set, combining
cooldown with a LOOSE diversity cap might reach comparable aggregate
concentration to a TIGHT diversity cap alone, at a fraction of the tight
cap's forced-direct-voting cost.

AA1: does the combination reduce top-decile concentration further than
     either mechanism achieves alone at comparable settings?
AA2: does a loose cap + cooldown reach a tight cap's concentration
     reduction, at meaningfully less cost to delegation's usability?
"""
import numpy as np
import networkx as nx
from networkx.algorithms.community import greedy_modularity_communities
import time


def build_network(n, seed, m=4):
    return nx.barabasi_albert_graph(n, m, seed=seed)


def detect_communities(g):
    communities = list(greedy_modularity_communities(g))
    node_to_comm = {}
    comm_size = {}
    for idx, comm in enumerate(communities):
        comm_size[idx] = len(comm)
        for node in comm:
            node_to_comm[node] = idx
    return node_to_comm, comm_size


def run_delegation(g_adj, n, rounds, seed, use_cooldown=False, use_diversity=False,
                   cooldown_every=20, cooldown_length=10, cooldown_top_frac=0.05,
                   community_cap_frac=None, direct_engagement=0.33,
                   preferential_strength=2.0, node_to_comm=None, comm_size=None):
    rng = np.random.default_rng(seed)
    g_csr = g_adj.tocsr()
    neighbours = [g_csr.indices[g_csr.indptr[i]:g_csr.indptr[i+1]] for i in range(n)]
    engagement = rng.beta(2, 4, n)
    delegate_to = np.full(n, -1, dtype=int)
    received = np.zeros(n)
    excluded_until = np.zeros(n, dtype=int)
    forced_direct = 0

    comm_received = None
    if use_diversity and community_cap_frac is not None:
        comm_received = {c: 0.0 for c in set(node_to_comm.values())}

    for r in range(rounds):
        if use_cooldown and cooldown_every and r > 0 and r % cooldown_every == 0:
            n_top = max(1, int(n * cooldown_top_frac))
            top_holders = np.argsort(-received)[:n_top]
            for h in top_holders:
                delegators_to_h = np.where(delegate_to == h)[0]
                delegate_to[delegators_to_h] = -1
                if use_diversity:
                    comm_received[node_to_comm[h]] -= received[h]
                received[h] = 0
            excluded_until[top_holders] = r + cooldown_length

        order = rng.permutation(n)
        for i in order:
            if engagement[i] > direct_engagement or len(neighbours[i]) == 0:
                if delegate_to[i] != -1 and use_diversity:
                    comm_received[node_to_comm[delegate_to[i]]] -= 1
                delegate_to[i] = -1
                continue

            nbrs = neighbours[i]
            if use_cooldown:
                nbrs = np.array([j for j in nbrs if excluded_until[j] <= r])
                if len(nbrs) == 0:
                    if delegate_to[i] != -1:
                        if use_diversity:
                            comm_received[node_to_comm[delegate_to[i]]] -= 1
                        received[delegate_to[i]] = max(0, received[delegate_to[i]] - 1)
                    delegate_to[i] = -1
                    continue
            if use_diversity:
                cap_for = lambda j: community_cap_frac * comm_size[node_to_comm[j]]
                nbrs = np.array([j for j in nbrs if comm_received[node_to_comm[j]] < cap_for(j)])
                if len(nbrs) == 0:
                    if delegate_to[i] != -1:
                        comm_received[node_to_comm[delegate_to[i]]] -= 1
                        received[delegate_to[i]] = max(0, received[delegate_to[i]] - 1)
                    delegate_to[i] = -1
                    forced_direct += 1
                    continue
            if len(nbrs) == 0:
                delegate_to[i] = -1
                continue

            weights = (received[nbrs] + 1.0) ** preferential_strength
            weights = weights / weights.sum()
            choice = rng.choice(nbrs, p=weights)
            if delegate_to[i] != -1:
                received[delegate_to[i]] = max(0, received[delegate_to[i]] - 1)
                if use_diversity:
                    comm_received[node_to_comm[delegate_to[i]]] -= 1
            delegate_to[i] = choice
            received[choice] += 1
            if use_diversity:
                comm_received[node_to_comm[choice]] += 1

    effective = np.zeros(n)
    for i in range(n):
        target = i; seen = set()
        while delegate_to[target] != -1 and target not in seen:
            seen.add(target); target = delegate_to[target]
        effective[target] += 1
    return effective, forced_direct


if __name__ == "__main__":
    print("="*94)
    print("SETUP")
    print("="*94)
    n = 3000
    g = build_network(n, seed=21)
    g_adj = nx.to_scipy_sparse_array(g, format="csr", dtype=np.float32)
    t0 = time.time()
    node_to_comm, comm_size = detect_communities(g)
    print(f"  {len(set(node_to_comm.values()))} communities detected ({time.time()-t0:.1f}s)")

    def batch(n_seeds=4, **kw):
        results = [run_delegation(g_adj, n, 150, seed=8000+s, direct_engagement=0.33,
                                  node_to_comm=node_to_comm, comm_size=comm_size, **kw)
                  for s in range(n_seeds)]
        top1 = np.mean([r[0].max()/n for r in results])
        topd = np.mean([np.sort(r[0])[::-1][:n//10].sum()/n for r in results])
        forced = np.mean([r[1] for r in results])
        return top1, topd, forced

    print("\n"+"="*94)
    print("AA1 — DOES THE COMBINATION BEAT EITHER MECHANISM ALONE?")
    print("="*94)
    t0 = time.time()
    print(f"\n  {'condition':<52}{'top-1':>10}{'top-decile':>13}{'forced-direct rate':>20}")

    top1, topd, forced = batch()
    print(f"  {'baseline, no fix':<52}{top1:>10.1%}{topd:>13.1%}{'--':>20}")

    top1, topd, forced = batch(use_cooldown=True, cooldown_every=20, cooldown_length=10, cooldown_top_frac=0.05)
    print(f"  {'cooldown only (Ext. R)':<52}{top1:>10.1%}{topd:>13.1%}{'~0%':>20}")

    top1, topd, forced = batch(use_diversity=True, community_cap_frac=0.30)
    rate = forced / (n * 150 * (1 - 0.33))
    print(f"  {'diversity cap only, loose (0.30) (Ext. U)':<52}{top1:>10.1%}{topd:>13.1%}{rate:>19.1%}")

    top1, topd, forced = batch(use_diversity=True, community_cap_frac=0.08)
    rate = forced / (n * 150 * (1 - 0.33))
    print(f"  {'diversity cap only, tight (0.08) (Ext. U)':<52}{top1:>10.1%}{topd:>13.1%}{rate:>19.1%}")

    top1, topd, forced = batch(use_cooldown=True, use_diversity=True, community_cap_frac=0.30,
                               cooldown_every=20, cooldown_length=10, cooldown_top_frac=0.05)
    rate = forced / (n * 150 * (1 - 0.33))
    print(f"  {'COMBINED: cooldown + loose diversity cap (0.30)':<52}{top1:>10.1%}{topd:>13.1%}{rate:>19.1%}")
    print(f"\n  ({time.time()-t0:.0f}s)")
    print("""
  Reading: the key comparison is the combined row against the tight-cap
  -alone row. If the combination reaches similar or better top-decile
  reduction than the tight cap alone, at a forced-direct rate closer to
  the loose cap's, that confirms the hypothesis -- cooldown and the
  diversity cap are genuinely complementary, attacking different parts of
  the same problem, and combining them buys the tight cap's protection at
  close to the loose cap's cost.""")

    print("\n"+"="*94)
    print("AA2 — FINDING THE ACTUAL FRONTIER: WHAT COMBINATION MINIMISES COST FOR A GIVEN PROTECTION LEVEL?")
    print("="*94)
    print(f"\n  {'cap':>8}{'cooldown?':>12}{'top-decile':>13}{'forced-direct rate':>20}")
    for cap in [0.40, 0.30, 0.20, 0.15]:
        for cd in [False, True]:
            kw = dict(use_diversity=True, community_cap_frac=cap)
            if cd:
                kw.update(use_cooldown=True, cooldown_every=20, cooldown_length=10, cooldown_top_frac=0.05)
            top1, topd, forced = batch(**kw)
            rate = forced / (n * 150 * (1 - 0.33))
            print(f"  {cap:>8.2f}{'yes' if cd else 'no':>12}{topd:>13.1%}{rate:>20.1%}")
    print("""
  Reading: this maps the actual trade-off frontier. For each cap level,
  does adding cooldown improve top-decile protection at NO additional
  forced-direct cost (since cooldown's cost is structurally different from
  the diversity cap's), effectively shifting the whole frontier rather
  than just adding another point on the existing one?""")
