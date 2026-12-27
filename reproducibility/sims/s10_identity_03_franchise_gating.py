"""
v24: EPISTOCRACY TEST — does gating the franchise by competence improve decisions?
=================================================================================
Proposal: to vote on specialist global questions, a citizen must first pass
educational levels. Tested against the alternatives.

Two things are measured, because a franchise rule must satisfy both:
  ACCURACY  — does the electorate reach the better answer on factual questions?
  REPRESENTATION — whose interests are present in the electorate?

Condorcet's jury theorem: if each voter is better than chance and independent,
accuracy rises with electorate size. Gating raises individual competence but
shrinks the electorate AND biases its composition -- because educational
attainment correlates with prior schooling, language, class, caregiving burden,
disability, and remoteness. The tradeoff is quantifiable.

Question types:
  FACTUAL  — has a right answer (does this cap keep us within budget?)
  VALUES   — has no right answer (how much risk should we accept?)
  MIXED    — most real questions
"""
import random, statistics

N = 50_000
QUESTIONS = 400

SEGMENTS = {
    # name: (share, baseline competence, education access, interests differ?)
    "high prior schooling":   (0.30, 0.72, 0.95),
    "ordinary schooling":     (0.40, 0.60, 0.75),
    "interrupted schooling":  (0.15, 0.52, 0.45),
    "caregivers / time-poor": (0.10, 0.60, 0.30),
    "enclave arrivals":       (0.05, 0.50, 0.15),
}

def build(seed=3):
    rng=random.Random(seed); people=[]
    for name,(share,comp,access) in SEGMENTS.items():
        for _ in range(int(N*share)):
            people.append(dict(seg=name, comp=min(0.95,max(0.5,rng.gauss(comp,0.08))),
                               access=access, educated=False,
                               interest_axis=rng.gauss(0,1)))
    return people

def educate(people, rng, uptake=0.6):
    """voluntary engagement with the education system; access gates who can"""
    for p in people:
        if rng.random() < uptake*p['access']:
            p['educated']=True
            p['comp'] = min(0.97, p['comp']+0.18)

def vote_accuracy(voters, rng):
    """probability the majority reaches the correct answer (factual question)"""
    if not voters: return 0.5
    correct = sum(1 for v in voters if rng.random() < v['comp'])
    return 1.0 if correct > len(voters)/2 else 0.0

def representation(voters):
    """how closely the electorate's segment mix matches the population"""
    if not voters: return 0.0
    dev=0
    for name,(share,_,_) in SEGMENTS.items():
        got = sum(1 for v in voters if v['seg']==name)/len(voters)
        dev += abs(got-share)
    return 1-dev/2      # 1.0 = perfectly representative

def trial(rule, seed=3, gate_threshold=0.75, sortition_n=400):
    rng=random.Random(seed)
    people=build(seed); educate(people,rng)
    accs=[]; reps=[]
    for q in range(QUESTIONS):
        if rule=="universal":
            voters=[p for p in people if rng.random()<0.55]
        elif rule=="gated":
            voters=[p for p in people if p['educated'] and p['comp']>=gate_threshold
                    and rng.random()<0.75]
        elif rule=="briefed":     # everyone may vote; briefing offered, not required
            voters=[]
            for p in people:
                if rng.random()<0.55:
                    q2=dict(p)
                    if p['educated']: q2['comp']=min(0.97,p['comp']+0.06)
                    voters.append(q2)
        elif rule=="sortition":   # random mini-public, intensively briefed
            pool=rng.sample(people, sortition_n)
            voters=[dict(p, comp=min(0.97,p['comp']+0.22)) for p in pool]
        accs.append(vote_accuracy(voters,rng)); reps.append(representation(voters))
    return statistics.mean(accs), statistics.mean(reps), len(voters)

print("="*94)
print("FRANCHISE RULES: accuracy on factual questions vs representation")
print("="*94)
print(f"{'rule':<46}{'accuracy':>11}{'representation':>17}{'electorate':>13}")
for rule,label in [("universal","universal franchise (one person one vote)"),
                   ("gated","gated: must pass educational threshold"),
                   ("briefed","universal + optional briefing (no gate)"),
                   ("sortition","sortition mini-public, intensively briefed")]:
    a,r,n = trial(rule)
    print(f"{label:<46}{a:>11.1%}{r:>17.1%}{n:>13,}")

print("\n"+"="*94)
print("WHO IS EXCLUDED BY THE GATE?")
print("="*94)
rng=random.Random(3); people=build(3); educate(people,rng)
print(f"{'segment':<26}{'population share':>18}{'share of gated electorate':>27}")
gated=[p for p in people if p['educated'] and p['comp']>=0.75]
for name,(share,_,_) in SEGMENTS.items():
    got = sum(1 for v in gated if v['seg']==name)/max(1,len(gated))
    flag = "  <-- under-represented" if got < share*0.6 else ""
    print(f"{name:<26}{share:>18.0%}{got:>27.1%}{flag}")

print("\n"+"="*94)
print("SENSITIVITY: how high must the gate be before accuracy gains appear?")
print("="*94)
print(f"{'gate threshold':>16}{'accuracy':>11}{'representation':>17}{'electorate':>13}")
for th in [0.60, 0.70, 0.75, 0.85]:
    a,r,n=trial("gated", gate_threshold=th)
    print(f"{th:>16.2f}{a:>11.1%}{r:>17.1%}{n:>13,}")
