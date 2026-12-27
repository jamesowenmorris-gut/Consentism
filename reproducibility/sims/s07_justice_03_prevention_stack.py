"""v17b: corrected — support reduces propensity ASYMPTOTICALLY toward an
irreducible floor, not to zero. Some violence resists every intervention:
psychosis, psychopathy, situational rage, intoxication, sexual violence.
Floor is swept explicitly, since its size is the honest crux."""
import random, statistics
SCALE=30000; YEARS=120; GEN=30

def make_pop(n, scale_mult=1.0, rng=None):
    rng=rng or random; out=[]
    for _ in range(n):
        base = 0.0002 if rng.random()<0.97 else rng.uniform(0.02,0.25)
        out.append(dict(prop=base*scale_mult, floor_frac=None, restrained=False,
                        months=0, supported=False, base=base*scale_mult))
    return out

def run(provision=0.55, uptake=0.30, power=0.30, floor=0.30, intergen=0.20,
        therapy=0.30, threshold=0.015, accuracy=0.68, years=YEARS, seed=4):
    """floor: fraction of original propensity that no support can remove"""
    rng=random.Random(seed); people=make_pop(SCALE,rng=rng)
    hist=[]; vic=[]; gs=1.0
    for y in range(years):
        if y>0 and y%GEN==0 and intergen>0:
            gs*=(1-intergen)
            for i in rng.sample(range(SCALE), int(SCALE*0.30)):
                if not people[i]['restrained']: people[i]=make_pop(1,gs,rng)[0]
        yv=0
        for m in range(12):
            for p in people:
                fl = p['base']*floor
                if p['restrained']:
                    p['months']+=1
                    p['prop'] = fl + (p['prop']-fl)*(1-therapy/12)
                    continue
                if power>0 and not p['supported'] and rng.random()<uptake/12:
                    p['supported']=True
                if p['supported']:
                    p['prop'] = fl + (p['prop']-fl)*(1-power/12)
                if rng.random() < p['prop']*(1-provision)/12:
                    yv+=1
                    sig=max(0,p['prop']+rng.gauss(0,(1-accuracy)*0.12))
                    if sig>threshold: p['restrained']=True; p['months']=0
                    else: p['supported']=True
            for p in people:
                if p['restrained'] and p['months']>0 and p['months']%6==0:
                    sig=max(0,p['prop']+rng.gauss(0,(1-accuracy)*0.12))
                    if sig<=threshold: p['restrained']=False; p['supported']=True
        hist.append(sum(1 for p in people if p['restrained'])/SCALE*100_000)
        vic.append(yv/SCALE*100_000)
    return dict(r=statistics.mean(hist[-5:]), v=statistics.mean(vic[-5:]),
                r0=statistics.mean(hist[5:15]), v0=statistics.mean(vic[:10]))

print("="*88)
print("THE CRUX: how much violence is irreducible? (support floor)")
print("="*88)
print(f"{'irreducible floor':>19}{'restrained/100k':>18}{'victims/100k/yr':>18}")
for fl in [0.10, 0.25, 0.40, 0.60, 1.00]:
    r=run(floor=fl)
    lab = f"{fl:.0%}" + (" (support useless)" if fl==1.0 else "")
    print(f"{lab:>19}{r['r']:>18.0f}{r['v']:>18.0f}")

print("\n"+"="*88)
print("PREVENTION STACK vs CONTAINMENT (floor 30% — moderate assumption)")
print("="*88)
rows=[("containment only (Section VII as drafted)", dict(provision=0.35,uptake=0,power=0,intergen=0,therapy=0)),
      ("+ support during restraint",                dict(provision=0.35,uptake=0,power=0,intergen=0,therapy=0.30)),
      ("+ front-loaded voluntary support",          dict(provision=0.35,uptake=0.30,power=0.30,intergen=0,therapy=0.30)),
      ("+ material security effect",                dict(provision=0.60,uptake=0.30,power=0.30,intergen=0,therapy=0.30)),
      ("+ intergenerational decline",               dict(provision=0.60,uptake=0.30,power=0.30,intergen=0.20,therapy=0.30))]
for label,kw in rows:
    r=run(floor=0.30, **kw)
    print(f"{label:<42} restrained {r['r']:>7.0f}/100k | victims {r['v']:>6.0f}/100k/yr")

print("\n"+"="*88)
print("TIME PATH: early decades vs mature system (full stack, floor 30%)")
print("="*88)
r=run(floor=0.30, provision=0.60, uptake=0.30, power=0.30, intergen=0.20, therapy=0.30)
print(f"  first decade : restrained {r['r0']:>6.0f}/100k | victims {r['v0']:>6.0f}/100k/yr")
print(f"  after 120 yrs: restrained {r['r']:>6.0f}/100k | victims {r['v']:>6.0f}/100k/yr")
print("\nbenchmarks: incarceration USA ~630, UK ~135, Norway ~55, Japan ~35 per 100k")
