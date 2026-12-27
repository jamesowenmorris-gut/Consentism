"""
extension_U.py -- does a community-level diversity requirement close the
last open channel of the founder's-shadow compound vulnerability?
==============================================================================
Extension P found delegation concentrating to ~63% top-decile share through
real network structure. Extension R tested two fixes: individual caps
(Extension P had already shown these fail outright) and cooldown-based
rotation, which cut the single largest holder's share four-to-fivefold but
left aggregate top-decile concentration almost untouched -- because the
overflow from an excluded top-holder simply moves to the next well
-connected person in the SAME advantaged neighbourhood, not to ordinary
citizens. Both prior fixes constrained WHO or WHEN. Neither constrained
WHERE support could structurally accumulate.

This tests a different mechanism entirely: capping total delegated weight
per LOCAL COMMUNITY (detected by network clustering, not by administrative
boundary), rather than per individual. If a community's aggregate delegated
weight hits its cap, further delegation from within that community must
flow OUTSIDE it -- targeting the actual mechanism Extension R's cooldown
fix could not reach, since restricting one person within a cluster does
nothing to stop the cluster itself from absorbing the overflow internally.

U1: does a community-level cap reduce aggregate top-decile concentration,
    where individual caps and cooldown rotation did not?
U2: what does forcing genuine cross-community delegation cost in practice
    -- how often are citizens pushed back to direct voting because no
    diversity-respecting delegate is available among their neighbours?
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
    return node_to_comm, comm_size, len(communities)


def run_delegation(g_adj, n, rounds, seed, mode="baseline", community_cap_frac=None,
                   cooldown_every=None, cooldown_length=None, cooldown_top_frac=0.05,
                   direct_engagement=0.33, preferential_strength=2.0,
                   node_to_comm=None, comm_size=None):
    rng = np.random.default_rng(seed)
    g_csr = g_adj.tocsr()
    neighbours = [g_csr.indices[g_csr.indptr[i]:g_csr.indptr[i+1]] for i in range(n)]
    engagement = rng.beta(2, 4, n)
    delegate_to = np.full(n, -1, dtype=int)
    received = np.zeros(n)
    excluded_until = np.zeros(n, dtype=int)
    forced_direct_by_diversity = 0

    comm_received = None
    if mode == "diversity" and community_cap_frac is not None:
        comm_received = {c: 0.0 for c in set(node_to_comm.values())}

    for r in range(rounds):
        if mode == "cooldown" and cooldown_every and r > 0 and r % cooldown_every == 0:
            n_top = max(1, int(n * cooldown_top_frac))
            top_holders = np.argsort(-received)[:n_top]
            for h in top_holders:
                delegators_to_h = np.where(delegate_to == h)[0]
                delegate_to[delegators_to_h] = -1
                received[h] = 0
            excluded_until[top_holders] = r + cooldown_length

        order = rng.permutation(n)
        for i in order:
            if engagement[i] > direct_engagement or len(neighbours[i]) == 0:
                if delegate_to[i] != -1 and mode == "diversity":
                    comm_received[node_to_comm[delegate_to[i]]] -= 1
                delegate_to[i] = -1
                continue
            nbrs = neighbours[i]
            if mode == "cooldown":
                nbrs = np.array([j for j in nbrs if excluded_until[j] <= r])
            elif mode == "diversity":
                cap_for = lambda j: community_cap_frac * comm_size[node_to_comm[j]]
                nbrs = np.array([j for j in nbrs if comm_received[node_to_comm[j]] < cap_for(j)])
                if len(nbrs) == 0:
                    if delegate_to[i] != -1:
                        comm_received[node_to_comm[delegate_to[i]]] -= 1
                        received[delegate_to[i]] = max(0, received[delegate_to[i]] - 1)
                    delegate_to[i] = -1
                    forced_direct_by_diversity += 1
                    continue
            if len(nbrs) == 0:
                delegate_to[i] = -1
                continue

            weights = (received[nbrs] + 1.0) ** preferential_strength
            weights = weights / weights.sum()
            choice = rng.choice(nbrs, p=weights)
            if delegate_to[i] != -1:
                received[delegate_to[i]] = max(0, received[delegate_to[i]] - 1)
                if mode == "diversity":
                    comm_received[node_to_comm[delegate_to[i]]] -= 1
            delegate_to[i] = choice
            received[choice] += 1
            if mode == "diversity":
                comm_received[node_to_comm[choice]] += 1

    effective = np.zeros(n)
    for i in range(n):
        target = i; seen = set()
        while delegate_to[target] != -1 and target not in seen:
            seen.add(target); target = delegate_to[target]
        effective[target] += 1
    return effective, forced_direct_by_diversity


if __name__ == "__main__":
    print("="*94)
    print("SETUP — detecting communities on the founder-advantaged network")
    print("="*94)
    n = 3000
    g = build_network(n, seed=21)
    g_adj = nx.to_scipy_sparse_array(g, format="csr", dtype=np.float32)
    t0 = time.time()
    node_to_comm, comm_size, n_comms = detect_communities(g)
    print(f"  {n_comms} communities detected, sizes ranging {min(comm_size.values())}"
          f"-{max(comm_size.values())} ({time.time()-t0:.1f}s)")

    print("\n"+"="*94)
    print("U1 — DOES A COMMUNITY-LEVEL DIVERSITY CAP REDUCE AGGREGATE CONCENTRATION?")
    print("="*94)
    print(f"\n  {'condition':<48}{'top-1':>10}{'top-decile':>13}")
    t0 = time.time()

    rs = [run_delegation(g_adj, n, 150, seed=8000+s, mode="baseline", direct_engagement=0.33)[0]
          for s in range(4)]
    top1 = np.mean([r.max()/n for r in rs]); topd = np.mean([np.sort(r)[::-1][:n//10].sum()/n for r in rs])
    print(f"  {'baseline, no fix':<48}{top1:>10.1%}{topd:>13.1%}")

    rs = [run_delegation(g_adj, n, 150, seed=8000+s, mode="cooldown", direct_engagement=0.33,
                         cooldown_every=20, cooldown_length=10, cooldown_top_frac=0.05)[0]
          for s in range(4)]
    top1 = np.mean([r.max()/n for r in rs]); topd = np.mean([np.sort(r)[::-1][:n//10].sum()/n for r in rs])
    print(f"  {'cooldown rotation (Ext. R): fixed top-1 only':<48}{top1:>10.1%}{topd:>13.1%}")

    for cap_frac in [0.30, 0.15, 0.08, 0.04]:
        results = [run_delegation(g_adj, n, 150, seed=8000+s, mode="diversity", direct_engagement=0.33,
                                  community_cap_frac=cap_frac, node_to_comm=node_to_comm, comm_size=comm_size)
                  for s in range(4)]
        rs = [r[0] for r in results]; forced = [r[1] for r in results]
        top1 = np.mean([r.max()/n for r in rs]); topd = np.mean([np.sort(r)[::-1][:n//10].sum()/n for r in rs])
        print(f"  {'diversity cap, community frac='+f'{cap_frac:.2f}':<48}{top1:>10.1%}{topd:>13.1%}")
    print(f"\n  ({time.time()-t0:.0f}s)")
    print("""
  Reading: if the diversity cap reduces top-decile share substantially
  below both the baseline AND the cooldown-only result, that is a genuine
  fix for the aggregate-neighbourhood problem cooldown rotation could not
  touch -- restricting WHERE support accumulates rather than WHO holds it
  or WHEN they can hold it.""")

    print("\n"+"="*94)
    print("U2 — WHAT DOES THE DIVERSITY REQUIREMENT COST IN PRACTICE?")
    print("="*94)
    print(f"\n  {'community cap fraction':>24}{'forced-direct events':>22}{'as % of delegation attempts':>30}")
    for cap_frac in [0.30, 0.15, 0.08, 0.04]:
        results = [run_delegation(g_adj, n, 150, seed=9000+s, mode="diversity", direct_engagement=0.33,
                                  community_cap_frac=cap_frac, node_to_comm=node_to_comm, comm_size=comm_size)
                  for s in range(4)]
        forced = np.mean([r[1] for r in results])
        total_attempts = n * 150 * (1 - 0.33)
        print(f"  {cap_frac:>24.2f}{forced:>22.0f}{forced/total_attempts:>29.1%}")
    print("""
  Reading: this is the practical cost of the fix -- how often does someone
  who wanted to delegate get pushed back to voting directly because every
  neighbour's community has already hit its cap? A fix that works but
  forces most delegation attempts back to direct voting is not really
  preserving delegation as a meaningful fallback; a fix that works with a
  modest forced-direct rate is a genuine, usable design.""")
