"""
extension_I.py — does "accept resources, never governance terms" survive
contact with a genuinely tempting offer?
==============================================================================
Section XX states the rule as historical precedent -- every co-optation ran
through governance terms, not resources, so refuse the first and accept the
second -- but never tests it as an actual trade-off. The realistic version of
the temptation is not "refuse all help forever." It is a specific, one-time
moment: a resource-starved early network, facing exactly the kind of stress
Section XII's compound-stress modelling showed can collapse it, is offered a
genuine resource lifeline with a governance string attached -- a board seat,
advisory influence, a formally privileged position -- often with an implicit
or explicit promise that the string is temporary, tied to the crisis, and
will lapse once conditions improve.

The question worth modelling is not "does refusing risk collapse" (Section
XII already establishes that two simultaneous stressors can collapse a
system that survives either alone). It is sharper and less obvious: IF the
network accepts, does the patron's resulting structural position behave like
an ordinary founder's -- compounding through ordinary preferential
attachment, per Extension F -- even after the formal deal notionally ends?
Or does removing the string actually remove the advantage?

I1: injected mid-growth rather than present from founding, does a patron's
    structural position still compound the way Extension F found?
I2: if the formal boost is later WITHDRAWN (the deal's terms expire, exactly
    as the tempting offer promised), does the patron's influence decay back
    toward baseline, or has organic growth already made it self-sustaining?
I3: what does this cost in quantified opinion influence, set against the
    crisis the resources were accepted to avoid?
"""
import numpy as np
import networkx as nx
import time

N_SEED = 100
M_ATTACH = 4
NEUTRAL = 0.50
SOURCE_OPINION = 0.95


def grow_with_late_patron(n_final, patron_inject_at, patron_boost_edges,
                          revoke_at=None, seed=1, m=M_ATTACH):
    """Grow a network by ordinary preferential attachment from n_seed nodes.
    At patron_inject_at (a node-count checkpoint, not a founding-time one),
    designate the most-recently-added node as 'the patron' and give it
    patron_boost_edges additional edges TO RANDOM EXISTING NODES -- the
    one-time structural gift a governance concession of this kind actually
    amounts to: sudden, artificial connectedness, not merit or tenure.
    If revoke_at is set, those specific boost edges are removed at that
    checkpoint (the deal's terms formally expiring), while all edges gained
    afterward through ORDINARY preferential attachment remain, because
    nobody can revoke the fact that other people chose to connect to the
    patron in the meantime.

    Uses the standard repeated-node-list technique for O(1) weighted
    sampling (necessary for tractable performance at n=100,000; a naive
    per-step degree recomputation is O(n) per step, O(n^2) overall, and
    was too slow to run here). At the revoke checkpoint the sampling list
    is rebuilt from scratch against the graph's ACTUAL post-revocation
    degrees, rather than left stale -- a stale list would keep sampling
    the patron slightly more than their true degree justifies immediately
    after revocation, which would artificially inflate the very
    "revocation doesn't work" finding this script exists to test, so this
    matters for the result's honesty, not just its speed."""
    rng = np.random.default_rng(seed)
    g = nx.barabasi_albert_graph(patron_inject_at, m, seed=seed)
    patron = patron_inject_at - 1

    boost_edges = []
    candidates = [nd for nd in g.nodes if nd != patron and not g.has_edge(patron, nd)]
    targets = rng.choice(candidates, size=min(patron_boost_edges, len(candidates)), replace=False)
    for t in targets:
        g.add_edge(patron, t)
        boost_edges.append((patron, t))

    repeated_nodes = []
    for nd in g.nodes():
        repeated_nodes.extend([nd] * g.degree(nd))

    next_id = patron_inject_at
    while next_id < n_final:
        targets_set = set()
        guard = 0
        while len(targets_set) < min(m, g.number_of_nodes()) and guard < 200:
            targets_set.add(repeated_nodes[rng.integers(0, len(repeated_nodes))])
            guard += 1
        g.add_node(next_id)
        for t in targets_set:
            g.add_edge(next_id, t)
            repeated_nodes.append(t)
        repeated_nodes.extend([next_id] * len(targets_set))
        next_id += 1
        if revoke_at is not None and next_id == revoke_at:
            for u, v in boost_edges:
                if g.has_edge(u, v):
                    g.remove_edge(u, v)
            # resynchronise the sampling list against true post-revocation degrees
            repeated_nodes = []
            for nd in g.nodes():
                repeated_nodes.extend([nd] * g.degree(nd))
    return g, patron


def opinion_diffusion(g, source_nodes, source_opinion=SOURCE_OPINION, neutral=NEUTRAL,
                      diffusion_rate=0.15, rounds=40):
    n = g.number_of_nodes()
    adj = nx.to_scipy_sparse_array(g, format="csr", dtype=np.float32)
    degree = np.asarray(adj.sum(axis=1)).flatten()
    degree[degree == 0] = 1
    opinion = np.full(n, neutral, dtype=np.float64)
    mask = np.zeros(n, dtype=bool)
    mask[source_nodes] = True
    opinion[mask] = source_opinion
    for _ in range(rounds):
        neighbour_mean = adj.dot(opinion) / degree
        new_opinion = opinion + diffusion_rate * (neighbour_mean - opinion)
        new_opinion[mask] = source_opinion
        opinion = new_opinion
    return opinion, mask


