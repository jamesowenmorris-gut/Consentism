"""
extension_T.py -- does a sortition-rotated discipline role protect as well
as Extension J's lucky fixed-hub cohort, without needing to assume alignment?
==============================================================================
Extension J found that a small discipline cohort, PLACED AT HUB POSITIONS
and ASSUMED constitutionally aligned, suppressed an emerging radicalisation
acting minority from 4.1% to 0.1%. That result quietly relies on two
things holding simultaneously: the cohort occupies structural hub
positions (which maximises its damping effect on neighbours), AND those
particular hub-occupants happen to be reliably disciplined. Nothing in the
architecture guarantees the second given the first -- hub position is a
property of a social network, not of political alignment, and Extension E
already showed adversaries specifically want to control hub position for
exactly the opposite purpose. Extension R's R2 test found the working fix
for an analogous problem (founder opinion capture) was genuine sortition
-style redraw, disconnected from network degree entirely, not exploiting
degree. This asks whether the same principle rescues the radicalisation
defence: does a discipline ROLE, assigned to random citizens via sortition
and rotated periodically, protect as well as Extension J's cohort did --
without needing the lucky assumption that whoever is well-connected is
also trustworthy?

T1: does a sortition-rotated discipline role (random citizens, no hub
    requirement) match Extension J's fixed-hub-and-aligned result?
T2: what happens to the ORIGINAL fixed-hub defence if hub occupants are not
    reliably aligned -- i.e. what is the actual risk of relying on
    structural position rather than institutional rotation?
"""
import numpy as np
import networkx as nx
import time

ACTION_THRESHOLD = 0.70


def build_network(n, seed, m=4):
    return nx.barabasi_albert_graph(n, m, seed=seed)


def run_radicalisation_with_discipline(g_adj, degree, n, years, seed, persecution_severity,
                                       internal_diffusion, discipline_mode="none",
                                       discipline_size=50, discipline_strength=0.6,
                                       rotation_every=None, alignment_rate=1.0):
    rng = np.random.default_rng(seed)
    susceptibility = rng.beta(2, 5, n)
    sentiment = np.zeros(n)

    def draw_cohort(hub_based):
        if hub_based:
            hub_order = np.argsort(-degree)
            return hub_order[:discipline_size]
        else:
            return rng.choice(n, size=discipline_size, replace=False)

    if discipline_mode == "fixed_hub":
        cohort = draw_cohort(hub_based=True)
        aligned_mask = np.ones(discipline_size, dtype=bool)
    elif discipline_mode == "fixed_hub_unreliable":
        cohort = draw_cohort(hub_based=True)
        aligned_mask = rng.random(discipline_size) < alignment_rate
    elif discipline_mode == "sortition":
        cohort = draw_cohort(hub_based=False)
        aligned_mask = np.ones(discipline_size, dtype=bool)
    else:
        cohort = np.array([], dtype=int)
        aligned_mask = np.array([], dtype=bool)

    for y in range(years):
        if rotation_every and discipline_mode == "sortition" and y > 0 and y % rotation_every == 0:
            cohort = draw_cohort(hub_based=False)
            aligned_mask = np.ones(discipline_size, dtype=bool)

        push = susceptibility * persecution_severity * 0.12
        sentiment = np.clip(sentiment + push, 0, 1)

        neighbour_mean = g_adj.dot(sentiment) / degree
        if len(cohort) > 0:
            damp_source = np.zeros(n)
            aligned_cohort = cohort[aligned_mask]
            damp_source[aligned_cohort] = discipline_strength
            damp = g_adj.dot(damp_source) / degree
            diffusion_term = internal_diffusion * (neighbour_mean - sentiment) - damp * sentiment
        else:
            diffusion_term = internal_diffusion * (neighbour_mean - sentiment)
        sentiment = np.clip(sentiment + diffusion_term, 0, 1)
        if len(cohort) > 0:
            sentiment[cohort[aligned_mask]] = 0.01

    acting_share = (sentiment >= ACTION_THRESHOLD).mean()
    return sentiment.mean(), acting_share


