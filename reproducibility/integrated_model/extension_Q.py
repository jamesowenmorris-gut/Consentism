"""
extension_Q.py -- does structural-position vulnerability compound when
founder capture, delegation concentration, and radicalisation susceptibility
all run on the SAME network simultaneously, rather than tested in isolation?
==============================================================================
Extensions F, P, and J each found a DIFFERENT institutional channel captured
by the same underlying mechanism: durable network-structural position.
Founder capture (F) showed it moving collective OPINION. Delegation
concentration (P) showed it moving formal VOTING WEIGHT. The radicalisation
defence (J) showed the identical mechanism, defensively, suppressing an
acting minority. All three were tested on SEPARATE networks with SEPARATE
populations. This asks the question none of them could: does the SAME
founder end up capturing BOTH opinion and votes on one real population, and
does a population already opinion-shifted by founder capture show WORSE
radicalisation susceptibility than a neutral one?

Q1: does founder structural advantage compound ACROSS channels -- does the
    founding cohort end up disproportionately holding BOTH opinion
    influence AND delegated voting weight on the same network, and is the
    combination worse than either tested alone would suggest?
Q2: does a population already opinion-shifted by founder capture show
    different (better or worse) susceptibility to radicalisation sentiment
    than a neutral-starting population, on the identical network?
"""
import numpy as np
import networkx as nx
import time

N_SEED = 100
M_ATTACH = 4
NEUTRAL = 0.50
SOURCE_OPINION = 0.95
ACTION_THRESHOLD = 0.70


def build_founder_network(n_final, n_seed=N_SEED, m=M_ATTACH, seed=1):
    g = nx.barabasi_albert_graph(n_final, m, seed=seed)
    return g


def opinion_diffusion(g_adj, degree, source_nodes, source_opinion=SOURCE_OPINION,
                      neutral=NEUTRAL, diffusion_rate=0.15, rounds=40):
    n = g_adj.shape[0]
    opinion = np.full(n, neutral, dtype=np.float64)
    mask = np.zeros(n, dtype=bool)
    mask[source_nodes] = True
    opinion[mask] = source_opinion
    for _ in range(rounds):
        neighbour_mean = g_adj.dot(opinion) / degree
        new_opinion = opinion + diffusion_rate * (neighbour_mean - opinion)
        new_opinion[mask] = source_opinion
        opinion = new_opinion
    return opinion


def run_delegation_on_network(g_adj, degree, n, rounds, seed, cap=None,
                              direct_engagement=0.33, preferential_strength=2.0):
    rng = np.random.default_rng(seed)
    g_csr = g_adj.tocsr()
    neighbours = [g_csr.indices[g_csr.indptr[i]:g_csr.indptr[i+1]] for i in range(n)]
    engagement = rng.beta(2, 4, n)
    delegate_to = np.full(n, -1, dtype=int)
    received = np.zeros(n)
    for r in range(rounds):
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


def run_radicalisation_on_network(g_adj, degree, n, years, seed, persecution_severity,
                                  internal_diffusion, initial_opinion=None):
    rng = np.random.default_rng(seed)
    susceptibility = rng.beta(2, 5, n)
    if initial_opinion is not None:
        sentiment = np.clip((initial_opinion - NEUTRAL) * 0.3, 0, 1)
    else:
        sentiment = np.zeros(n)
    for y in range(years):
        push = susceptibility * persecution_severity * 0.12
        sentiment = np.clip(sentiment + push, 0, 1)
        neighbour_mean = g_adj.dot(sentiment) / degree
        diffusion_term = internal_diffusion * (neighbour_mean - sentiment)
        sentiment = np.clip(sentiment + diffusion_term, 0, 1)
    acting_share = (sentiment >= ACTION_THRESHOLD).mean()
    return sentiment.mean(), acting_share


