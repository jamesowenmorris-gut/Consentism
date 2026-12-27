"""
extension_BB.py -- does an adversary who specifically targets the CURRENT
discipline cohort defeat the radicalisation defence more efficiently than
attacking the general population, and does rotation itself protect against
exactly this threat?
==============================================================================
Extension T validated hub-pool sortition -- a discipline role drawn from a
network's most-connected citizens, rotated periodically -- as a strong
defence against organically-arising radicalisation sentiment. Extension Z
found the same CLASS of defence has a real, bounded weakness against a
deliberate adversary attacking the general population with a targeted
falsehood. This asks a sharper and more realistic question: since a public
reliability/discipline role is, by its nature, publicly known (it has to be,
to be trusted), what happens when an adversary does not attack the
population at all, but instead identifies and specifically neutralises
whoever currently HOLDS the discipline role -- a well-documented real-world
tactic (pressuring, discrediting, or co-opting community organisers rather
than the public they serve)? And does rotation itself, which Extensions R
and T both established as valuable for other reasons, turn out to provide a
DIFFERENT kind of protection here: continuous re-investment required from
the adversary, since neutralising a cohort becomes wasted effort the moment
rotation replaces them?

BB1: does cohort-specific targeting defeat the defence more efficiently
     than the general-population attack Extension Z tested, at comparable
     adversary effort?
BB2: does faster rotation limit the adversary's effective "dwell time" to
     neutralise cohort members before they are replaced, providing real
     protection against this specific threat model?
BB3: is there a rotation speed fast enough to make cohort-targeting
     effectively unprofitable, restoring most of Extension T's original
     protection despite the adversary's new strategy?
"""
import numpy as np
import networkx as nx
import time

ACTION_THRESHOLD = 0.70


def build_network(n, seed, m=4):
    return nx.barabasi_albert_graph(n, m, seed=seed)


def run_with_cohort_targeting(g_adj, degree, n, years, seed, persecution_severity,
                              internal_diffusion, discipline_size=100, discipline_strength=0.6,
                              rotation_every=5, hub_pool_frac=0.05,
                              neutralization_rate=0.0, neutralization_delay=1):
    rng = np.random.default_rng(seed)
    susceptibility = rng.beta(2, 5, n)
    sentiment = np.zeros(n)
    hub_order = np.argsort(-degree)
    hub_pool = hub_order[:int(n * hub_pool_frac)]

    cohort = rng.choice(hub_pool, size=discipline_size, replace=False)
    neutralized = np.zeros(discipline_size, dtype=bool)
    time_since_rotation = 0

    for y in range(years):
        if rotation_every and y > 0 and y % rotation_every == 0:
            cohort = rng.choice(hub_pool, size=discipline_size, replace=False)
            neutralized = np.zeros(discipline_size, dtype=bool)
            time_since_rotation = 0
        else:
            time_since_rotation += 1

        if neutralization_rate > 0 and time_since_rotation >= neutralization_delay:
            still_aligned = np.where(~neutralized)[0]
            n_to_neutralize = int(len(still_aligned) * neutralization_rate)
            if n_to_neutralize > 0:
                targets = rng.choice(still_aligned, size=n_to_neutralize, replace=False)
                neutralized[targets] = True

        aligned_mask = ~neutralized

        push = susceptibility * persecution_severity * 0.12
        sentiment = np.clip(sentiment + push, 0, 1)
        neighbour_mean = g_adj.dot(sentiment) / degree
        damp_source = np.zeros(n)
        aligned_cohort = cohort[aligned_mask]
        damp_source[aligned_cohort] = discipline_strength
        damp = g_adj.dot(damp_source) / degree
        diffusion_term = internal_diffusion * (neighbour_mean - sentiment) - damp * sentiment
        sentiment = np.clip(sentiment + diffusion_term, 0, 1)
        sentiment[aligned_cohort] = 0.01

    acting_share = (sentiment >= ACTION_THRESHOLD).mean()
    return sentiment.mean(), acting_share


