"""
v33: NON-RETALIATORY DEFENCE — does it survive sustained attack?
================================================================
The architecture permits defence that stops harm and forbids retaliation, on
the same principle that permits restraint and forbids punishment (Section VII).
Automated systems may engage objects; no machine may select a human target,
because machine verdicts on persons are prohibited everywhere in this design.

The obvious objection is attrition: with no counter-cost, an adversary may
attack indefinitely. Tested here against three defensive postures.

  interception  — block incoming munitions (cost per interception matters:
                  the real-world problem is a cheap rocket versus an expensive
                  interceptor)
  dispersal     — federated, redundant, hardened infrastructure so that strikes
                  accomplish little even when they land
  retaliation   — the excluded option, included as a benchmark

Also modelled: political cost to the aggressor, since attacks land on visibly
peaceful communities and are recorded. The 'attraction' wager applies to
adversary populations too.
"""
import random, statistics

MONTHS = 120

def war(posture, attack_rate=8, intercept_p=0.85, intercept_cost=3.0,
        attack_cost=1.0, dispersal=0.0, political_sensitivity=0.010,
        adversary_resources=1000.0, defender_budget=1000.0, seed=3):
    rng = random.Random(seed)
    casualties = 0.0; damage = 0.0; months_survived = 0
    adv = adversary_resources; dfd = defender_budget
    adv_legitimacy = 1.0
    for m in range(MONTHS):
        months_survived = m
        if adv <= 0 or adv_legitimacy <= 0.15:
            break                                   # aggressor stops
        if dfd <= 0:
            effect = attack_rate*(1-dispersal)      # defences exhausted, dispersal remains
            casualties += effect*2.0
            adv_legitimacy -= political_sensitivity*effect
            adv -= attack_rate*attack_cost
            continue
        n = attack_rate
        adv -= n*attack_cost
        if posture in ("interception", "both"):
            intercepted = sum(1 for _ in range(n) if rng.random() < intercept_p)
            dfd -= intercepted*intercept_cost
        else:
            intercepted = 0
        leaked = n - intercepted
        # dispersal reduces the damage of what lands
        effect = leaked*(1-dispersal)
        casualties += effect*2.0
        damage += effect
        # political cost to the aggressor accrues from visible harm to civilians
        adv_legitimacy -= political_sensitivity*effect
        if posture == "retaliation":
            # benchmark only: counter-strikes deplete the adversary faster
            adv -= n*2.5
            adv_legitimacy += 0.004*n       # retaliation restores their narrative
    return dict(casualties=casualties, months=months_survived,
                defender_budget_left=max(0,dfd), adversary_left=max(0,adv),
                legitimacy=max(0,adv_legitimacy))

print("="*92)
print("POSTURES UNDER SUSTAINED ATTACK (120 months maximum)")
print("="*92)
print(f"{'posture':<34}{'casualties':>13}{'months of attack':>19}{'aggressor legitimacy':>22}")
for posture,label,kw in [
    ("none","no defence at all",dict()),
    ("interception","interception only",dict()),
    ("dispersal","dispersal / redundancy only",dict(dispersal=0.75)),
    ("both","interception + dispersal",dict(dispersal=0.75)),
    ("retaliation","retaliation (excluded benchmark)",dict(dispersal=0.75)),
]:
    r=war(posture, **kw)
    print(f"{label:<34}{r['casualties']:>13.0f}{r['months']:>19}{r['legitimacy']:>22.2f}")

print("\n"+"="*92)
print("THE COST-EXCHANGE PROBLEM: interception must not be ruinous")
print("="*92)
print(f"{'interceptor : attack cost':>27}{'defender budget left':>23}{'casualties':>14}")
for ic in [0.5, 1.0, 3.0, 10.0, 30.0]:
    r=war("both", intercept_cost=ic, dispersal=0.75)
    print(f"{f'{ic:.0f} : 1':>27}{r['defender_budget_left']:>23.0f}{r['casualties']:>14.0f}")
print("""
  A defence that costs far more per engagement than the attack does is a
  defeat mechanism dressed as protection. Dispersal is cheap and permanent;
  interception is expensive and per-event. The architecture should lean on
  the former and treat the latter as the last layer, not the first.""")

print("\n"+"="*92)
print("DOES POLITICAL COST ACTUALLY STOP AGGRESSION?")
print("="*92)
print(f"{'aggressor sensitivity to legitimacy':>36}{'months of attack':>19}{'casualties':>14}")
for ps in [0.0, 0.005, 0.010, 0.025]:
    r=war("both", dispersal=0.75, political_sensitivity=ps)
    lab = "none (indifferent regime)" if ps==0 else f"{ps:.3f}"
    print(f"{lab:>36}{r['months']:>19}{r['casualties']:>14.0f}")
print("""
  Against a regime wholly indifferent to how its conduct looks, non-retaliatory
  defence does not end the attack. It limits the harm and outlasts it, or it
  does not -- which is the honest boundary of the commitment.""")

