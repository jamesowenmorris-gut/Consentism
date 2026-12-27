"""
v32: INTER-COMMUNITY DISPUTES — does impact-radius voting protect small communities?
====================================================================================
Section IV scopes electorates by impact radius: those affected decide. This is
subsidiarity, and it conceals a defect. Where two communities of unequal size
share a watershed, a boundary, or an infrastructure, aggregate majority voting
means the larger community wins every contested question, in perpetuity.

Mechanisms compared:
  aggregate      — one person one vote across all affected communities
  double         — requires a majority WITHIN each affected community separately
                   (the Swiss cantonal / EU qualified-majority shape)
  sortition      — a randomly drawn panel, stratified equally by community
  consensus      — unanimity of communities required
  double+mitig   — double majority, but the question is 'under what conditions'
                   rather than yes/no, so blocking becomes negotiating

Measured:
  small-community win rate on questions where its interest opposes the larger
  decision rate (how often anything gets decided at all -- gridlock risk)
  aggregate welfare of outcomes
"""
import random, statistics

TRIALS = 4000

def dispute(mech, big=10000, small=500, mitigation_success=0.55, seed=1):
    rng = random.Random(seed)
    small_wins = 0; decided = 0; welfare = 0.0
    for t in range(TRIALS):
        # a proposal: benefits one community, costs the other, magnitudes vary
        benefit_big = rng.gauss(1.0, 0.6)
        cost_small = rng.gauss(1.0, 0.6)
        # true social value (per-capita weighted, the thing we'd like to track)
        value = benefit_big*big - cost_small*small
        # individual support probabilities
        p_big = 0.5 + 0.35*max(-1, min(1, benefit_big))
        p_small = 0.5 - 0.35*max(-1, min(1, cost_small))
        if mech == "aggregate":
            votes = big*p_big + small*p_small
            passed = votes > (big+small)/2
            blocked = False
        elif mech in ("double", "double+mitig"):
            if mech == "double+mitig" and p_small < 0.5:
                # mitigation: conditions negotiated, small community's cost reduced
                if rng.random() < mitigation_success:
                    p_small = min(0.9, p_small + 0.30)
                    cost_small *= 0.5
                    value = benefit_big*big - cost_small*small
            passed = (p_big > 0.5) and (p_small > 0.5)
            blocked = (p_big > 0.5) and (p_small <= 0.5)
        elif mech == "sortition":
            # panel drawn equally from both communities
            panel = 100
            yes = sum(1 for _ in range(panel//2) if rng.random() < p_big) + \
                  sum(1 for _ in range(panel//2) if rng.random() < p_small)
            passed = yes > panel/2
            blocked = False
        elif mech == "consensus":
            passed = (p_big > 0.5) and (p_small > 0.5)
            blocked = not passed
        if passed:
            decided += 1; welfare += value
        # 'small community wins' = outcome matches small community's interest
        small_prefers_no = cost_small > 0
        if (small_prefers_no and not passed) or (not small_prefers_no and passed):
            small_wins += 1
    return dict(small_win=small_wins/TRIALS, decided=decided/TRIALS,
                welfare=welfare/TRIALS)

print("="*88)
print("DISPUTE MECHANISMS: community of 10,000 vs community of 500")
print("="*88)
print(f"{'mechanism':<26}{'small community wins':>22}{'decisions made':>17}{'avg outcome value':>20}")
for m in ["aggregate","double","sortition","consensus","double+mitig"]:
    r = dispute(m)
    print(f"{m:<26}{r['small_win']:>22.1%}{r['decided']:>17.1%}{r['welfare']:>20.0f}")

print("\n"+"="*88)
print("SENSITIVITY TO SIZE ASYMMETRY (aggregate vs double majority)")
print("="*88)
print(f"{'population ratio':>18}{'aggregate: small wins':>24}{'double: small wins':>21}")
for s in [5000, 2000, 500, 100]:
    a = dispute("aggregate", small=s)['small_win']
    d = dispute("double", small=s)['small_win']
    print(f"{f'10000 : {s}':>18}{a:>24.1%}{d:>21.1%}")

print("\n"+"="*88)
print("GRIDLOCK: how much does mitigation framing recover?")
print("="*88)
print(f"{'mitigation success rate':>26}{'decisions made':>18}{'small community wins':>23}")
for ms in [0.0, 0.3, 0.55, 0.8]:
    r = dispute("double+mitig", mitigation_success=ms)
    print(f"{ms:>26.0%}{r['decided']:>18.1%}{r['small_win']:>23.1%}")
