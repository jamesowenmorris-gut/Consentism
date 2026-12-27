"""
extension_O.py -- does decentralised pattern authorship converge on
compatible shared infrastructure, or fragment?
==============================================================================
Section XIV specifies a pattern language rather than a master plan: "regional
assemblies author the patterns that govern shared systems -- watersheds,
energy, transit spines, corridors -- while each community authors its own."
This has never been tested as a coordination problem, and it is one:
decentralised, locally-authored standards for systems that must physically
interconnect (voltage and frequency conventions, transit gauge, water
interface specifications, data protocols between regional provisioning
nodes) either converge into compatible zones or they don't, and nothing in
the essay establishes which.

The right model for this is Axelrod's cultural dissemination framework:
neighbouring parties adopt each other's traits with probability proportional
to existing similarity. Axelrod's well-known finding is that even strong
local convergence pressure can leave a system permanently fragmented into
several incompatible zones rather than unifying into one -- exactly the
risk for infrastructure that must interconnect.

P1: does pure local convergence (communities drift toward whatever their
    actual neighbours do, with no distinction between shared-system
    dimensions and purely local ones) produce region-wide compatibility, or
    does it fragment into incompatible pockets the way Axelrod's original
    model often does?
P2: does the essay's own distinction -- regional-assembly authorship
    (stronger convergence pull) for shared systems, community authorship
    (weaker pull) for everything else -- actually produce what it is meant
    to: functional interconnection where it matters, genuine diversity
    where it doesn't?
"""
import numpy as np
import calibration as cal
import time


def run_pattern_convergence(n_communities, n_shared_dims, n_local_dims, n_values,
                            shared_pull, local_pull, rounds, seed, mean_degree=6):
    rng = np.random.default_rng(seed)
    g = cal.build_small_world_network(n_communities, rng, mean_degree=mean_degree)
    g_csr = g.tocsr()
    neighbours = [g_csr.indices[g_csr.indptr[i]:g_csr.indptr[i+1]] for i in range(n_communities)]

    shared = rng.integers(0, n_values, size=(n_communities, n_shared_dims))
    local = rng.integers(0, n_values, size=(n_communities, n_local_dims))

    for r in range(rounds):
        i = rng.integers(0, n_communities)
        if len(neighbours[i]) == 0:
            continue
        j = neighbours[i][rng.integers(0, len(neighbours[i]))]

        shared_sim = (shared[i] == shared[j]).mean()
        local_sim = (local[i] == local[j]).mean() if n_local_dims > 0 else 0.0

        if rng.random() < shared_pull * shared_sim:
            diff_dims = np.where(shared[i] != shared[j])[0]
            if len(diff_dims) > 0:
                d = rng.choice(diff_dims)
                shared[i, d] = shared[j, d]
        if n_local_dims > 0 and rng.random() < local_pull * local_sim:
            diff_dims = np.where(local[i] != local[j])[0]
            if len(diff_dims) > 0:
                d = rng.choice(diff_dims)
                local[i, d] = local[j, d]

    compatible_pairs = 0
    total_pairs = 0
    for i in range(n_communities):
        for j in neighbours[i]:
            if j > i:
                total_pairs += 1
                if np.array_equal(shared[i], shared[j]):
                    compatible_pairs += 1
    compat_rate = compatible_pairs / max(1, total_pairs)

    unique_shared = len(set(map(tuple, shared)))
    unique_local = len(set(map(tuple, local))) if n_local_dims > 0 else 0

    return dict(compat_rate=compat_rate, unique_shared=unique_shared,
               unique_local=unique_local, n_communities=n_communities)


def run_with_assembly_standard(n_communities, n_shared_dims, n_local_dims, n_values,
                               local_pull, rounds, seed, standard_interval=50000,
                               mean_degree=6):
    """Distinct mechanism from pairwise drift: a regional assembly periodically
    DECIDES a shared-dimension standard (the currently most common value across
    the region on each shared dimension) and every community adopts it directly
    -- not gated by pairwise similarity at all, which is the actual content of
    "regional assemblies author the patterns," distinct from and considerably
    more powerful than accelerating neighbour-similarity-gated drift, which the
    pull-strength test above showed does NOT rescue fragmentation no matter how
    strong the pull. Local dimensions still evolve by ordinary pairwise drift,
    since nothing in the essay proposes regional standard-setting for them."""
    rng = np.random.default_rng(seed)
    g = cal.build_small_world_network(n_communities, rng, mean_degree=mean_degree)
    g_csr = g.tocsr()
    neighbours = [g_csr.indices[g_csr.indptr[i]:g_csr.indptr[i+1]] for i in range(n_communities)]

    shared = rng.integers(0, n_values, size=(n_communities, n_shared_dims))
    local = rng.integers(0, n_values, size=(n_communities, n_local_dims))

    for r in range(rounds):
        if r % standard_interval == 0 and r > 0:
            for d in range(n_shared_dims):
                vals, counts = np.unique(shared[:, d], return_counts=True)
                standard = vals[np.argmax(counts)]
                shared[:, d] = standard   # the assembly's decision applies region-wide

        i = rng.integers(0, n_communities)
        if len(neighbours[i]) == 0:
            continue
        j = neighbours[i][rng.integers(0, len(neighbours[i]))]
        if n_local_dims > 0:
            local_sim = (local[i] == local[j]).mean()
            if rng.random() < local_pull * local_sim:
                diff_dims = np.where(local[i] != local[j])[0]
                if len(diff_dims) > 0:
                    d = rng.choice(diff_dims)
                    local[i, d] = local[j, d]

    compatible_pairs = 0
    total_pairs = 0
    for i in range(n_communities):
        for j in neighbours[i]:
            if j > i:
                total_pairs += 1
                if np.array_equal(shared[i], shared[j]):
                    compatible_pairs += 1
    compat_rate = compatible_pairs / max(1, total_pairs)
    unique_local = len(set(map(tuple, local))) if n_local_dims > 0 else 0
    return dict(compat_rate=compat_rate, unique_local=unique_local)