if __name__ == "__main__":
    print("="*94)
    print("Q1 -- DOES FOUNDER ADVANTAGE COMPOUND ACROSS OPINION AND DELEGATED VOTING WEIGHT?")
    print("="*94)
    print("""
  One network, one founding cohort, both mechanisms run on it simultaneously:
  does the SAME hundred founders end up disproportionately capturing BOTH
  collective opinion (Extension F's mechanism) AND delegated voting weight
  (Extension P's mechanism), and is their combined position worse than
  either channel tested alone would suggest?
""")
    t0 = time.time()
    n_final = 6000
    g = build_founder_network(n_final, seed=21)
    g_adj = nx.to_scipy_sparse_array(g, format="csr", dtype=np.float32)
    degree = np.asarray(g_adj.sum(axis=1)).flatten()
    degree[degree == 0] = 1

    founders = list(range(N_SEED))
    rng = np.random.default_rng(22)
    random_cohort = list(rng.choice(n_final, size=N_SEED, replace=False))

    op_founder = opinion_diffusion(g_adj, degree, founders)
    op_random = opinion_diffusion(g_adj, degree, random_cohort)
    exc_founder_opinion = op_founder[~np.isin(np.arange(n_final), founders)].mean() - NEUTRAL
    exc_random_opinion = op_random[~np.isin(np.arange(n_final), random_cohort)].mean() - NEUTRAL

    eff = run_delegation_on_network(g_adj, degree, n_final, rounds=150, seed=23, direct_engagement=0.33)
    total_weight = eff.sum()
    founder_vote_share = eff[founders].sum() / total_weight
    random_vote_share = eff[random_cohort].sum() / total_weight
    fair_share = N_SEED / n_final

    print(f"  founding cohort: {N_SEED} of {n_final} ({fair_share:.2%} of population)")
    print(f"\n  {'':>30}{'founders':>14}{'random cohort':>16}{'fair share':>13}")
    print(f"  {'opinion excess (Ext F)':>30}{exc_founder_opinion:>14.4f}{exc_random_opinion:>16.4f}{'0.0':>13}")
    print(f"  {'delegated voting weight share':>30}{founder_vote_share:>14.2%}{random_vote_share:>16.2%}{fair_share:>13.2%}")
    print(f"\n  ({time.time()-t0:.0f}s)")
    print("""
  Reading: if founders hold BOTH disproportionate opinion influence AND
  disproportionate delegated voting weight -- not just one or the other --
  that confirms the two channels are not independent safeguards each
  bearing separate risk, but the same structural position expressing
  itself twice. A person or cohort capturing both channels simultaneously
  holds power neither Section IV's firewall (which addresses votes) nor
  the disagreement obligation (which addresses opinion) was designed to
  jointly contain, because neither was built with the other's failure mode
  in mind.""")

    print("\n"+"="*94)
    print("Q2 -- DOES PRIOR OPINION CAPTURE CHANGE RADICALISATION SUSCEPTIBILITY?")
    print("="*94)
    print("""
  On the SAME network, comparing radicalisation sentiment spread starting
  from a NEUTRAL population against one that has already been opinion
  -shifted by founder capture (using the actual opinion distribution from
  Q1 above as the starting condition) -- testing whether one exploited
  channel changes vulnerability on a different one.
""")
    print(f"  {'starting condition':>28}{'mean sentiment @20y':>22}{'acting share @20y':>20}")
    for lab, init_op in [("neutral population", None), ("founder-opinion-shifted", op_founder)]:
        results_mean = []
        results_acting = []
        for s in range(6):
            m, a = run_radicalisation_on_network(g_adj, degree, n_final, years=20, seed=100+s,
                                                 persecution_severity=0.5, internal_diffusion=0.12,
                                                 initial_opinion=init_op)
            results_mean.append(m); results_acting.append(a)
        print(f"  {lab:>28}{np.mean(results_mean):>22.3f}{np.mean(results_acting):>20.2%}")
    print("""
  Reading: if the founder-opinion-shifted population shows a HIGHER acting
  share under identical persecution stress than the neutral population,
  that is the compounding effect this test exists to find -- one exploited
  structural channel leaves the population more vulnerable on a formally
  unrelated axis, because both ride the same underlying network geometry.
  If the two starting conditions produce statistically similar outcomes,
  that is equally informative: the channels may be independent in practice
  even though they share a mechanism in theory.""")