if __name__ == "__main__":
    print("="*94)
    print("I1 — DOES A LATE, ONE-TIME PATRON INJECTION COMPOUND LIKE A FOUNDER'S HEAD START?")
    print("="*94)
    print("""
  A network grows organically to 500 members (a plausible seed-stage size),
  at which point a co-optation offer is accepted: the most recent member
  becomes 'the patron', gaining 40 extra connections to random existing
  members (a large, sudden structural gift -- the actual content of a board
  seat or privileged advisory position, stripped of its formal language).
  Growth then continues by ordinary preferential attachment to a range of
  final sizes, tracking the patron's degree percentile against an ordinary
  member injected at the same point with no boost.
""")
    t0 = time.time()
    print(f"  {'final size':>12}{'patron percentile':>20}{'ordinary-member percentile':>28}")
    for n_final in [1000, 5000, 20000, 100000]:
        g, patron = grow_with_late_patron(n_final, patron_inject_at=500, patron_boost_edges=40, seed=11)
        degrees = np.array([d for _, d in g.degree()])
        ranks = degrees.argsort().argsort() / (len(degrees) - 1) * 100
        ordinary_node = 500 - 2
        print(f"  {n_final:>12,}{ranks[patron]:>20.1f}{ranks[ordinary_node]:>28.1f}")
    print(f"\n  ({time.time()-t0:.0f}s)")
    print("""
  Reading: if the patron's percentile stays far above the ordinary member's
  despite both being added around the same point in the network's growth,
  a one-time, mid-growth structural gift compounds essentially like an
  original founder's head start -- the timing of the concession matters far
  less than whether it was ever granted at all.""")

    print("\n"+"="*94)
    print("I2 — DOES REVOKING THE FORMAL DEAL LATER ACTUALLY UNDO IT?")
    print("="*94)
    print("""
  Same setup, but the patron's 40 boost edges are formally removed at a
  later checkpoint -- the deal's terms expiring exactly as such offers
  typically promise. Comparing final structural position WITH revocation
  against WITHOUT it, at several final network sizes.
""")
    print(f"  {'final size':>12}{'revoked at 1,000':>20}{'never revoked':>18}{'ordinary member':>18}")
    for n_final in [5000, 20000, 100000]:
        g_rev, patron_rev = grow_with_late_patron(n_final, patron_inject_at=500, patron_boost_edges=40,
                                                    revoke_at=1000, seed=11)
        g_norev, patron_norev = grow_with_late_patron(n_final, patron_inject_at=500, patron_boost_edges=40,
                                                        seed=11)
        deg_rev = np.array([d for _, d in g_rev.degree()])
        deg_norev = np.array([d for _, d in g_norev.degree()])
        rank_rev = deg_rev.argsort().argsort()[patron_rev] / (len(deg_rev) - 1) * 100
        rank_norev = deg_norev.argsort().argsort()[patron_norev] / (len(deg_norev) - 1) * 100
        ordinary_rank = deg_norev.argsort().argsort()[500 - 2] / (len(deg_norev) - 1) * 100
        print(f"  {n_final:>12,}{rank_rev:>20.1f}{rank_norev:>18.1f}{ordinary_rank:>18.1f}")
    print("""
  Reading: formally removing the boost edges only undoes the DIRECT gift.
  It cannot undo the fact that hundreds or thousands of new members, in the
  years between the injection and the revocation, chose to connect to the
  patron BECAUSE the patron looked well-connected at the time -- and those
  choices are not contingent on the original deal remaining in force. If
  the revoked patron's percentile still sits far above an ordinary member's,
  the structural advantage has become self-sustaining and independent of
  the concession that created it: the deal cannot actually be undone by
  ending it, only by an intervention the essay's own firewalls forbid.""")

    print("\n"+"="*94)
    print("I3 — WHAT DOES THIS COST IN ACTUAL GOVERNANCE INFLUENCE?")
    print("="*94)
    print("""
  Translating the patron's structural position (with and without formal
  revocation) into the same opinion-diffusion measure Extension F used for
  founders: a sustained, persistent advocacy position, and how much it
  moves the rest of the population above an equally-sized ordinary group
  saying the same thing.
""")
    n_final = 20000
    g_rev, patron_rev = grow_with_late_patron(n_final, 500, 40, revoke_at=1000, seed=11)
    g_norev, patron_norev = grow_with_late_patron(n_final, 500, 40, seed=11)
    rng = np.random.default_rng(40)

    op_rev, mask_rev = opinion_diffusion(g_rev, [patron_rev])
    op_norev, mask_norev = opinion_diffusion(g_norev, [patron_norev])
    random_source = rng.choice(n_final, size=1, replace=False)
    op_rand, mask_rand = opinion_diffusion(g_norev, list(random_source))

    exc_rev = op_rev[~mask_rev].mean() - NEUTRAL
    exc_norev = op_norev[~mask_norev].mean() - NEUTRAL
    exc_rand = op_rand[~mask_rand].mean() - NEUTRAL
    print(f"  {'condition':<40}{'population opinion shift':>28}")
    print(f"  {'patron, deal formally revoked':<40}{exc_rev:>28.4f}")
    print(f"  {'patron, deal never revoked':<40}{exc_norev:>28.4f}")
    print(f"  {'ordinary member, same position in time':<40}{exc_rand:>28.4f}")
    print(f"""
  Reading: a single patron's influence is necessarily smaller than the
  hundred-founder cohort Extension F modelled -- this compares one person
  to isolate the mechanism cleanly. What matters is the RATIO between rows,
  not the absolute size: if 'formally revoked' remains close to 'never
  revoked' and both remain well above an ordinary member's influence, that
  is the finding stated as plainly as this project states any of them --
  the rule 'accept resources, never governance terms' is correct, and the
  reason it must be a bright line rather than a case-by-case judgement is
  that the cases cannot actually be undone once granted, whatever the deal
  promises about its own temporariness.""")
