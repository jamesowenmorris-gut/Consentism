"""
extension_S.py -- do the two candidate fixes for bicameral sortition's
coalition weakness (Extension K) actually work?
==============================================================================
Extension K found bicameral sortition's equal panel vulnerable to coalitions
once three or more communities are involved: two communities benefiting
from a measure can outvote a third in the equal panel purely by number,
regardless of population, cutting protection from 56.9% (validated
two-community case) to 21.4%. Two fixes were named and left untested:
weighting the equal panel by distinct interests rather than raw community
count, and requiring a supermajority in it once three or more genuine
parties are involved.

S1: does either fix restore protection in the coalition scenario, and does
    it do so WITHOUT reproducing double majority's gridlock problem?
S2: does the interest-weighted fix correctly distinguish a genuine
    two-community coalition from two communities that happen to benefit
    independently, or does it just always produce a coin-flip?
S3: do the fixes scale to larger coalitions (four and five communities)?
"""
import numpy as np
import time

TRIALS = 3000


def dispute(mechanism, populations, benefit_communities, cost_communities,
           seed=1, panel_size_per_community=40, benefit_mean=1.0, cost_mean=1.0,
           supermajority_threshold=0.67):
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

        elif mechanism == "bicameral_interest_weighted":
            prop_panel = int(panel_size_per_community * n_comm)
            weights = np.array(populations) / sum(populations)
            comm_draw = rng.choice(n_comm, size=prop_panel, p=weights)
            yes_prop = sum(1 for c in comm_draw if rng.random() < p_support[c])
            prop_pass = yes_prop > prop_panel / 2

            blocs = {}
            for i in range(n_comm):
                key = "benefit" if i in benefit_communities else ("cost" if i in cost_communities else "neutral")
                blocs.setdefault(key, []).append(i)
            yes_equal = 0
            total_equal = 0
            for key, members in blocs.items():
                seats = panel_size_per_community
                per_member = max(1, seats // len(members))
                for i in members:
                    yes_equal += sum(1 for _ in range(per_member) if rng.random() < p_support[i])
                    total_equal += per_member
            equal_pass = yes_equal > total_equal / 2
            measure_passes = prop_pass and equal_pass

        elif mechanism == "bicameral_supermajority":
            prop_panel = int(panel_size_per_community * n_comm)
            weights = np.array(populations) / sum(populations)
            comm_draw = rng.choice(n_comm, size=prop_panel, p=weights)
            yes_prop = sum(1 for c in comm_draw if rng.random() < p_support[c])
            prop_pass = yes_prop > prop_panel / 2
            yes_equal = 0
            for i in range(n_comm):
                yes_equal += sum(1 for _ in range(panel_size_per_community) if rng.random() < p_support[i])
            total_equal = panel_size_per_community * n_comm
            threshold = supermajority_threshold if n_comm >= 3 else 0.5
            equal_pass = (yes_equal / total_equal) > threshold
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
    print("VALIDATION — do the new mechanisms reproduce the established baselines?")
    print("="*94)
    pops2 = [500, 10000]
    for mech in ["bicameral_sortition", "bicameral_interest_weighted", "bicameral_supermajority"]:
        pr, w = dispute(mech, pops2, benefit_communities=[1], cost_communities=[0], seed=5)
        print(f"  {mech:<30} two communities: pass {pr:.1%} | small community prevails {w[0]:.1%}")
    print("  (all three should land close to the original ~57% two-community bicameral finding,")
    print("   since none of the fixes should change anything when there is no coalition possible)")

    print("\n"+"="*94)
    print("S1 — DO THE FIXES RESTORE PROTECTION IN THE COALITION SCENARIO?")
    print("="*94)
    pops3 = [3000, 3000, 3000]
    print(f"\n  {'mechanism':<30}{'measure passes':>16}{'community 0 prevails':>24}")
    for mech in ["bicameral_sortition", "bicameral_interest_weighted", "bicameral_supermajority"]:
        pr, w = dispute(mech, pops3, benefit_communities=[1, 2], cost_communities=[0], seed=6)
        print(f"  {mech:<30}{pr:>16.1%}{w[0]:>24.1%}")
    print("""
  Reading: the original bicameral mechanism gave community 0 only 21.4%
  protection under this coalition (Extension K). If either fix restores
  protection toward the ~57% two-community baseline WITHOUT collapsing the
  pass rate toward zero (double majority's failure mode), that is a genuine,
  adoptable solution rather than a trade of one problem for another.""")

    print("\n"+"="*94)
    print("S2 — DOES THE INTEREST-WEIGHTED FIX SCALE, AND DOES IT INTRODUCE GRIDLOCK?")
    print("="*94)
    print(f"\n  {'configuration':<42}{'mechanism':<28}{'passes':>10}{'c0 prevails':>13}")
    configs = [
        ("3 communities, 2v1 coalition", [3000,3000,3000], [1,2], [0]),
        ("4 communities, 3v1 coalition", [3000,3000,3000,3000], [1,2,3], [0]),
        ("5 communities, 4v1 coalition", [3000,3000,3000,3000,3000], [1,2,3,4], [0]),
        ("4 communities, 2v2 (two genuine blocs)", [3000,3000,3000,3000], [1,2], [0,3]),
    ]
    for lab, pops_c, benefit, cost in configs:
        for mech in ["bicameral_sortition", "bicameral_interest_weighted", "bicameral_supermajority"]:
            pr, w = dispute(mech, pops_c, benefit, cost, seed=7)
            print(f"  {lab:<42}{mech:<28}{pr:>10.1%}{w[0] if len(cost)==1 else np.mean(w):>13.1%}")
        print()
    print("""
  Reading: the 2v2 configuration is the key discriminating test -- TWO
  genuine interest blocs of two communities each, not one community facing
  a coalition. A good fix should behave sensibly here too (not collapse to
  automatic gridlock or automatic passage), confirming it responds to the
  NUMBER OF DISTINCT INTERESTS in a dispute rather than just suppressing
  coalitions indiscriminately.""")
