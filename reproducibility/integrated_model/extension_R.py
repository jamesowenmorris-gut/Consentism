"""
extension_R.py -- do the essay's own named candidate fixes for structural
-position capture actually work, tested rather than merely proposed?
==============================================================================
Section XX names three directions after finding founder capture unsolved:
"active rotation of who is treated as a trusted early voice, deliberate
cultivation of competing hubs from the outset, and researched extensions to
the disagreement obligation aimed specifically at structural position" --
and states plainly that none had been tested as more than a direction. This
tests the first and most implementable: not rewiring who is friends with
whom, which no institution can force, but periodically and forcibly
rotating who holds INSTITUTIONAL amplification -- a spokesperson role, an
assembly-convenor position, a "featured voice" -- separately from raw
network degree. This is the same rotation principle the essay already
applies to restraint (Section VII) and volunteer defence (Section XVIII),
now tested against the compound vulnerability Extension Q found.

R1: does periodic forced rotation of delegated voting weight reduce
    long-run concentration, where simple caps (Extension P) did not?
R2: does periodic forced rotation of institutional opinion-amplification
    (separate from underlying network degree) reduce founder opinion
    capture, where the disagreement obligation alone (Extension F) only
    achieved a partial reduction?
"""
import numpy as np
import networkx as nx
import time

N_SEED = 100
M_ATTACH = 4
NEUTRAL = 0.50
SOURCE_OPINION = 0.95
ACTION_THRESHOLD = 0.70


def build_founder_network(n_final, seed=1, m=M_ATTACH):
    return nx.barabasi_albert_graph(n_final, m, seed=seed)


def run_delegation_with_rotation(g_adj, n, rounds, seed, cap=None, rotation_every=0,
                                 rotation_fraction=0.0, direct_engagement=0.33,
                                 preferential_strength=2.0):
    rng = np.random.default_rng(seed)
    g_csr = g_adj.tocsr()
    neighbours = [g_csr.indices[g_csr.indptr[i]:g_csr.indptr[i+1]] for i in range(n)]
    engagement = rng.beta(2, 4, n)
    delegate_to = np.full(n, -1, dtype=int)
    received = np.zeros(n)

    for r in range(rounds):
        if rotation_every > 0 and r > 0 and r % rotation_every == 0:
            holders = np.where(received > 0)[0]
            if len(holders) > 0:
                threshold = np.median(received[holders])
                over = holders[received[holders] > threshold]
                for h in over:
                    delegators_to_h = np.where(delegate_to == h)[0]
                    n_reset = int(len(delegators_to_h) * rotation_fraction)
                    if n_reset > 0:
                        reset_ids = rng.choice(delegators_to_h, size=n_reset, replace=False)
                        delegate_to[reset_ids] = -1
                        received[h] -= n_reset

        order = rng.permutation(n)
        for i in order:
            if engagement[i] > direct_engagement or len(neighbours[i]) == 0:
                delegate_to[i] = -1
                continue
            nbrs = neighbours[i]
            if cap is not None:
                nbrs = np.array([j for j in nbrs if received[j] < cap])
                if len(nbrs) == 0:
                    delegate_to[i] = -1
                    continue
            weights = (received[nbrs] + 1.0) ** preferential_strength
            weights = weights / weights.sum()
            choice = rng.choice(nbrs, p=weights)
            if delegate_to[i] != -1:
                received[delegate_to[i]] = max(0, received[delegate_to[i]] - 1)
            delegate_to[i] = choice
            received[choice] += 1

    effective = np.zeros(n)
    for i in range(n):
        target = i
        seen = set()
        while delegate_to[target] != -1 and target not in seen:
            seen.add(target)
            target = delegate_to[target]
        effective[target] += 1
    return effective


def opinion_diffusion_with_office_rotation(g_adj, degree, n, founder_nodes, seed,
                                           office_size=100, office_amplification=3.0,
                                           rotation_rounds=None, diffusion_rate=0.15,
                                           total_rounds=40, source_opinion=SOURCE_OPINION):
    rng = np.random.default_rng(seed)
    opinion = np.full(n, NEUTRAL, dtype=np.float64)
    office = np.array(founder_nodes[:office_size])
    amp = np.ones(n)
    amp[office] = office_amplification
    opinion[founder_nodes] = source_opinion

    for r in range(total_rounds):
        if rotation_rounds and r > 0 and r % rotation_rounds == 0:
            amp[:] = 1.0
            office = rng.choice(n, size=office_size, replace=False)
            amp[office] = office_amplification
        weighted_adj = g_adj.multiply(amp[np.newaxis, :])
        neighbour_sum = weighted_adj.dot(opinion)
        weight_sum = weighted_adj.dot(np.ones(n))
        weight_sum[weight_sum == 0] = 1
        neighbour_mean = neighbour_sum / weight_sum
        new_opinion = opinion + diffusion_rate * (neighbour_mean - opinion)
        new_opinion[founder_nodes] = source_opinion
        opinion = new_opinion
    return opinion