if __name__ == "__main__":
    print("="*94)
    print("SANITY CHECK")
    print("="*94)
    r = run_pattern_convergence(200, n_shared_dims=4, n_local_dims=4, n_values=5,
                                shared_pull=0.6, local_pull=0.6, rounds=20000, seed=1)
    print(f"  symmetric pull, 200 communities: compatibility {r['compat_rate']:.1%}, "
          f"{r['unique_shared']} distinct shared dialects, {r['unique_local']} distinct local patterns")

    print("\n"+"="*94)
    print("P1 -- DOES PURE LOCAL CONVERGENCE PRODUCE REGION-WIDE COMPATIBILITY?")
    print("="*94)
    print("""
  No distinction between shared and local dimensions -- both pulled equally
  toward neighbours, testing whether ordinary local drift alone is enough.
""")
    t0 = time.time()
    print(f"  {'convergence pull':>18}{'adjacent compatibility':>24}{'distinct shared dialects':>26}")
    for pull in [0.2, 0.4, 0.6, 0.8, 1.0]:
        r = run_pattern_convergence(200, n_shared_dims=4, n_local_dims=0, n_values=5,
                                    shared_pull=pull, local_pull=0.0, rounds=25000, seed=2)
        print(f"  {pull:>18.1f}{r['compat_rate']:>24.1%}{r['unique_shared']:>26}")
    print(f"\n  ({time.time()-t0:.0f}s)")
    print("""
  Reading: if adjacent compatibility stays well below 100% even at strong
  convergence pull, and multiple distinct "dialects" persist region-wide,
  that is Axelrod's classic fragmentation result appearing here -- ordinary
  local drift, with no distinction between what needs to interconnect and
  what doesn't, does not reliably converge a whole region onto one workable
  standard for shared infrastructure.""")

    print("\n"+"="*94)
    print("P2 -- DOES THE ESSAY'S ACTUAL DESIGN (DIFFERENTIATED PULL) FIX IT?")
    print("="*94)
    print("""
  Section XIV's real specification: shared systems get regional-assembly
  authorship (a stronger, deliberate convergence pull, representing active
  coordination rather than passive drift), while local patterns keep only
  ordinary neighbour-drift strength. Testing whether this combination
  achieves both functional compatibility AND preserved local diversity.
""")
    print(f"  {'shared pull':>12}{'local pull':>12}{'compatibility':>15}{'shared dialects':>17}{'local patterns':>16}")
    for sp, lp, lab in [(0.4, 0.4, "symmetric (P1 baseline)"),
                        (0.9, 0.4, "differentiated: strong shared, ordinary local"),
                        (0.95, 0.2, "differentiated: very strong shared, weak local"),
                        (0.4, 0.05, "weak both (minimal coordination effort)")]:
        r = run_pattern_convergence(200, n_shared_dims=4, n_local_dims=4, n_values=5,
                                    shared_pull=sp, local_pull=lp, rounds=25000, seed=3)
        print(f"  {sp:>12.2f}{lp:>12.2f}{r['compat_rate']:>15.1%}{r['unique_shared']:>17}{r['unique_local']:>16}")
    print("""
  Reading: the essay's design is validated if a strong deliberate pull on
  shared dimensions achieves near-complete adjacent compatibility while
  the weak, ordinary pull on local dimensions still leaves many distinct
  local patterns standing -- functional interconnection where it is
  needed, genuine diversity everywhere else. If strong shared-dimension
  pull is required to reach good compatibility, that is itself informative:
  passive convergence is not enough, and Section XIV's "regional assemblies
  author" language needs to mean active coordination, not simply weaker
  central planning.""")