if __name__ == "__main__":
    print("="*94)
    print("VALIDATION — reproducing Extension J's original findings")
    print("="*94)
    n = 6000
    g = build_network(n, seed=1)
    g_adj = nx.to_scipy_sparse_array(g, format="csr", dtype=np.float32)
    degree = np.asarray(g_adj.sum(axis=1)).flatten()
    degree[degree == 0] = 1

    def batch(mode, seeds=6, **kw):
        ms, ac = [], []
        for s in range(seeds):
            m_, a_ = run_radicalisation_with_discipline(g_adj, degree, n, years=25, seed=1000 + s,
                                                        persecution_severity=0.6, internal_diffusion=0.12,
                                                        discipline_mode=mode, **kw)
            ms.append(m_); ac.append(a_)
        return np.mean(ms), np.mean(ac)

    m_none, a_none = batch("none")
    m_hub, a_hub = batch("fixed_hub", discipline_size=50, discipline_strength=0.6)
    print(f"  no defence:                mean sentiment {m_none:.3f} | acting share {a_none:.2%}")
    print(f"  fixed-hub, aligned (Ext J): mean sentiment {m_hub:.3f} | acting share {a_hub:.2%}")
    print("  (should reproduce roughly 4% undefended vs ~0.1% fixed-hub-aligned from Extension J)")

    print("\n"+"="*94)
    print("T1 — DOES A SORTITION-ROTATED DISCIPLINE ROLE MATCH THE LUCKY FIXED-HUB RESULT?")
    print("="*94)
    print("""
  Testing a discipline ROLE assigned to random citizens (no hub requirement)
  via sortition, at the same cohort size and strength as Extension J's
  fixed-hub test, with and without periodic rotation.
""")
    print(f"  {'condition':<42}{'mean sentiment':>16}{'acting share':>15}")
    print(f"  {'no defence':<42}{m_none:>16.3f}{a_none:>15.2%}")
    print(f"  {'fixed-hub, assumed aligned (Ext. J)':<42}{m_hub:>16.3f}{a_hub:>15.2%}")
    m_s0, a_s0 = batch("sortition", discipline_size=50, discipline_strength=0.6, rotation_every=None)
    print(f"  {'sortition cohort, never rotates':<42}{m_s0:>16.3f}{a_s0:>15.2%}")
    m_s5, a_s5 = batch("sortition", discipline_size=50, discipline_strength=0.6, rotation_every=5)
    print(f"  {'sortition cohort, rotates every 5y':<42}{m_s5:>16.3f}{a_s5:>15.2%}")
    m_s2, a_s2 = batch("sortition", discipline_size=100, discipline_strength=0.6, rotation_every=5)
    print(f"  {'sortition cohort (2x size), rotates 5y':<42}{m_s2:>16.3f}{a_s2:>15.2%}")
    print("""
  Reading: if a sortition-drawn cohort of RANDOM citizens -- no hub
  position needed -- comes close to the fixed-hub result, that closes the
  founder's-shadow compound vulnerability's last open channel without
  requiring the lucky assumption that whoever is well-connected happens to
  be trustworthy. Random citizens have far lower degree than hub nodes, so
  their individual damping reach is smaller; the question is whether a
  correspondingly larger or rotating cohort compensates.""")

    print("\n"+"="*94)
    print("T2 — WHAT IS THE ACTUAL RISK OF RELYING ON HUB POSITION WITHOUT ROTATION?")
    print("="*94)
    print("""
  Testing Extension J's original defence under a more realistic assumption:
  hub occupants are not GUARANTEED aligned. Varying what fraction of the
  fixed hub cohort actually behaves as disciplined versus ordinary.
""")
    print(f"  {'fraction of hub cohort actually aligned':>42}{'mean sentiment':>16}{'acting share':>15}")
    for rate in [1.0, 0.8, 0.6, 0.4, 0.2]:
        m_, a_ = batch("fixed_hub_unreliable", discipline_size=50, discipline_strength=0.6, alignment_rate=rate)
        print(f"  {rate:>42.0%}{m_:>16.3f}{a_:>15.2%}")
    print("""
  Reading: this is the concrete cost of a defence that depends on WHO
  happens to occupy hub positions rather than on an institutional role the
  constitution actively assigns. If protection degrades sharply as
  alignment becomes less certain, that is the case for sortition-based
  rotation stated as a risk-avoidance argument, not only a "works equally
  well" argument -- fixed-hub defence is a bet on who a network happens to
  contain; sortition is not a bet at all.""")
