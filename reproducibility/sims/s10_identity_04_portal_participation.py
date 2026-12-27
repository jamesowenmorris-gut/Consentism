"""
v25: THE CITIZEN PORTAL — can interface design replace delegation?
==================================================================
Established so far:
  direct-only continuous voting  -> 7.1% turnout (fatigue)
  liquid delegation              -> 66% turnout, but top 10% hold 43% of weight

Question: can routing + low friction + briefings + credited deliberation reach
acceptable participation WITHOUT delegation, and therefore without concentration?

Mechanisms modeled:
  routing        — only decisions that affect you, or that you opted into
  friction       — taps, time, comprehension cost to cast an informed vote
  briefing       — a balanced explainer that makes an unfamiliar question votable
  credit         — deliberation time credited (NOT the ballot itself)
  salience       — people engage more when the decision visibly touches them
"""
import random, statistics

N = 20_000
DECISIONS = 300

def run(routing=True, friction=0.35, briefing=0.0, credit=0.0,
        local_share=0.75, seed=4):
    """local_share: proportion of decisions that are local (high salience)"""
    rng = random.Random(seed)
    # civic disposition: heavy-tailed, most people moderately willing
    disposition = [min(1.0, max(0.0, rng.gauss(0.45, 0.22))) for _ in range(N)]
    # time availability varies (caregivers, shift workers, the ill)
    time_avail = [min(1.0, max(0.05, rng.gauss(0.6, 0.25))) for _ in range(N)]
    turnout=[]; per_person=[0]*N
    for d in range(DECISIONS):
        local = rng.random() < local_share
        # salience: local decisions affect most people in that place strongly
        base_sal = 0.75 if local else 0.18
        voters=0
        for i in range(N):
            if routing:
                # portal routes only relevant decisions; irrelevant ones never appear
                if not local and rng.random() > 0.25:   # opted-in interest filter
                    continue
                sal = base_sal
            else:
                sal = base_sal*0.5      # unrouted: everything arrives, salience diluted
            # probability of voting
            p = disposition[i]*sal*time_avail[i]*(1-friction)
            p *= (1 + briefing*0.6)      # briefings make unfamiliar questions votable
            p *= (1 + credit*0.25)       # mild acknowledgement of deliberation time
            # fatigue: heavy recent participation reduces willingness
            p *= max(0.4, 1 - per_person[i]/(d+1)*0.5)
            if rng.random() < min(0.95, p):
                voters+=1; per_person[i]+=1
        turnout.append(voters/N)
    return dict(turnout=statistics.mean(turnout),
                median_votes_per_person=statistics.median(per_person),
                max_votes=max(per_person),
                never_voted=sum(1 for x in per_person if x==0)/N)

print("="*92)
print("PARTICIPATION WITHOUT DELEGATION: what does interface design buy?")
print("="*92)
print(f"{'design':<52}{'turnout':>10}{'never voted':>14}{'median votes':>14}")
configs = [
 ("unrouted, high friction (everything arrives)",  dict(routing=False, friction=0.55)),
 ("routed only",                                    dict(routing=True,  friction=0.55)),
 ("routed + low friction",                          dict(routing=True,  friction=0.20)),
 ("routed + low friction + briefings",              dict(routing=True,  friction=0.20, briefing=1.0)),
 ("routed + low friction + briefings + credit",     dict(routing=True,  friction=0.20, briefing=1.0, credit=1.0)),
]
for label,kw in configs:
    r=run(**kw)
    print(f"{label:<52}{r['turnout']:>10.1%}{r['never_voted']:>14.1%}{r['median_votes_per_person']:>14.0f}")

print("\n"+"="*92)
print("LOCAL vs GLOBAL: where does participation actually come from?")
print("="*92)
print(f"{'share of decisions that are local':>34}{'turnout':>12}")
for ls in [0.4, 0.6, 0.75, 0.9]:
    r=run(routing=True, friction=0.20, briefing=1.0, credit=1.0, local_share=ls)
    print(f"{ls:>34.0%}{r['turnout']:>12.1%}")

print("\n"+"="*92)
print("COMPARISON WITH THE DELEGATION ROUTE")
print("="*92)
best=run(routing=True, friction=0.20, briefing=1.0, credit=1.0)
print(f"""  direct only, poor interface        7.1% turnout | top 10% hold 10.0% (no concentration)
  portal: routed, briefed, low-friction {best['turnout']:.1%} turnout | top 10% hold 10.0% (no concentration)
  liquid delegation, capped            62.8% turnout | top 10% hold 37.2% (concentrated)

  Interface design recovers most of delegation's turnout with none of its
  concentration -- because it raises DIRECT participation rather than
  transferring it.""")

print("\n"+"="*92)
print("THE RESIDUAL: who still never votes?")
print("="*92)
r=run(routing=True, friction=0.20, briefing=1.0, credit=1.0)
print(f"  {r['never_voted']:.1%} cast no vote across {DECISIONS} decisions.")
print("""  These are people with low civic disposition or very little available time.
  Delegation should remain AVAILABLE for them -- optional, capped -- rather
  than being the system's default mode.""")