if __name__ == "__main__":
    print("="*94)
    print("VALIDATION — reproducing Extension T's hub-pool result with no targeting")
    print("="*94)
    n = 6000
    g = build_network(n, seed=1)
    g_adj = nx.to_scipy_sparse_array(g, format="csr", dtype=np.float32)
    degree = np.asarray(g_adj.sum(axis=1)).flatten()
    degree[degree == 0] = 1

    def batch(n_seeds=6, **kw):
        ms, ac = [], []
        for s in range(n_seeds):
            m_, a_ = run_with_cohort_targeting(g_adj, degree, n, years=25, seed=1000 + s,
                                               persecution_severity=0.6, internal_diffusion=0.12, **kw)
            ms.append(m_); ac.append(a_)
        return np.mean(ms), np.mean(ac)

    m0, a0 = batch(neutralization_rate=0.0)
    print(f"  hub-pool sortition, no targeting: mean sentiment {m0:.3f} | acting share {a0:.2%}")
    print("  (should be close to Extension T's ~0.3% acting share result)")

    print("\n"+"="*94)
    print("BB1 — DOES COHORT-SPECIFIC TARGETING DEFEAT THE DEFENCE?")
    print("="*94)
    print(f"\n  {'neutralization rate/year':>26}{'mean sentiment':>16}{'acting share':>15}")
    for rate in [0.0, 0.10, 0.25, 0.50, 1.0]:
        m_, a_ = batch(neutralization_rate=rate, rotation_every=5)
        print(f"  {rate:>26.2f}{m_:>16.3f}{a_:>15.2%}")
    print("""
  Reading: rate=1.0 represents an adversary able to fully neutralise the
  current cohort every year, an upper-bound worst case. If acting share
  climbs back toward the undefended baseline (~4%) even at moderate
  neutralisation rates, that confirms cohort-specific targeting is a real
  and serious threat to this defence, distinct from the general-population
  attack Extension Z already found only partially contained.""")

    print("\n"+"="*94)
    print("BB2 — DOES FASTER ROTATION LIMIT THE ADVERSARY'S EFFECTIVE DWELL TIME?")
    print("="*94)
    print(f"\n  {'rotation every (years)':>24}{'acting share, rate=0.5':>26}{'acting share, rate=1.0':>26}")
    for rot in [10, 5, 3, 1]:
        _, a_50 = batch(neutralization_rate=0.5, rotation_every=rot)
        _, a_100 = batch(neutralization_rate=1.0, rotation_every=rot)
        print(f"  {rot:>24}{a_50:>26.2%}{a_100:>26.2%}")
    print("""
  Reading: if faster rotation substantially reduces acting share even
  against a fully-neutralising adversary (rate=1.0), that confirms rotation
  provides a SEPARATE and DISTINCT protection here from its original
  purpose (Extensions R/T's protection against informal capture) --
  limiting how long a neutralised cohort can remain neutralised, forcing
  continuous re-investment from the adversary rather than one-time capture.""")

    print("\n"+"="*94)
    print("BB3 — IS THERE A ROTATION SPEED THAT RESTORES MOST OF THE ORIGINAL PROTECTION?")
    print("="*94)
    print(f"\n  {'rotation every (years)':>24}{'delay=1yr, rate=1.0':>22}{'delay=2yr, rate=1.0':>22}")
    for rot in [5, 3, 2, 1]:
        _, a_d1 = batch(neutralization_rate=1.0, rotation_every=rot, neutralization_delay=1)
        _, a_d2 = batch(neutralization_rate=1.0, rotation_every=rot, neutralization_delay=2)
        print(f"  {rot:>24}{a_d1:>22.2%}{a_d2:>22.2%}")
    print("""
  Reading: neutralization_delay represents how long it realistically takes
  an adversary to identify and successfully pressure a cohort member --
  if this takes at least a year or two in practice, and rotation happens
  at a comparable or faster cadence, the adversary may never complete a
  full neutralisation cycle before the cohort changes. This is the
  actionable design question: what rotation speed, relative to realistic
  adversary dwell time, keeps this defence viable against deliberate
  targeting rather than only organic sentiment.""")
