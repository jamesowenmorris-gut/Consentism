"""
calibration.py — Real-data anchors for the integrated model
=============================================================
Every load-bearing parameter used by the integrated ABM is defined here, with
its source, its confidence level, and — where a distribution rather than a
point value is needed — a fitted functional form with documented justification.

This module replaces ad hoc "ANCHORED" judgments from the original 46 scripts
with explicit, checkable choices. It does NOT claim independent verification:
figures are approximate, drawn from training knowledge of published research
and statistical agencies, not re-derived from primary sources. Where no real
anchor exists, that is stated, and the parameter is marked INVENTED exactly as
in PARAMETERS.md.

Confidence levels:
  HIGH   - well-established, low year-to-year volatility, cited in multiple
           independent sources during training
  MEDIUM - directionally solid, magnitude uncertain
  LOW    - a real phenomenon anchors the existence of the parameter; its value
           here is a judgement call, clearly flagged
"""
import numpy as np
from dataclasses import dataclass, field

RNG_SEED_DEFAULT = 20260730  # date-based, fixed for reproducibility

# ---------------------------------------------------------------------------
# 1. WEALTH / ALLOWANCE-CAPACITY HETEROGENEITY
# ---------------------------------------------------------------------------
# Real economies show wealth distributed as a lognormal body with a Pareto
# tail (Yakovenko & Rosser 2009, "Colloquium: Statistical mechanics of money,
# wealth, and income"; Chakraborti & Patriarca 2008). This is used here NOT
# for money (which does not exist in the architecture) but as the best
# available real-world analogue for a heterogeneous population's underlying
# "capacity to engage" — health, energy, social capital, time availability —
# traits that plausibly follow a similar heavy-tailed shape and that the
# architecture's flat allowance is explicitly designed to not track.
# Confidence: MEDIUM (the functional form is well-evidenced for wealth; using
# it as a proxy for engagement capacity is an analogical choice, not a fact).
WEALTH_LOGNORMAL_SIGMA = 0.55      # body of the distribution
WEALTH_PARETO_ALPHA = 1.5          # tail exponent (typical empirical range 1.3-1.8)
WEALTH_PARETO_THRESHOLD = 0.90     # top decile enters the tail regime

# ---------------------------------------------------------------------------
# 2. GENERALISED TRUST — cross-country spread
# ---------------------------------------------------------------------------
# World Values Survey "most people can be trusted" question. Approximate
# shares (training-data recollection, not re-verified): Nordic countries
# highest (~60-74%), most of Latin America / much of Sub-Saharan Africa and
# parts of the post-Soviet space lowest (~5-25%), with a broad middle band.
# Confidence: MEDIUM (well-known survey; exact current figures not verified
# here, and self-reported trust may not equal behavioural trust).
TRUST_BY_CONTEXT = {
    "high-trust (Nordic-like)":      0.68,
    "medium-trust (W. Europe-like)": 0.35,
    "medium-low (S. Europe/E. Asia-like)": 0.22,
    "low-trust (scarcity-scarred)":  0.12,
}

# ---------------------------------------------------------------------------
# 3. SOCIAL NETWORK STRUCTURE
# ---------------------------------------------------------------------------
# Dunbar's number: stable social relationships cluster around ~150, with an
# inner layer of ~5 close ties and ~15 close friends (Dunbar 1992 and later
# work). Real social networks are heavy-tailed (a few highly-connected
# individuals), consistent with small-world / scale-free hybrid structure
# (Watts & Strogatz 1998; Barabási & Albert 1999).
# Confidence: HIGH for the existence and rough shape; MEDIUM for using it to
# parametrise a synthetic graph at this scale.
NETWORK_MEAN_DEGREE = 8         # close, trust-relevant ties (not all 150)
NETWORK_REWIRE_PROB = 0.08      # small-world rewiring probability
NETWORK_HUB_FRACTION = 0.03     # share of nodes acting as high-degree hubs

# ---------------------------------------------------------------------------
# 4. CIVIC DISPOSITION / PARTICIPATION HETEROGENEITY
# ---------------------------------------------------------------------------
# Real democratic participation is heavy-tailed: most people vote occasionally
# or not at all in low-salience contests, a minority participate in almost
# everything (school boards, local committees, unions). This mirrors
# established findings on the skew of civic participation (e.g. Verba, Schlozman
# & Brady's account of unequal participation in "Voice and Equality").
# Confidence: MEDIUM (the skew is well documented; the specific numbers below
# are calibrated to reproduce realistic turnout ranges rather than measured
# directly).
CIVIC_DISPOSITION_ALPHA = 2.2   # beta-distribution shape (right-skewed)
CIVIC_DISPOSITION_BETA = 5.0

# ---------------------------------------------------------------------------
# 5. LABOUR, VIOLENCE, ECOLOGY — reused from the original package
# ---------------------------------------------------------------------------
# These duplicate PARAMETERS.md entries rather than re-deriving them, so that
# the integrated model and the point-study scripts share one source of truth.
LABOUR_REQUIREMENT_H_PER_CAP_YR = 429       # feasible-automation estimate
LABOUR_REQUIREMENT_EDUCATED_H_PER_CAP_YR = 290
VIOLENCE_BASE_PER_100K_YR = 420
INCARCERATION_BENCHMARKS = {"USA": 630, "UK": 135, "Norway": 55, "Japan": 35}
HOARD_FACTOR_ZERO_TRUST = 2.5               # v03 bistability driver
EMPLOYMENT_HOURS_PER_CAP_YR_CURRENT = 875

