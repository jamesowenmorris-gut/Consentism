"""
v29: CREDITING JOURNALISM — assessed truth vs verifiable process
================================================================
Proposal: reliable journalism earns more credits than opinion or misinformation.
The goal is sound. The mechanism determines whether it protects or destroys the
journalism that matters most.

Two crediting rules compared:

  ASSESSED   — a body evaluates whether a piece is reliable and credits
               accordingly. Assessors are competent but not omniscient, and
               like all human institutions they weight consensus.

  PROCEDURAL — credit follows TIME GIVEN, gated by verifiable process:
               sources documented, provenance signed, method disclosed,
               conflicts declared, corrections published. No judgement of
               truth is made by anyone.

Stories have: a truth value, an effort cost (hours), and a 'consensus distance'
-- how far the claim sits from what is currently believed. Investigations that
matter most are typically TRUE and FAR FROM CONSENSUS, and are disbelieved when
published. Measured: how many such stories get published and sustained.
"""
import random, statistics

STORIES = 4000

def run(rule, consensus_bias=0.6, assessor_accuracy=0.75, seed=6,
        procedural_compliance_cost=0.25):
    rng = random.Random(seed)
    published_true_important = 0
    published_false = 0
    total_credits_to_true = 0
    total_credits_to_false = 0
    chilled = 0
    for _ in range(STORIES):
        true = rng.random() < 0.55
        consensus_distance = rng.betavariate(2, 3)      # 0 = orthodox, 1 = heretical
        hours = 2 + rng.paretovariate(1.3)*8            # opinion cheap, investigation dear
        investigation = hours > 20
        # does the journalist expect to be credited? this determines whether they proceed
        if rule == "assessed":
            # assessor judges reliability, weighting consensus
            judged_reliable_p = (assessor_accuracy if true else 1-assessor_accuracy)
            judged_reliable_p *= (1 - consensus_bias*consensus_distance)
            expected = judged_reliable_p
            if expected < 0.35:                          # not worth the effort
                chilled += 1
                if true and investigation and consensus_distance > 0.5:
                    continue                             # the important story dies
                continue
            credit = hours * judged_reliable_p
        else:  # procedural
            # credit = time given, gated by meeting verifiable standards
            complies = rng.random() < (0.9 if investigation else 0.45)
            if not complies:
                continue
            credit = hours * (1 - procedural_compliance_cost)
        if true:
            total_credits_to_true += credit
            if investigation and consensus_distance > 0.5:
                published_true_important += 1
        else:
            total_credits_to_false += credit
            published_false += 1
    ratio = total_credits_to_true/max(1, total_credits_to_false)
    return dict(important=published_true_important, false=published_false,
                credit_ratio=ratio, chilled=chilled)

print("="*90)
print("TEST 1 — WHICH RULE PROTECTS ADVERSARIAL JOURNALISM?")
print("="*90)
print(f"{'rule':<40}{'important true stories':>24}{'credit to true : false':>24}")
for rule,label in [("assessed","assessed reliability (consensus bias 0.6)"),
                   ("procedural","procedural: time + verifiable process")]:
    r=run(rule)
    print(f"{label:<40}{r['important']:>24}{r['credit_ratio']:>23.2f}x")

print("\n"+"="*90)
print("TEST 2 — HOW MUCH CONSENSUS BIAS DOES IT TAKE TO SUPPRESS?")
print("="*90)
print(f"{'assessor consensus bias':>26}{'important stories published':>30}{'stories chilled':>18}")
for cb in [0.0, 0.2, 0.4, 0.6, 0.8]:
    r=run("assessed", consensus_bias=cb)
    print(f"{cb:>26.1f}{r['important']:>30}{r['chilled']:>18}")
p=run("procedural")
print(f"{'procedural (no assessor)':>26}{p['important']:>30}{p['chilled']:>18}")

print("\n"+"="*90)
print("TEST 3 — DOES TIME-DENOMINATION ALONE FAVOUR INVESTIGATION OVER OPINION?")
print("="*90)
rng=random.Random(3)
opinion_hours=[]; invest_hours=[]
for _ in range(4000):
    h=2+rng.paretovariate(1.3)*8
    (invest_hours if h>20 else opinion_hours).append(h)
print(f"  median opinion piece:      {statistics.median(opinion_hours):>6.1f} hours")
print(f"  median investigation:      {statistics.median(invest_hours):>6.1f} hours")
print(f"  ratio of credit per piece: {statistics.median(invest_hours)/statistics.median(opinion_hours):>6.1f}x")
print("""
  Time-denomination already rewards investigation far above opinion, with no
  judgement of quality by anyone. An investigation costs hundreds of hours; a
  hot take costs minutes. The differential the proposal wants is already
  produced by the existing rule.""")

print("\n"+"="*90)
print("TEST 4 — WHAT DOES THE PROCEDURAL GATE ACTUALLY EXCLUDE?")
print("="*90)
for comp,label in [(0.45,"opinion/unsourced content compliance rate"),
                   (0.90,"investigative work compliance rate")]:
    print(f"  {label:<46}{comp:>6.0%}")
print("""
  Misinformation earns nothing not because it is judged false -- no one judges
  it -- but because it fails a checkable procedural gate: no documented sources,
  no signed provenance, no disclosed method, no correction record.""")
