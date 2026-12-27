"""v26b: correlation attack done properly — fingerprint matching across compartments."""
import random, statistics

def attack(n=2000, events=25, batch=0, dummy=0.0, seed=3):
    """Each person leaves an activity fingerprint (set of coarsened timestamps)
    in two compartments. Adversary matches A-fingerprints to B-fingerprints by
    overlap. Measures correct-match rate."""
    rng=random.Random(seed); TIME=5000
    A={}; B={}
    for p in range(n):
        ts=[rng.randrange(TIME) for _ in range(events)]
        def coarsen(t): return (t//batch)*batch if batch else t
        A[p]=set(coarsen(t) for t in ts)
        # same person's activity in compartment B, slightly offset
        B[p]=set(coarsen(t+rng.randint(0,2)) for t in ts)
        if dummy:
            B[p] |= set(coarsen(rng.randrange(TIME)) for _ in range(int(events*dummy)))
    correct=0; tested=min(n,400)
    for p in range(tested):
        best=None; bestscore=-1
        for q in range(n):
            s=len(A[p]&B[q])
            if s>bestscore: bestscore=s; best=q
        if best==p: correct+=1
    return correct/tested

print("="*80)
print("COMPARTMENT SEPARATION vs PATTERN CORRELATION")
print("(adversary holds two compartments, matches activity fingerprints)")
print("="*80)
print(f"{'protection':<48}{'re-identification':>18}")
for lab,kw in [("none: real-time events, no cover traffic", dict(batch=0,dummy=0.0)),
               ("batching into 25-unit windows",            dict(batch=25,dummy=0.0)),
               ("batching into 100-unit windows",           dict(batch=100,dummy=0.0)),
               ("batching 100 + 100% dummy traffic",        dict(batch=100,dummy=1.0)),
               ("batching 250 + 200% dummy traffic",        dict(batch=250,dummy=2.0)),
               ("batching 500 + 300% dummy traffic",        dict(batch=500,dummy=3.0))]:
    print(f"{lab:<48}{attack(**kw):>18.1%}")
print("""
Content separation alone is not separation: activity patterns re-identify
people across compartments with high reliability. Mixing and cover traffic
are what make the compartments real -- and they cost latency and bandwidth,
which is the honest price of the privacy architecture.""")
