"""
extension_F.py — institutional capture without breaking any formal rule
==========================================================================
Section XX claims constitutional firewalls (one-person-one-vote, nothing
purchasable, anonymous civil-society funding) "must be present from the
first hundred members, because governance culture is nearly impossible to
retrofit" -- but never tests why the first hundred specifically, or whether
the risk fades with scale. This models a capture mechanism the formal
firewalls do not touch at all: real social networks grow by PREFERENTIAL
ATTACHMENT (new members disproportionately connect to whoever is already
well-connected), which means simply being present at founding can produce a
permanent structural hub position with no rule-breaking whatsoever. And
hub position matters for more than trust collapse (Extensions A, D, E) --
it plausibly matters for ordinary OPINION FORMATION before any vote is
cast, which one-person-one-vote has no mechanism to regulate, because it
is not a governance rule at all. It is just how people talk to each other.

F1: does a founding cohort's structural hub position persist as the network
    scales to realistic sizes, or does growth dilute it?
F2: does that structural position translate into disproportionate influence
    over collective OPINION via ordinary social diffusion, even though no
    formal vote-weighting rule is ever violated?
F3: at what network size (if any) does the founders' influence advantage
    become negligible -- testing the essay's "first hundred members" claim
    directly?
"""
import numpy as np
import networkx as nx
import time

N_SEED = 100          # "the first hundred members"
M_ATTACH = 4           # new edges per new node (BA parameter; mean degree ~2m)
NEUTRAL = 0.50
SOURCE_OPINION = 0.95


def build_founder_network(n_final, n_seed=N_SEED, m=M_ATTACH, seed=1):
    """Barabasi-Albert preferential-attachment growth. Nodes 0..n_seed-1 are
    present from the network's earliest formation (the founding cohort);
    later nodes join one at a time, preferentially connecting to whichever
    existing nodes already have the most connections -- including, and
    especially, the founders, purely because they had a head start. No
    deliberate manipulation is modelled; this is what NORMAL, honest social
    network growth does on its own."""
    return nx.barabasi_albert_graph(n_final, m, seed=seed)


def opinion_diffusion(g, source_nodes, source_opinion=SOURCE_OPINION, neutral=NEUTRAL,
                      diffusion_rate=0.15, rounds=40):
    n = g.number_of_nodes()
    adj = nx.to_scipy_sparse_array(g, format="csr", dtype=np.float32)
    degree = np.asarray(adj.sum(axis=1)).flatten()
    degree[degree == 0] = 1
    opinion = np.full(n, neutral, dtype=np.float64)
    source_mask = np.zeros(n, dtype=bool)
    source_mask[source_nodes] = True
    opinion[source_mask] = source_opinion
    for _ in range(rounds):
        neighbour_mean = adj.dot(opinion) / degree
        new_opinion = opinion + diffusion_rate * (neighbour_mean - opinion)
        new_opinion[source_mask] = source_opinion  # sustained advocacy: fixed, not diffused away
        opinion = new_opinion
    return opinion, source_mask


