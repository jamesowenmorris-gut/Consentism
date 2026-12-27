"""v27b: designating areas of outstanding beauty as commons rather than residence.
Removes the most-desired places from residential allocation; residents' demand
redistributes. Tests effect on waiting and unmet preference."""
import random, statistics
from collections import defaultdict
N=12000; PLACES=40; CYCLES=60

def run(protected_top=0, seed=5):
    rng=random.Random(seed)
    desir=sorted([rng.paretovariate(1.4) for _ in range(PLACES)],reverse=True)
    residential=[p for p in range(PLACES) if p>=protected_top]
    cap=[max(40,int(300/(1+0.06*i))) for i in range(PLACES)]
    hh=[]
    for i in range(N):
        prefs=sorted(residential, key=lambda p:-(desir[p]*rng.uniform(0.4,1.6)))[:6]
        hh.append(dict(prefs=prefs,placed=None,wait=0))
    occ=defaultdict(int); waiting=list(hh); waits=[]
    for c in range(CYCLES):
        for p in residential: occ[p]-=int(occ[p]*0.04)
        apps=defaultdict(list)
        for h in waiting:
            h['wait']+=1; apps[h['prefs'][0]].append(h)
        for p,a in apps.items():
            space=cap[p]-occ[p]
            if space<=0: continue
            for h in sorted(a,key=lambda x:-x['wait'])[:space]:
                h['placed']=p; occ[p]+=1; waits.append(h['wait'])
        waiting=[h for h in waiting if h['placed'] is None]
        for h in waiting:
            if h['wait']%6==0 and len(h['prefs'])>1: h['prefs']=h['prefs'][1:]
    never=sum(1 for h in hh if h['placed'] is None)/N
    # how much beauty is now commons rather than private?
    beauty_share=sum(desir[:protected_top])/sum(desir) if protected_top else 0
    return dict(wait=statistics.median(waits) if waits else 0, never=never,
                beauty=beauty_share)

print("="*84)
print("PROTECTING AREAS OF OUTSTANDING BEAUTY AS COMMONS")
print("="*84)
print(f"{'places protected':>18}{'median wait':>14}{'never placed':>15}{'beauty held in common':>24}")
for k in [0,2,4,6,8]:
    r=run(protected_top=k)
    print(f"{k:>18}{r['wait']:>14.0f}{r['never']:>15.1%}{r['beauty']:>24.1%}")
print("""
Protecting the most-desired places removes the sharpest contest from the
residential queue AND converts the scarcest positional good into a shared one:
nobody owns the coast, everybody may visit it.""")
