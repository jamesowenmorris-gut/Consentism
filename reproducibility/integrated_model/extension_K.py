"""
extension_K.py — does bicameral sortition survive coalitions of three or more?
==================================================================================
Section XVI validated bicameral sortition (a proportional panel plus an
equal-per-community panel, both required to agree) against exactly two
communities of unequal size, finding it balanced where aggregate voting was
tyrannical and double majority was gridlocked. That test structurally cannot
reveal a failure mode that only exists with three or more parties: the equal
panel gives each community one vote regardless of size, which protects a
small population against a large ONE -- but says nothing about whether two
communities can simply outvote a third 2-to-1 in that same chamber,
independent of anyone's population. Coalition formation does not exist as a
possibility in a two-party dispute. It is close to the default condition in
a three-or-more-party one.

L1: does bicameral sortition still protect a minority community when two
    OTHER communities benefit from the same measure and can vote together?
L2: does the coalition's effectiveness depend on the size of its members,
    or purely on the NUMBER of communities allied?
L3: does scoping disputes to only the genuinely affected parties (the
    subsidiarity principle Section IV already states) resolve this, or
    does it only remain a problem for disputes that are irreducibly
    multilateral -- a shared resource among three or more neighbours that
    cannot be narrowed to a bilateral question?
"""
import numpy as np
import time

TRIALS = 3000


def dispute(mechanism, populations, benefit_communities, cost_communities,
           seed=1, panel_size_per_community=40, benefit_mean=1.0, cost_mean=1.0):
    """populations: list of community sizes.
    benefit_communities / cost_communities: indices into populations that
    gain or lose from the measure in question (a shared-resource dispute
    naturally splits communities into beneficiaries and cost-bearers).
    Returns: fraction of trials the measure passes, and fraction of trials
    each COST-BEARING community's preference (usually opposition) prevails."""
    rng = np.random.default_rng(seed)
    n_comm = len(populations)
    passed = 0
    cost_community_wins = np.zeros(len(cost_communities))

    for t in range(TRIALS):
        benefit = rng.normal(benefit_mean, 0.5)
        cost = rng.normal(cost_mean, 0.5)
        p_support = np.zeros(n_comm)
        for i in range(n_comm):
            if i in benefit_communities:
                p_support[i] = np.clip(0.5 + 0.35 * max(-1, min(1, benefit)), 0.05, 0.97)
            elif i in cost_communities:
                p_support[i] = np.clip(0.5 - 0.35 * max(-1, min(1, cost)), 0.03, 0.95)
            else:
                p_support[i] = 0.5

        if mechanism == "aggregate":
            total_support = sum(populations[i] * p_support[i] for i in range(n_comm))
            total_pop = sum(populations)
            measure_passes = total_support > total_pop / 2

        elif mechanism == "double_majority":
            measure_passes = all(p_support[i] > 0.5 for i in range(n_comm))

        elif mechanism == "bicameral_sortition":
            prop_panel = int(panel_size_per_community * n_comm)
            weights = np.array(populations) / sum(populations)
            comm_draw = rng.choice(n_comm, size=prop_panel, p=weights)
            yes_prop = sum(1 for c in comm_draw if rng.random() < p_support[c])
            prop_pass = yes_prop > prop_panel / 2

            yes_equal = 0
            for i in range(n_comm):
                yes_equal += sum(1 for _ in range(panel_size_per_community) if rng.random() < p_support[i])
            equal_pass = yes_equal > (panel_size_per_community * n_comm) / 2

            measure_passes = prop_pass and equal_pass

        if measure_passes:
            passed += 1
        for k, ci in enumerate(cost_communities):
            cost_prefers_no = p_support[ci] < 0.5
            if (cost_prefers_no and not measure_passes) or (not cost_prefers_no and measure_passes):
                cost_community_wins[k] += 1

    return passed / TRIALS, cost_community_wins / TRIALS


