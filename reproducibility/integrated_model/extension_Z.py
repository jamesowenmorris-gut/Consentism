"""
extension_Z.py -- does hub-targeted falsehood spread faster than dispersed
falsehood, does the disagreement obligation contain it, and does the
now-three-times-validated hub-pool counter-messaging mechanism work a
fourth time against a structurally different problem?
==============================================================================
The ledger's "some falsehood will circulate" has never been tested directly
-- Extension Y addressed the neighbouring "wrongs go unreported" half of the
same sentence and left this half untouched. This synthesises three prior
findings rather than repeating any one of them. Extension E found
adversarial hub-targeting a devastatingly efficient attack on TRUST
specifically (a well-chosen 4% beating an undirected 6%+). Section XI
specifies a disagreement obligation -- personal agents surfacing the
strongest opposing case -- as a defence against exactly this kind of
one-sided narrative capture, but it has only ever been tested at a general,
population-wide strength (Extension F), never against a hub-targeted
falsehood specifically. And Extensions T, W, and Y each found hub-pool,
sortition-rotated counter-engagement outperforming population-wide effort
for a genuinely different underlying problem each time. This asks whether
all three findings hold together against a false CLAIM specifically, rather
than against trust, sentiment, hesitancy, or reporting propensity.

Z1: does hub-targeted false-claim seeding achieve higher population-wide
    belief than random seeding at the same total seed size, extending
    Extension E's trust-attack finding to a specific falsehood?
Z2: does the disagreement obligation, modelled as it was in Extension F,
    reduce false-belief uptake -- and is it equally effective against
    hub-targeted and random seeding, or does targeting defeat it
    disproportionately?
Z3: does hub-pool counter-messaging close the remaining gap, extending the
    validated T/W/Y mechanism to a fourth, structurally different problem?
"""
import numpy as np
import networkx as nx
import time

NEUTRAL = 0.0
FALSE_BELIEF = 1.0


def build_network(n, seed, m=4):
    return nx.barabasi_albert_graph(n, m, seed=seed)


def run_falsehood_spread(g_adj, degree, n, seed, seed_size, targeting="random",
                         rounds=30, diffusion_rate=0.15, disagreement_strength=0.0,
                         counter_mode="none", counter_size=100, counter_strength=0.5,
                         rotation_every=5, hub_pool_frac=0.05):
    rng = np.random.default_rng(seed)
    belief = np.full(n, NEUTRAL, dtype=np.float64)

    hub_order = np.argsort(-degree)
    if targeting == "hub":
        seed_nodes = hub_order[:seed_size]
    else:
        seed_nodes = rng.choice(n, size=seed_size, replace=False)
    seed_mask = np.zeros(n, dtype=bool)
    seed_mask[seed_nodes] = True
    belief[seed_mask] = FALSE_BELIEF

    def draw_counter():
        if counter_mode == "hub_pool":
            pool = hub_order[:int(n * hub_pool_frac)]
            return rng.choice(pool, size=counter_size, replace=False)
        elif counter_mode == "random":
            return rng.choice(n, size=counter_size, replace=False)
        return np.array([], dtype=int)

    counter_cohort = draw_counter()

    for r in range(rounds):
        if counter_mode != "none" and rotation_every and r > 0 and r % rotation_every == 0:
            counter_cohort = draw_counter()

        neighbour_mean = g_adj.dot(belief) / degree
        diffusion_term = diffusion_rate * (neighbour_mean - belief)

        if disagreement_strength > 0:
            global_mean = belief.mean()
            diffusion_term = (1 - disagreement_strength) * diffusion_term + \
                              disagreement_strength * diffusion_rate * (global_mean - belief)

        if len(counter_cohort) > 0:
            counter_source = np.zeros(n)
            counter_source[counter_cohort] = counter_strength
            counter_pull = g_adj.dot(counter_source) / degree
            diffusion_term = diffusion_term - counter_pull * belief

        belief = np.clip(belief + diffusion_term, 0, 1)
        belief[seed_mask] = FALSE_BELIEF

    return belief, seed_mask


