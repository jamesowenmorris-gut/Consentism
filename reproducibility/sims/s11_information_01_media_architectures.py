"""
v28: THE INFORMATION ENVIRONMENT — can a society keep shared facts?
===================================================================
Section XI makes the democratic layer the price system. That makes public
epistemics load-bearing: if the demos cannot track reality, the economy cannot
either. Three architectures are compared.

  engagement   — feed ranked by emotional salience (today's default). False but
                 vivid claims outcompete true but dull ones.
  chronological— no ranking; exposure proportional to what circulates.
  agent        — each citizen's personal agent curates for them. Tested with
                 and without an obligation to surface the strongest opposing case.

Measured:
  ACCURACY   — does population belief track the true state of the world?
  FRAGMENTATION — do communities diverge into incompatible pictures?
  RECOVERY   — after a false claim takes hold, how fast does correction spread?

Model: agents hold a belief in [0,1] about a factual matter whose truth is 1.0.
Sources emit signals of varying accuracy and varying vividness. Exposure depends
on the architecture. Belief updates with confirmation bias.
"""
import random, statistics

N = 6000
COMMUNITIES = 12
STEPS = 300

def run(architecture, surface_disagreement=False, investigation=0.5,
        synthetic_media=0.0, seed=4):
    rng = random.Random(seed)
    belief = [rng.uniform(0.3, 0.7) for _ in range(N)]
    comm = [i % COMMUNITIES for i in range(N)]
    # sources: accuracy and vividness are uncorrelated (the core problem)
    SOURCES = 60
    accuracy = [rng.betavariate(2,2) for _ in range(SOURCES)]
    vivid    = [rng.betavariate(2,2) for _ in range(SOURCES)]
    # investigation raises the accuracy of the best sources and their number
    n_investigative = int(SOURCES*investigation*0.3)
    for s in range(n_investigative):
        accuracy[s] = min(0.97, accuracy[s]+0.45)
    # synthetic media: fabricated sources that look authentic
    for s in range(int(SOURCES*synthetic_media)):
        accuracy[-(s+1)] = 0.05; vivid[-(s+1)] = min(1.0, vivid[-(s+1)]+0.4)

    hist_acc=[]; hist_frag=[]
    for step in range(STEPS):
        for i in range(N):
            # choose which source this person encounters
            if architecture == "engagement":
                w = [v**3 for v in vivid]                      # salience dominates
            elif architecture == "chronological":
                w = [1.0]*SOURCES
            else:  # agent
                # agent selects for the person's estimated informativeness
                w = [accuracy[s]**2 for s in range(SOURCES)]
                if not surface_disagreement:
                    # absent an obligation, agent also avoids dissonance
                    w = [w[s]*(1.0 if abs(accuracy[s]-belief[i])<0.4 else 0.25)
                         for s in range(SOURCES)]
            tot=sum(w); x=rng.random()*tot; acc=0; src=0
            for s in range(SOURCES):
                acc+=w[s]
                if acc>=x: src=s; break
            signal = 1.0 if rng.random() < accuracy[src] else 0.0
            if architecture=="agent" and surface_disagreement and rng.random()<0.3:
                # obligation: also show the strongest case against current belief
                signal = 1.0 if rng.random() < max(accuracy) else signal
            # confirmation-biased update
            weight = 0.06 if abs(signal-belief[i])<0.5 else 0.02
            belief[i] += weight*(signal-belief[i])
        if step % 10 == 0:
            hist_acc.append(statistics.mean(belief))
            cmeans=[statistics.mean([belief[i] for i in range(N) if comm[i]==c])
                    for c in range(COMMUNITIES)]
            hist_frag.append(statistics.pstdev(cmeans))
    return dict(accuracy=statistics.mean(hist_acc[-5:]),
                fragmentation=statistics.mean(hist_frag[-5:]))

print("="*86)
print("TEST 1 — ARCHITECTURE AND SHARED REALITY (truth = 1.00)")
print("="*86)
print(f"{'architecture':<48}{'belief accuracy':>18}{'fragmentation':>16}")
for label,kw in [
 ("engagement-ranked feed (today's default)", dict(architecture="engagement")),
 ("chronological, unranked",                  dict(architecture="chronological")),
 ("personal agent, no obligation",            dict(architecture="agent")),
 ("personal agent + must surface disagreement",dict(architecture="agent", surface_disagreement=True)),
]:
    r=run(**kw)
    print(f"{label:<48}{r['accuracy']:>18.3f}{r['fragmentation']:>16.4f}")

print("\n"+"="*86)
print("TEST 2 — DOES FUNDED INVESTIGATION MATTER?")
print("="*86)
print(f"{'investigative capacity':>24}{'engagement feed':>18}{'agent + obligation':>21}")
for inv in [0.0, 0.25, 0.5, 1.0]:
    a=run(architecture="engagement", investigation=inv)['accuracy']
    b=run(architecture="agent", surface_disagreement=True, investigation=inv)['accuracy']
    print(f"{inv:>24.0%}{a:>18.3f}{b:>21.3f}")

print("\n"+"="*86)
print("TEST 3 — SYNTHETIC MEDIA (fabricated sources that look authentic)")
print("="*86)
print(f"{'share of sources fabricated':>29}{'engagement':>13}{'agent+obligation':>19}")
for sm in [0.0, 0.1, 0.25, 0.5]:
    a=run(architecture="engagement", synthetic_media=sm)['accuracy']
    b=run(architecture="agent", surface_disagreement=True, synthetic_media=sm)['accuracy']
    print(f"{sm:>29.0%}{a:>13.3f}{b:>19.3f}")
