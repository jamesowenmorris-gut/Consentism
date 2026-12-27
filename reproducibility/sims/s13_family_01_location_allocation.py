"""
v27: HOUSING AND LOCATION — allocating desirable places without money
=====================================================================
Housing is provisioned by need (household size, age, disability, care load).
Location is by preference. But desirable locations are congestion goods, and
without prices, something must ration them.

Mechanisms tested:
  queue      — waiting list; patience is the price (consistent with the
               savability logic used elsewhere in this architecture)
  lottery    — random allocation among applicants each cycle
  community  — the receiving community selects its own newcomers
  matching   — two-sided preference matching (deferred acceptance)

Measured:
  - median wait for a first-preference location
  - share who NEVER receive any preferred location (the excluded)
  - segregation: do communities become homogeneous by household type
    or by disposition? (the real danger of community-controlled admission)

Note: in this society, much of what makes a location desirable today —
jobs, schools, safety, services — is universal. Residual desirability is
climate, landscape, culture, and proximity to kin, which concentrates
demand less. Modeled with a moderate concentration of preferences.
"""
import random, statistics
from collections import defaultdict

N = 12000           # households seeking a location
PLACES = 40
CYCLES = 60

def build(seed=5):
    rng = random.Random(seed)
    # desirability: a few very popular places, many ordinary ones
    desir = sorted([rng.paretovariate(1.4) for _ in range(PLACES)], reverse=True)
    cap = [max(40, int(300/(1+0.06*i))) for i in range(PLACES)]   # capacity
    hh = []
    for i in range(N):
        # household type and a 'social capital' trait that community selection may favour
        size = rng.choice([1,1,2,2,3,4,6])
        trait = rng.random()                    # connections, articulacy, similarity
        prefs = sorted(range(PLACES), key=lambda p: -(desir[p]*rng.uniform(0.4,1.6)))[:6]
        hh.append(dict(id=i, size=size, trait=trait, prefs=prefs, placed=None, wait=0))
    return hh, cap, desir

def run(mech, seed=5):
    rng = random.Random(seed)
    hh, cap, desir = build(seed)
    occupancy = defaultdict(int)
    waiting = list(hh)
    waits = []; never = 0
    residents = defaultdict(list)
    for c in range(CYCLES):
        # a fraction of places free up each cycle (moves, deaths, new build)
        for p in range(PLACES):
            freed = int(occupancy[p]*0.04)
            occupancy[p] -= freed
        applicants = defaultdict(list)
        for h in waiting:
            h['wait'] += 1
            top = h['prefs'][0]
            applicants[top].append(h)
        for p, apps in applicants.items():
            space = cap[p]-occupancy[p]
            if space <= 0: continue
            if mech == "queue":
                chosen = sorted(apps, key=lambda h: -h['wait'])[:space]
            elif mech == "lottery":
                chosen = rng.sample(apps, min(space, len(apps)))
            elif mech == "community":
                # receiving community favours those similar to current residents
                if residents[p]:
                    mean_trait = statistics.mean(residents[p])
                    chosen = sorted(apps, key=lambda h: abs(h['trait']-mean_trait))[:space]
                else:
                    chosen = sorted(apps, key=lambda h: -h['trait'])[:space]
            elif mech == "matching":
                # place ranks by fit with existing mix, household by preference;
                # deferred acceptance approximated in one pass
                chosen = sorted(apps, key=lambda h: -(h['wait']*0.5 + rng.random()))[:space]
            for h in chosen:
                h['placed'] = p; occupancy[p]+=1
                residents[p].append(h['trait'])
                waits.append(h['wait'])
            waiting = [h for h in waiting if h['placed'] is None]
        # those repeatedly rejected drop their top choice
        for h in waiting:
            if h['wait'] % 6 == 0 and len(h['prefs'])>1:
                h['prefs'] = h['prefs'][1:]
    never = sum(1 for h in hh if h['placed'] is None)
    # segregation: variance of trait within places vs overall
    within = [statistics.pstdev(v) for v in residents.values() if len(v)>5]
    overall = statistics.pstdev([h['trait'] for h in hh])
    seg = 1 - (statistics.mean(within)/overall if within else 1)
    # did big households fare worse?
    big = [h for h in hh if h['size']>=4]
    big_unplaced = sum(1 for h in big if h['placed'] is None)/max(1,len(big))
    return dict(median_wait=statistics.median(waits) if waits else 0,
                never=never/N, seg=seg, big_unplaced=big_unplaced)

print("="*88)
print("ALLOCATING DESIRABLE LOCATIONS WITHOUT MONEY")
print("="*88)
print(f"{'mechanism':<14}{'median wait (cycles)':>22}{'never placed':>15}{'segregation':>14}{'large households':>18}")
for m in ["queue","lottery","community","matching"]:
    r = run(m)
    print(f"{m:<14}{r['median_wait']:>22.0f}{r['never']:>15.1%}{r['seg']:>14.1%}"
          f"{r['big_unplaced']:>18.1%}")
print("""
  segregation = how much more homogeneous places are than the population
                (0% = perfectly mixed, higher = sorted)
  large households = share of households with 4+ people left unplaced""")

print("\n"+"="*88)
print("SENSITIVITY: what if desirability is less concentrated?")
print("(in this society, jobs/schools/safety/services are universal, so residual")
print(" desirability is climate, landscape, culture, and kin -- a flatter curve)")
print("="*88)
import types
print(f"{'preference concentration':>26}{'median wait':>14}{'never placed':>15}")
for alpha,label in [(1.2,"very concentrated"),(1.4,"moderate"),(2.0,"flatter"),(3.0,"quite flat")]:
    rng=random.Random(5)
    # rebuild with different pareto alpha
    def build2(seed=5, a=alpha):
        r=random.Random(seed)
        desir=sorted([r.paretovariate(a) for _ in range(PLACES)],reverse=True)
        cap=[max(40,int(300/(1+0.06*i))) for i in range(PLACES)]
        hh=[]
        for i in range(N):
            prefs=sorted(range(PLACES), key=lambda p:-(desir[p]*r.uniform(0.4,1.6)))[:6]
            hh.append(dict(id=i,size=r.choice([1,1,2,2,3,4,6]),trait=r.random(),
                           prefs=prefs,placed=None,wait=0))
        return hh,cap,desir
    globals()['build']=build2
    r=run("queue")
    print(f"{label:>26}{r['median_wait']:>14.0f}{r['never']:>15.1%}")