if __name__ == "__main__":
    print("="*94)
    print("Z1 — DOES HUB-TARGETED FALSEHOOD SPREAD FURTHER THAN RANDOM, AT THE SAME SEED SIZE?")
    print("="*94)
    t0 = time.time()
    n = 10000
    g = build_network(n, seed=51)
    g_adj = nx.to_scipy_sparse_array(g, format="csr", dtype=np.float32)
    degree = np.asarray(g_adj.sum(axis=1)).flatten()
    degree[degree == 0] = 1

    print(f"\n  {'seed size':>12}{'% of pop':>10}{'random-seeded belief':>22}{'hub-seeded belief':>20}")
    for seed_size in [50, 100, 200, 400]:
        belief_r, mask_r = run_falsehood_spread(g_adj, degree, n, seed=1, seed_size=seed_size, targeting="random")
        belief_h, mask_h = run_falsehood_spread(g_adj, degree, n, seed=1, seed_size=seed_size, targeting="hub")
        avg_r = belief_r[~mask_r].mean()
        avg_h = belief_h[~mask_h].mean()
        print(f"  {seed_size:>12}{seed_size/n:>10.1%}{avg_r:>22.4f}{avg_h:>20.4f}")
    print(f"\n  ({time.time()-t0:.0f}s)")
    print("""
  Reading: if hub-targeted seeding produces substantially higher population
  -wide false belief than random seeding at the identical seed size, that
  extends Extension E's trust-attack finding to a specific falsehood --
  confirming the vulnerability is general to hub-targeted narrative attacks,
  not specific to the trust mechanism Extension E originally tested.""")

    print("\n"+"="*94)
    print("Z2 — DOES THE DISAGREEMENT OBLIGATION CONTAIN IT, AND EQUALLY FOR BOTH ATTACK TYPES?")
    print("="*94)
    print(f"\n  {'disagreement strength':>22}{'random-seeded belief':>22}{'hub-seeded belief':>20}{'ratio':>10}")
    seed_size = 200
    for d_strength in [0.0, 0.15, 0.30, 0.50]:
        belief_r, mask_r = run_falsehood_spread(g_adj, degree, n, seed=1, seed_size=seed_size,
                                                 targeting="random", disagreement_strength=d_strength)
        belief_h, mask_h = run_falsehood_spread(g_adj, degree, n, seed=1, seed_size=seed_size,
                                                 targeting="hub", disagreement_strength=d_strength)
        avg_r = belief_r[~mask_r].mean(); avg_h = belief_h[~mask_h].mean()
        ratio = avg_h / max(1e-6, avg_r)
        print(f"  {d_strength:>22.2f}{avg_r:>22.4f}{avg_h:>20.4f}{ratio:>9.2f}x")
    print("""
  Reading: if the disagreement obligation reduces both attack types but the
  hub-seeded advantage over random persists (ratio stays well above 1x)
  even at high disagreement strength, that mirrors Extension F's finding
  for opinion capture: a real, partial defence that dampens without
  neutralising a structurally-targeted attack.""")

    print("\n"+"="*94)
    print("Z3 — DOES HUB-POOL COUNTER-MESSAGING CLOSE THE GAP, A FOURTH TIME?")
    print("="*94)
    print(f"\n  {'condition':<44}{'hub-seeded belief (200 seeds)':>32}")
    belief_base, mask_base = run_falsehood_spread(g_adj, degree, n, seed=1, seed_size=200, targeting="hub")
    print(f"  {'no defence':<44}{belief_base[~mask_base].mean():>32.4f}")

    belief_dis, mask_dis = run_falsehood_spread(g_adj, degree, n, seed=1, seed_size=200, targeting="hub",
                                                disagreement_strength=0.5)
    print(f"  {'disagreement obligation only (strength 0.5)':<44}{belief_dis[~mask_dis].mean():>32.4f}")

    belief_rand_counter, mask_rc = run_falsehood_spread(g_adj, degree, n, seed=1, seed_size=200, targeting="hub",
                                                        counter_mode="random", counter_size=100,
                                                        counter_strength=0.5, rotation_every=5)
    print(f"  {'random-population counter-messaging':<44}{belief_rand_counter[~mask_rc].mean():>32.4f}")

    belief_hub_counter, mask_hc = run_falsehood_spread(g_adj, degree, n, seed=1, seed_size=200, targeting="hub",
                                                       counter_mode="hub_pool", counter_size=100,
                                                       counter_strength=0.5, rotation_every=5, hub_pool_frac=0.05)
    print(f"  {'hub-pool counter-messaging, rotated (T/W/Y mechanism)':<44}{belief_hub_counter[~mask_hc].mean():>32.4f}")

    belief_both, mask_both = run_falsehood_spread(g_adj, degree, n, seed=1, seed_size=200, targeting="hub",
                                                   disagreement_strength=0.3, counter_mode="hub_pool",
                                                   counter_size=100, counter_strength=0.5, rotation_every=5,
                                                   hub_pool_frac=0.05)
    print(f"  {'disagreement obligation + hub-pool counter-messaging':<44}{belief_both[~mask_both].mean():>32.4f}")
    print("""
  Reading: this is the fourth test of the hub-pool mechanism against a
  structurally different problem -- not sentiment, hesitancy, or reporting
  propensity, but a specific seeded falsehood under deliberate hub-targeted
  attack. If it again substantially outperforms both no defence and
  random-population counter-messaging, and combining it with the
  disagreement obligation does better still, that is strong evidence this
  is a general property of the architecture's tools against hub-mediated
  attacks specifically, not a coincidence of any one application.""")