if __name__ == "__main__":
    print("="*94)
    print("VALIDATION — reproducing Section XVI's original two-community result")
    print("="*94)
    print("""
  Community 0 (population 500) bears cost; community 1 (population 10,000)
  benefits. This should reproduce the original findings closely: aggregate
  near-total tyranny of the large community, double majority near-total
  protection with heavy gridlock, bicameral sortition roughly balanced.
""")
    pops = [500, 10000]
    for mech in ["aggregate", "double_majority", "bicameral_sortition"]:
        pass_rate, small_wins = dispute(mech, pops, benefit_communities=[1], cost_communities=[0], seed=5)
        print(f"  {mech:<22} measure passes {pass_rate:>6.1%}  |  small community's preference prevails {small_wins[0]:>6.1%}")

    print("\n"+"="*94)
    print("L1 — DOES BICAMERAL SORTITION HOLD WHEN TWO COMMUNITIES FORM A COALITION?")
    print("="*94)
    print("""
  Three communities of EQUAL population. Community 0 bears the cost;
  communities 1 and 2 both benefit and can vote together. This is the
  simplest possible coalition case -- no size advantage, purely numbers.
""")
    pops3 = [3000, 3000, 3000]
    print(f"\n  {'mechanism':<22}{'measure passes':>18}{'community 0 prevails':>24}")
    for mech in ["aggregate", "double_majority", "bicameral_sortition"]:
        pass_rate, wins = dispute(mech, pops3, benefit_communities=[1, 2], cost_communities=[0], seed=6)
        print(f"  {mech:<22}{pass_rate:>18.1%}{wins[0]:>24.1%}")
    print("""
  Reading: with two communities, bicameral sortition balanced the outcome
  by giving the equal panel one vote per community regardless of population
  -- there was only ever one other community to weigh against. With three,
  a coalition of two communities also holds a majority of the EQUAL panel's
  votes, independent of anyone's population, which is a failure mode two
  communities cannot produce even in principle.""")

    print("\n"+"="*94)
    print("L2 — DOES THE COALITION'S EFFECTIVENESS DEPEND ON SIZE, OR PURELY ON NUMBERS?")
    print("="*94)
    print(f"\n  {'configuration':<46}{'community 0 prevails (bicameral)':>34}")
    configs = [
        ("0 small, coalition of 2 small", [500, 500, 500], [1, 2], [0]),
        ("0 small, coalition of 2 large", [500, 10000, 10000], [1, 2], [0]),
        ("0 large, coalition of 2 small", [10000, 500, 500], [1, 2], [0]),
        ("0 large, coalition of 2 large", [10000, 10000, 10000], [1, 2], [0]),
        ("four communities, 3-vs-1 coalition", [3000, 3000, 3000, 3000], [1, 2, 3], [0]),
        ("five communities, 4-vs-1 coalition", [3000, 3000, 3000, 3000, 3000], [1, 2, 3, 4], [0]),
    ]
    for lab, pops_c, benefit, cost in configs:
        _, wins = dispute("bicameral_sortition", pops_c, benefit, cost, seed=7)
        print(f"  {lab:<46}{wins[0]:>34.1%}")
    print("""
  Reading: if community 0's prevail-rate stays low regardless of whether
  the coalition members are individually small or large, that confirms the
  vulnerability is about the NUMBER of communities allied against it in the
  equal panel, not about population size at all -- a structurally different
  failure from the one bicameral sortition was originally built to solve,
  which was entirely about population size.""")

    print("\n"+"="*94)
    print("L3 — DOES SCOPING TO ONLY GENUINELY AFFECTED PARTIES RESOLVE IT?")
    print("="*94)
    print("""
  Section IV's subsidiarity principle already scopes electorates to those
  actually affected. If a dispute genuinely only involves communities 0 and
  1 (community 2 has no stake and is correctly excluded from the panel),
  the coalition problem cannot arise by construction. The residual question
  is only for disputes that are IRREDUCIBLY multilateral -- a resource
  genuinely shared by three or more neighbours, where subsidiarity cannot
  narrow the affected parties down to two.
""")
    pass_bilateral, wins_bilateral = dispute("bicameral_sortition", [3000, 3000], [1], [0], seed=8)
    pass_multi, wins_multi = dispute("bicameral_sortition", [3000, 3000, 3000], [1, 2], [0], seed=8)
    print(f"  properly scoped to 2 genuinely affected parties: community 0 prevails {wins_bilateral[0]:.1%}")
    print(f"  irreducibly multilateral (3 genuinely affected):  community 0 prevails {wins_multi[0]:.1%}")
    print("""
  Reading: subsidiarity resolves the coalition problem wherever it can
  actually narrow a dispute to two parties, which is most disputes -- most
  boundary and resource questions are genuinely bilateral. It does nothing
  for the residual category of disputes that are irreducibly multilateral,
  which is precisely where this vulnerability lives, and which Section XVI
  did not distinguish from the bilateral case it actually tested.""")
