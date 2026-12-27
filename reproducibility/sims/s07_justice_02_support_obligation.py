"""v16b: diagnosing the accumulation, and testing the fix.
Hypothesis: 'restrain while dangerous' + danger as a STABLE TRAIT = permanent
detention. Nobody's propensity falls, so nobody clears review, ever.
Fix: restraint must be paired with support that actually reduces propensity."""
import random, statistics
from s07_justice_01_restraint_accumulation import Person, make_pop, risk_signal, PROVISION_EFFECT

def run(years=60, accuracy=0.68, threshold=0.015, therapy=0.0, review_months=6,
        max_review_escalation=False, seed=3, scale=20000):
    """therapy: annual proportional reduction in propensity while supported"""
    rng=random.Random(seed); people=make_pop(scale)
    victims=0; hist=[]; ever_restrained=set(); durations=[]
    for y in range(years):
        for m in range(12):
            for i,p in enumerate(people):
                if p.restrained:
                    p.months_restrained+=1
                    # support during restraint reduces propensity
                    p.propensity *= (1-therapy/12)
                    continue
                rate=p.propensity*(1-PROVISION_EFFECT)/12
                if rng.random()<rate:
                    victims+=1
                    sig=risk_signal(p,accuracy,rng)
                    if sig>threshold:
                        p.restrained=True; p.months_restrained=0; ever_restrained.add(i)
            for p in people:
                if p.restrained and p.months_restrained>0 and p.months_restrained%review_months==0:
                    sig=risk_signal(p,accuracy,rng)
                    thr=threshold
                    if max_review_escalation:
                        # burden rises on the SYSTEM as detention lengthens
                        yrs=p.months_restrained/12
                        thr = threshold*(1+0.35*yrs)     # easier to clear over time
                    if sig<=thr:
                        p.restrained=False; durations.append(p.months_restrained/12)
        hist.append(sum(1 for p in people if p.restrained)/scale*100_000)
    return dict(final=hist[-1], mean_last10=statistics.mean(hist[-10:]),
                victims=victims/scale*100_000/years,
                never_released=sum(1 for p in people if p.restrained)/max(1,len(ever_restrained)),
                med_duration=statistics.median(durations) if durations else float('inf'))

print("="*86)
print("DIAGNOSIS: is danger treated as a permanent trait?")
print("="*86)
r=run(therapy=0.0)
print(f"no support during restraint: {r['final']:.0f}/100k restrained | "
      f"{r['never_released']:.0%} of those ever restrained are still held | "
      f"victims {r['victims']:.0f}/100k/yr")

print("\n"+"="*86)
print("THE FIX: restraint paired with support that actually reduces danger")
print("="*86)
print(f"{'annual propensity reduction':>29}{'restrained/100k':>18}{'median stay (yrs)':>20}{'victims/100k/yr':>18}")
for th in [0.0, 0.10, 0.25, 0.40, 0.60]:
    r=run(therapy=th)
    md = f"{r['med_duration']:.1f}" if r['med_duration']!=float('inf') else "never released"
    print(f"{th:>29.0%}{r['final']:>18.0f}{md:>20}{r['victims']:>18.0f}")

print("\n"+"="*86)
print("ALTERNATIVE FIX: escalating burden on the SYSTEM as detention lengthens")
print("(the longer someone is held, the stronger the justification required)")
print("="*86)
for esc in [False, True]:
    r=run(therapy=0.15, max_review_escalation=esc)
    md = f"{r['med_duration']:.1f}" if r['med_duration']!=float('inf') else "never"
    print(f"  escalation {'ON ' if esc else 'OFF'}: {r['final']:>6.0f}/100k | median stay {md:>6} yrs | victims {r['victims']:.0f}/100k/yr")

print("\n"+"="*86)
print("COMBINED: support + escalating burden, across support quality")
print("="*86)
print(f"{'support quality':>17}{'restrained/100k':>18}{'median stay':>14}{'victims/100k/yr':>18}")
for th in [0.10, 0.25, 0.40]:
    r=run(therapy=th, max_review_escalation=True)
    md=f"{r['med_duration']:.1f}" if r['med_duration']!=float('inf') else "never"
    print(f"{th:>17.0%}{r['final']:>18.0f}{md:>14}{r['victims']:>18.0f}")
print("\nbenchmarks: USA ~630 | UK ~135 | Norway ~55 | Japan ~35 per 100k")