if __name__ == "__main__":
    print("="*94)
    print("F1 — DOES THE FOUNDING COHORT'S STRUCTURAL ADVANTAGE PERSIST AT SCALE?")
    print("="*94)
    print(f"\n  Tracking the degree PERCENTILE of the first {N_SEED} members as the network")
    print("  grows, purely from ordinary preferential attachment (no manipulation).\n")
    t0 = time.time()
    print(f"  {'final network size':>20}{'founder mean percentile':>26}{'founder median percentile':>28}")
    for n_final in [1000, 5000, 20000, 100000]:
        g = build_founder_network(n_final, seed=10)
        degrees = np.array([d for _, d in g.degree()])
        ranks = degrees.argsort().argsort() / (len(degrees) - 1) * 100  # percentile, 100=highest degree
        founder_percentiles = ranks[:N_SEED]
        print(f"  {n_final:>20,}{founder_percentiles.mean():>26.1f}{np.median(founder_percentiles):>28.1f}")
    print(f"\n  ({time.time()-t0:.0f}s)")
    print("""
  Reading: 50th percentile would mean the founding cohort is statistically
  indistinguishable from everyone else -- growth has fully diluted their
  head start. A percentile that stays high (close to 100) regardless of
  final network size means the structural advantage is PERMANENT: no
  amount of later, honest growth erases it, because the mechanism (new
  members preferentially connecting to existing hubs) reinforces itself
  at every stage of growth, not just the founding one.""")

    print("\n"+"="*94)
    print("F2 — DOES STRUCTURAL POSITION TRANSLATE INTO OPINION INFLUENCE?")
    print("="*94)
    print("""
  A pure social-diffusion test, entirely separate from any voting mechanism:
  a cohort of 100 people holds and persistently expresses a fixed strong
  opinion (representing sustained advocacy, exactly what a real founder or
  charismatic figure does). Everyone else starts neutral and updates their
  own opinion toward their network neighbours' average each round -- the
  same mechanism Section III/Extension A used for trust, applied here to
  opinion formation, which one-person-one-vote has no power over because it
  happens before anyone votes.

  Comparing: the SAME cohort size and the SAME fixed opinion, originating
  from the founding cohort (structurally advantaged) versus from 100
  ordinary members chosen at random.
""")
    print(f"  {'network size':>15}{'founders as source':>22}{'random 100 as source':>24}{'ratio of excess':>18}")
    t0 = time.time()
    for n_final in [1000, 5000, 20000, 100000]:
        g = build_founder_network(n_final, seed=10)
        rng = np.random.default_rng(20)

        op_founder, mask_f = opinion_diffusion(g, list(range(N_SEED)))
        rest_founder_mean = op_founder[~mask_f].mean()

        random_source = rng.choice(n_final, size=N_SEED, replace=False)
        op_random, mask_r = opinion_diffusion(g, random_source)
        rest_random_mean = op_random[~mask_r].mean()

        excess_founder = rest_founder_mean - NEUTRAL
        excess_random = rest_random_mean - NEUTRAL
        ratio = excess_founder / excess_random if excess_random > 1e-6 else float('inf')
        print(f"  {n_final:>15,}{rest_founder_mean:>22.3f}{rest_random_mean:>24.3f}{ratio:>17.2f}x")
    print(f"\n  ({time.time()-t0:.0f}s)")
    print("""
  Reading: both columns report the REST of the population's average opinion
  after diffusion (source cohort excluded, since their opinion was fixed by
  construction, not earned). 'Ratio of excess' compares how far each moved
  the population above neutral (0.50). A ratio near 1.0 means founding
  position confers no advantage over an equally-sized random group; a ratio
  well above 1.0 is measurable, quantifiable soft power over collective
  opinion -- accumulated entirely through ordinary network position, with
  no vote ever weighted differently and no formal rule ever broken. This is
  a capture mechanism the essay's firewalls do not address, because it is
  not a voting-rule problem at all -- it is what happens before anyone votes.""")


    print("\n"+"="*94)
    print("F3 — DOES SORTITION CORRECT FOR PRE-SHAPED OPINION, OR JUST SAMPLE IT?")
    print("="*94)
    print("""
  Sortition (Section VII, XVI) protects panel MEMBERSHIP from being packed
  with loyalists -- but panels are drawn from whatever the population's
  opinion climate already is. If founder-diffusion has already shifted
  ambient opinion before a panel is ever convened, a genuinely random panel
  reflects that shift faithfully; it has no mechanism to correct for it,
  because correcting ambient opinion was never what sortition was built to do.
""")
    print(f"  {'network size':>15}{'population mean':>18}{'sortition panel (n=100)':>26}{'sortition panel (n=500)':>26}")
    for n_final in [5000, 20000, 100000]:
        g = build_founder_network(n_final, seed=10)
        op_founder, mask_f = opinion_diffusion(g, list(range(N_SEED)))
        pop_mean = op_founder[~mask_f].mean()
        rng = np.random.default_rng(30)
        rest_idx = np.where(~mask_f)[0]
        panel_100 = rng.choice(rest_idx, size=100, replace=False)
        panel_500 = rng.choice(rest_idx, size=500, replace=False)
        print(f"  {n_final:>15,}{pop_mean:>18.3f}{op_founder[panel_100].mean():>26.3f}{op_founder[panel_500].mean():>26.3f}")
    print("""
  Reading: if the sortition panels' mean opinion matches the population mean
  (both shifted equally above neutral), that confirms sortition provides NO
  protection against this capture mechanism -- it was designed to prevent
  panels being deliberately packed with a founder's allies, which is a
  different problem from the population's ambient opinion already being
  shaped before anyone is selected. A random sample of a biased population
  is still biased.""")

    print("\n"+"="*94)
    print("F4 — DOES THE DISAGREEMENT OBLIGATION (Section IX/XI) DAMPEN THE EFFECT?")
    print("="*94)
    print("""
  Personal agents are constitutionally required to surface the strongest
  opposing case (Section XI), which should counteract pure local-neighbour
  conformity by exposing each agent to the wider population's views, not
  just their immediate, potentially founder-dominated neighbourhood.
  Modelled as reduced weight on purely local diffusion, redirected toward
  the population-wide signal, at increasing "disagreement strength."
""")
    def opinion_diffusion_with_disagreement(g, source_nodes, disagreement_strength,
                                            source_opinion=SOURCE_OPINION, neutral=NEUTRAL,
                                            diffusion_rate=0.15, rounds=40):
        n = g.number_of_nodes()
        adj = nx.to_scipy_sparse_array(g, format="csr", dtype=np.float32)
        degree = np.asarray(adj.sum(axis=1)).flatten()
        degree[degree == 0] = 1
        opinion = np.full(n, neutral, dtype=np.float64)
        source_mask = np.zeros(n, dtype=bool)
        source_mask[source_nodes] = True
        opinion[source_mask] = source_opinion
        for _ in range(rounds):
            neighbour_mean = adj.dot(opinion) / degree
            global_mean = opinion.mean()
            pull = (1 - disagreement_strength) * (neighbour_mean - opinion) + \
                   disagreement_strength * (global_mean - opinion)
            new_opinion = opinion + diffusion_rate * pull
            new_opinion[source_mask] = source_opinion
            opinion = new_opinion
        return opinion, source_mask

    print(f"  {'disagreement strength':>22}{'founder excess':>18}{'random excess':>18}{'ratio':>10}")
    n_final = 20000
    g = build_founder_network(n_final, seed=10)
    rng = np.random.default_rng(20)
    random_source = rng.choice(n_final, size=N_SEED, replace=False)
    for d in [0.0, 0.1, 0.2, 0.35, 0.5]:
        op_f, mask_f = opinion_diffusion_with_disagreement(g, list(range(N_SEED)), d)
        op_r, mask_r = opinion_diffusion_with_disagreement(g, random_source, d)
        exc_f = op_f[~mask_f].mean() - NEUTRAL
        exc_r = op_r[~mask_r].mean() - NEUTRAL
        ratio = exc_f/exc_r if exc_r > 1e-6 else float('inf')
        print(f"  {d:>22.2f}{exc_f:>18.3f}{exc_r:>18.3f}{ratio:>9.2f}x")
    print("""
  Reading: at disagreement_strength=0 this reproduces F2's n=20,000 result
  as a consistency check. Rising strength should shrink BOTH columns (less
  conformity overall) -- the question is whether it shrinks the RATIO, i.e.
  whether it specifically closes the founder-vs-random gap rather than just
  damping diffusion generally. If the ratio stays large even at high
  disagreement strength, the obligation helps but does not solve the
  capture problem; if the ratio collapses toward 1.0, it is a genuine and
  sufficient structural defence.""")