if __name__ == "__main__":
    print("="*94)
    print("R1 -- DOES FORCED ROTATION REDUCE DELEGATION CONCENTRATION, WHERE CAPS DID NOT?")
    print("="*94)
    t0 = time.time()
    n_final = 3000
    g = build_founder_network(n_final, seed=21)
    g_adj = nx.to_scipy_sparse_array(g, format="csr", dtype=np.float32)

    print(f"\n  {'condition':<48}{'top-1':>10}{'top-decile':>13}")
    configs = [
        ("no cap, no rotation (baseline)", dict(cap=None, rotation_every=0)),
        ("cap=100, no rotation (Ext. P: didn't work)", dict(cap=100, rotation_every=0)),
        ("no cap, rotation every 20 rounds, 30% reset", dict(cap=None, rotation_every=20, rotation_fraction=0.3)),
        ("no cap, rotation every 10 rounds, 50% reset", dict(cap=None, rotation_every=10, rotation_fraction=0.5)),
        ("cap=100 + rotation every 10, 50% reset", dict(cap=100, rotation_every=10, rotation_fraction=0.5)),
    ]
    for lab, kw in configs:
        rs = [run_delegation_with_rotation(g_adj, n_final, rounds=150, seed=5000+s,
                                           direct_engagement=0.33, **kw) for s in range(4)]
        top1 = np.mean([r.max() / n_final for r in rs])
        topd = np.mean([np.sort(r)[::-1][:n_final//10].sum() / n_final for r in rs])
        print(f"  {lab:<48}{top1:>10.1%}{topd:>13.1%}")
    print(f"\n  ({time.time()-t0:.0f}s)")
    print("""
  Reading: Extension P found caps alone left top-decile concentration
  unchanged at ~62% down to very tight caps. If forced rotation -- resetting
  a fraction of accumulated delegation periodically, rather than capping new
  accumulation -- reduces top-decile share substantially, that is a genuine
  fix the essay can adopt, and one already consistent with its stated
  "no professional caste, volunteers rotate" principle applied elsewhere.""")

    print("\n"+"="*94)
    print("R2 -- DOES ROTATING INSTITUTIONAL OFFICE REDUCE FOUNDER OPINION CAPTURE?")
    print("="*94)
    print("""
  Testing whether periodically re-drawing WHO holds an amplified
  institutional voice (separate from underlying network degree, which
  cannot be forcibly rewired) reduces founder opinion capture, compared to
  letting founders hold that amplification indefinitely by informal default.
""")
    founders = list(range(N_SEED))
    degree = np.asarray(g_adj.sum(axis=1)).flatten()
    degree[degree == 0] = 1

    print(f"  {'condition':<44}{'population opinion (excl. founders)':>38}")
    op_none = opinion_diffusion_with_office_rotation(g_adj, degree, n_final, founders, seed=6,
                                                      office_amplification=1.0, rotation_rounds=None)
    op_never = opinion_diffusion_with_office_rotation(g_adj, degree, n_final, founders, seed=6,
                                                       rotation_rounds=None)
    op_rot10 = opinion_diffusion_with_office_rotation(g_adj, degree, n_final, founders, seed=6,
                                                       rotation_rounds=10)
    op_rot5 = opinion_diffusion_with_office_rotation(g_adj, degree, n_final, founders, seed=6,
                                                      rotation_rounds=5)
    excl = np.array([i for i in range(n_final) if i not in founders])
    for lab, op in [("no office amplification at all", op_none),
                    ("office held by founders, never rotates", op_never),
                    ("office rotates every 10 rounds", op_rot10),
                    ("office rotates every 5 rounds", op_rot5)]:
        print(f"  {lab:<44}{op[excl].mean():>38.4f}")
    print("""
  Reading: "no amplification at all" is the floor -- what founders achieve
  through raw network degree alone with no institutional role on top
  (matching Extension F/Q's baseline). If rotating the office reduces the
  result toward that floor, institutional term limits work even though the
  underlying friendship network cannot be touched. If it stays close to the
  never-rotated result, the office itself is not what is doing the work,
  and rotating it will not help as much as the essay's proposed direction
  implies.""")
