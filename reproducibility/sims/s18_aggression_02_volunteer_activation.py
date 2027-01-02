"""
v34: VOLUNTEER CITIZEN DEFENCE — activation delay and mobilisation depth
========================================================================
Proposal: a volunteer force trained in defensive tactics, a minimal standing
drone capability expandable under threat, and activation only on a vote of the
affected communities.

Tested:
  1. How much does the activation vote cost in delay, and does it matter?
  2. What share of the population must be trained for the posture to hold?
  3. Does the defender's advantage (prepared ground, dispersal, local knowledge)
     compensate for refusing offensive capability?

Historical anchors: defenders in prepared positions have generally required
substantially smaller forces than attackers to hold ground; militia systems
(Switzerland, Finland) sustain large mobilisable reserves from small standing
cores; and Switzerland's doctrine explicitly forgoes offensive capability.
"""
import random, statistics

POP = 500_000

def campaign(volunteer_share=0.03, activation_delay_days=3, drone_core=0.2,
             surge_factor=5.0, defender_advantage=3.0, attacker_strength=8000,
             dispersal=0.7, months=36, seed=4, immediate_self_defence=True):
    rng = random.Random(seed)
    trained = POP*volunteer_share
    mobilised = 0.0
    drones = drone_core*1000
    casualties = 0.0; territory_lost = 0.0
    day = 0
    for m in range(months):
        for d in range(30):
            day += 1
            # activation: the vote completes after the delay
            if day == max(1, activation_delay_days):   # days count from 1, so a zero delay means day 1
                mobilised = trained
                drones = drone_core*1000*surge_factor
            # effective defence
            if day < activation_delay_days:
                # only immediate self-defence available: unorganised, local
                eff = (trained*0.15 if immediate_self_defence else 0.0)*defender_advantage
            else:
                eff = mobilised*defender_advantage + drones*2.0
            pressure = attacker_strength
            if eff >= pressure:
                # attack contained; attrition on the attacker only from failed assault
                attacker_strength -= attacker_strength*0.012
                casualties += 2.0*(1-dispersal)
            else:
                shortfall = (pressure-eff)/max(1,pressure)
                casualties += 40*shortfall*(1-dispersal)
                territory_lost += shortfall*0.4
                attacker_strength -= attacker_strength*0.004
            if attacker_strength < 500: break
        if attacker_strength < 500: break
    return dict(casualties=casualties, territory=min(100,territory_lost),
                days=day, attacker_left=max(0,attacker_strength))

print("="*90)
print("1. WHAT DOES THE ACTIVATION VOTE COST?")
print("="*90)
print(f"{'delay before mobilisation':>28}{'casualties':>14}{'territory lost %':>19}")
for dd in [0, 1, 3, 7, 14, 30]:
    r = campaign(activation_delay_days=dd)
    lab = "instant (no vote)" if dd==0 else f"{dd} days"
    print(f"{lab:>28}{r['casualties']:>14.0f}{r['territory']:>19.1f}")
print("""
  The vote is affordable if it is fast. A delay of a few days costs little
  because immediate self-defence is pre-authorised and dispersal absorbs the
  interval; a delay of weeks is a different matter.""")

print("\n"+"="*90)
print("2. WITHOUT PRE-AUTHORISED IMMEDIATE SELF-DEFENCE")
print("="*90)
for dd in [3, 7, 14]:
    a = campaign(activation_delay_days=dd)['casualties']
    b = campaign(activation_delay_days=dd, immediate_self_defence=False)['casualties']
    print(f"  {dd:>2}-day vote: with pre-authorisation {a:>7.0f} casualties | without {b:>7.0f}")
print("""  The distinction between reflex and campaign is doing real work: people
  under attack must not have to wait for an assembly to defend themselves.""")

print("\n"+"="*90)
print("3. HOW MANY VOLUNTEERS ARE NEEDED?")
print("="*90)
print(f"{'share of population trained':>29}{'casualties':>13}{'territory lost %':>19}")
for vs in [0.005, 0.01, 0.02, 0.03, 0.05, 0.08]:
    r = campaign(volunteer_share=vs)
    print(f"{vs:>29.1%}{r['casualties']:>13.0f}{r['territory']:>19.1f}")
print("""  (Swiss militia participation has historically run at a few percent of
  population under arms with far larger trained reserves.)""")

print("\n"+"="*90)
print("4. DOES DISPERSAL STILL CARRY THE LOAD?")
print("="*90)
print(f"{'dispersal / hardening':>25}{'casualties':>13}{'territory lost %':>19}")
for ds in [0.0, 0.4, 0.7, 0.9]:
    r = campaign(dispersal=ds)
    print(f"{ds:>25.0%}{r['casualties']:>13.0f}{r['territory']:>19.1f}")