# ---------------------------------------------------------------------------
# Sampling functions
# ---------------------------------------------------------------------------

def sample_capacity(n, rng):
    """Heterogeneous 'capacity to engage' trait: lognormal body, Pareto tail."""
    body = rng.lognormal(mean=0.0, sigma=WEALTH_LOGNORMAL_SIGMA, size=n)
    body = body / np.median(body)  # normalise median to 1.0
    tail_mask = rng.random(n) < (1 - WEALTH_PARETO_THRESHOLD)
    tail_vals = (rng.pareto(WEALTH_PARETO_ALPHA, size=tail_mask.sum()) + 1)
    body[tail_mask] = np.maximum(body[tail_mask], tail_vals)
    return np.clip(body, 0.15, None)

def sample_trust(n, rng, context="medium-trust (W. Europe-like)"):
    base = TRUST_BY_CONTEXT[context]
    # individual trust as a beta distribution centred on the context mean
    conc = 6.0  # concentration; higher = tighter around the mean
    a = base*conc; b = (1-base)*conc
    return rng.beta(max(a, 0.3), max(b, 0.3), size=n)

def sample_civic_disposition(n, rng):
    return rng.beta(CIVIC_DISPOSITION_ALPHA, CIVIC_DISPOSITION_BETA, size=n)

def sample_eccentricity(n, rng, share=0.10):
    """Binary-ish trait: most agents conventional, a documented minority
    (Section IV modelling used 10%) with unconventional preferences."""
    return (rng.random(n) < share).astype(float)

def build_small_world_network(n, rng, mean_degree=NETWORK_MEAN_DEGREE,
                               rewire_p=NETWORK_REWIRE_PROB):
    """Holme-Kim power-law-cluster graph: combines the local clustering real
    social networks show (friends-of-friends are often friends) WITH the
    heavy-tailed degree distribution real social networks also show (a few
    highly-connected people). Plain Watts-Strogatz gives clustering but NO
    tail (every node ends up with nearly identical degree, which is wrong);
    plain Barabasi-Albert gives the tail but no clustering. Holme-Kim gives
    both, and is a standard choice in the network-science literature for
    exactly this reason (Holme & Kim, Phys. Rev. E 65, 2002)."""
    import networkx as nx
    m = max(2, mean_degree // 2)
    g = nx.powerlaw_cluster_graph(n, m, rewire_p, seed=int(rng.integers(0, 1e9)))
    return nx.to_scipy_sparse_array(g, format="csr", dtype=np.float32)


def build_two_community_network(n1, n2, rng, mean_degree=NETWORK_MEAN_DEGREE,
                                 rewire_p=NETWORK_REWIRE_PROB, n_cross_ties=0):
    """Two separate Holme-Kim communities (e.g. a high-trust origin region and
    a low-trust destination region), stitched together by a controllable
    number of long-range cross ties — the network-science representation of
    a diaspora relationship. n_cross_ties=0 gives two fully disconnected
    communities; increasing it tests whether a handful of long-range ties
    measurably speeds trust diffusion into the low-trust community, which is
    a direct test of the essay's claim (Section XVII/XIX) that diaspora
    relationships carry reliability's reputation faster than infrastructure."""
    import networkx as nx
    m1 = max(2, mean_degree // 2)
    g1 = nx.powerlaw_cluster_graph(n1, m1, rewire_p, seed=int(rng.integers(0, 1e9)))
    g2 = nx.powerlaw_cluster_graph(n2, m1, rewire_p, seed=int(rng.integers(0, 1e9)))
    g2 = nx.relabel_nodes(g2, {i: i + n1 for i in g2.nodes})
    g = nx.union(g1, g2)
    if n_cross_ties > 0:
        src = rng.choice(n1, size=n_cross_ties, replace=False)
        dst = rng.choice(n2, size=n_cross_ties, replace=False) + n1
        g.add_edges_from(zip(src, dst))
    return nx.to_scipy_sparse_array(g, format="csr", dtype=np.float32)

if __name__ == "__main__":
    rng = np.random.default_rng(RNG_SEED_DEFAULT)
    n = 20000
    cap = sample_capacity(n, rng)
    trust = sample_trust(n, rng)
    civic = sample_civic_disposition(n, rng)
    ecc = sample_eccentricity(n, rng)

    print("="*78)
    print("CALIBRATION SANITY CHECK")
    print("="*78)
    print(f"capacity   : median {np.median(cap):.2f} | top 1% mean {cap[cap>np.percentile(cap,99)].mean():.2f} "
          f"| gini {(np.abs(cap[:,None]-cap[None,:1000]).mean())/(2*cap.mean()):.3f} (subsample)")
    print(f"trust      : mean {trust.mean():.2f} | std {trust.std():.2f}")
    print(f"civic disp.: mean {civic.mean():.2f} | share > 0.5: {(civic>0.5).mean():.1%}")
    print(f"eccentric  : share {ecc.mean():.1%}")
    net = build_small_world_network(2000, rng)
    degs = np.asarray(net.sum(axis=1)).flatten()
    print(f"network    : n=2000 sample | mean degree {degs.mean():.1f} | "
          f"max degree {degs.max():.0f} (hub check)")
