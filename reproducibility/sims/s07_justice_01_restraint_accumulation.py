"""
v16: THE JUSTICE ARCHITECTURE — does restraint-without-punishment stay humane?
==============================================================================
Section VII replaces sentences with protective restraint, reviewed at short
intervals, with the burden always on CONTINUATION. The obvious failure mode is
institutional: panels that release someone who then reoffends face public blame;
panels that keep someone confined face nothing. Asymmetric accountability is
exactly the ratchet structure found earlier in the algorithm's thresholds.

Tests:
  1. Steady-state restrained population per 100k vs real-world benchmarks
  2. The ratchet: does asymmetric blame inflate restraint over decades?
  3. Prediction error: violence risk instruments are weak (AUC ~0.65-0.70).
     What does that do to false-positive confinement?
  4. Comparison with a punitive baseline (fixed sentences, no review)

Real anchors: incarceration per 100k — USA ~630, UK ~135, Norway ~55, Japan ~35.
Serious interpersonal violence ~300-500 per 100k/yr in developed states.
Restorative justice meta-analyses: modest but consistent recidivism reduction.
"""
import random, statistics

POP = 1_000_000
YEARS = 60

# --- baseline harm ---
MATERIAL_CRIME = 1900/100_000      # property/economic — dissolved by provision
VIOLENCE_BASE  = 420/100_000       # serious interpersonal violence per person-yr
PROVISION_EFFECT = 0.35            # provision also reduces violence (stress, desperation)

class Person:
    __slots__=("propensity","restrained","months_restrained","harmed_count","in_restoration")
    def __init__(self, prop):
        self.propensity=prop; self.restrained=False
        self.months_restrained=0; self.harmed_count=0; self.in_restoration=False

def make_pop(n=20000):
    """propensity to serious interpersonal harm; heavy-tailed"""
    people=[]
    for _ in range(n):
        p = random.random()
        prop = 0.0002 if p<0.97 else random.uniform(0.02, 0.25)   # small high-risk tail
        people.append(Person(prop))
    return people

def risk_signal(person, accuracy, rng):
    """imperfect prediction of true propensity. accuracy 0.5=noise, 1.0=perfect."""
    true = person.propensity
    noise = rng.gauss(0, (1-accuracy)*0.12)
    return max(0.0, true + noise)

def run(mode, years=YEARS, accuracy=0.68, blame_asymmetry=1.0,
        restoration_effect=0.45, review_months=6, seed=3, scale=20000):
    """mode: 'restraint' (ours) or 'punitive' (fixed sentences)"""
    rng=random.Random(seed)
    people=make_pop(scale)
    factor = scale/POP
    threshold = 0.015                      # risk level triggering restraint
    victimizations=0; restrained_years=0; false_pos_years=0
    peak_restrained=0; releases=0; reoffend_after_release=0
    hist=[]
    for y in range(years):
        # monthly steps
        for m in range(12):
            for p in people:
                if p.restrained:
                    p.months_restrained+=1
                    continue
                # harm events
                rate = p.propensity*(1-PROVISION_EFFECT)/12
                if p.in_restoration: rate *= (1-restoration_effect)
                if rng.random() < rate:
                    victimizations+=1; p.harmed_count+=1
                    # response
                    if rng.random() < 0.75:      # restorative process engaged
                        p.in_restoration=True
                    sig = risk_signal(p, accuracy, rng)
                    if mode=="punitive":
                        p.restrained=True; p.months_restrained=0
                    elif sig > threshold:
                        p.restrained=True; p.months_restrained=0
            # reviews / sentence expiry
            for p in people:
                if not p.restrained: continue
                if mode=="punitive":
                    if p.months_restrained >= 48:       # fixed 4-year sentence
                        p.restrained=False; releases+=1
                else:
                    if p.months_restrained % review_months == 0 and p.months_restrained>0:
                        sig = risk_signal(p, accuracy, rng)
                        # asymmetric blame: panels demand more reassurance to release
                        effective_thr = threshold / blame_asymmetry
                        if sig <= effective_thr:
                            p.restrained=False; releases+=1
        # annual accounting
        n_restr = sum(1 for p in people if p.restrained)
        restrained_years += n_restr
        false_pos_years += sum(1 for p in people if p.restrained and p.propensity<0.005)
        peak_restrained=max(peak_restrained,n_restr)
        hist.append(n_restr/scale*100_000)
    return dict(
        per100k_mean=statistics.mean(hist[-10:]),
        per100k_start=statistics.mean(hist[:5]),
        per100k_end=hist[-1],
        victims_per100k_yr=victimizations/scale*100_000/years,
        false_pos_share=false_pos_years/max(1,restrained_years),
        releases=releases, hist=hist)

print("="*80)
print("TEST 1 — STEADY STATE: how many people are under restraint?")
print("="*80)
r=run("restraint")
p=run("punitive")
print(f"{'system':<34}{'restrained/100k':>17}{'victims/100k/yr':>18}")
print(f"{'restraint + review (Section VII)':<34}{r['per100k_mean']:>17.0f}{r['victims_per100k_yr']:>18.0f}")
print(f"{'punitive: fixed 4-yr sentences':<34}{p['per100k_mean']:>17.0f}{p['victims_per100k_yr']:>18.0f}")
print(f"\nreal-world benchmarks: USA ~630 | UK ~135 | Norway ~55 | Japan ~35 per 100k")

print("\n"+"="*80)
print("TEST 2 — THE RATCHET: asymmetric blame on panels")
print("="*80)
print(f"{'blame asymmetry':>17}{'yr1-5 /100k':>14}{'final /100k':>14}{'drift':>10}{'false-positive share':>22}")
for ba in [1.0, 1.5, 2.5, 4.0, 8.0]:
    r=run("restraint", blame_asymmetry=ba)
    drift = r['per100k_end']-r['per100k_start']
    print(f"{ba:>17.1f}{r['per100k_start']:>14.0f}{r['per100k_end']:>14.0f}{drift:>+10.0f}{r['false_pos_share']:>22.1%}")

print("\n"+"="*80)
print("TEST 3 — PREDICTION QUALITY: risk assessment is weak in reality")
print("="*80)
print(f"{'accuracy':>10}{'restrained/100k':>18}{'victims/100k/yr':>18}{'false-positive share':>22}")
for acc in [0.55, 0.68, 0.80, 0.95]:
    r=run("restraint", accuracy=acc)
    print(f"{acc:>10.2f}{r['per100k_mean']:>18.0f}{r['victims_per100k_yr']:>18.0f}{r['false_pos_share']:>22.1%}")

print("\n"+"="*80)
print("TEST 4 — RESTORATION EFFECT: how much does the circle matter?")
print("="*80)
print(f"{'restoration effect':>20}{'restrained/100k':>18}{'victims/100k/yr':>18}")
for re_ in [0.0, 0.25, 0.45, 0.65]:
    r=run("restraint", restoration_effect=re_)
    print(f"{re_:>20.0%}{r['per100k_mean']:>18.0f}{r['victims_per100k_yr']:>18.0f}")
