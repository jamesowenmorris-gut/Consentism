"""
v20: HEALTHCARE — can a non-coercive society reach herd immunity?
=================================================================
Radical non-coercion forbids vaccine mandates. Herd immunity is a commons
problem with hard thresholds. This is the sharpest collision in the health
architecture, and it is testable.

Thresholds (approximate, from R0):
  measles      R0 ~15   -> ~93-95% coverage
  pertussis    R0 ~12   -> ~92%
  polio        R0 ~6    -> ~83%
  influenza    R0 ~1.5  -> ~33%
  COVID-like   R0 ~3-8  -> ~67-88%

Real-world anchors WITHOUT mandates:
  UK childhood MMR ~92% (no mandate), Nordic countries ~93-97% (no mandate),
  Japan ~98% for some vaccines (no mandate). France pre-mandate ~79%.
  So voluntary uptake CAN reach the mid-90s -- but only where trust is high.

Model: uptake driven by (a) institutional trust, (b) access friction,
(c) social contagion of hesitancy, (d) active outreach quality.
Tests whether this architecture's trust-building (Section III) is enough.
"""
import random, statistics

def uptake(trust, friction, outreach, hesitancy_seed=0.08, years=30, seed=2):
    """returns steady-state coverage"""
    rng = random.Random(seed)
    cov = 0.55
    hes = hesitancy_seed
    for y in range(years):
        # hesitancy spreads socially but is damped by trust and outreach
        hes += 0.02*hes*(1-hes) - 0.03*trust*hes - 0.02*outreach*hes
        hes = max(0.005, min(0.6, hes))
        # willing share
        willing = (1-hes)*(0.55 + 0.45*trust)
        # friction (cost, distance, time, paperwork) blocks some willing people
        realized = willing*(1-friction)
        # outreach converts a share of the merely-inconvenienced and undecided
        realized += (willing-realized)*outreach*0.8
        cov += 0.25*(realized-cov)
    return cov

THRESH = {"measles (R0~15)":0.94, "pertussis (R0~12)":0.92, "polio (R0~6)":0.83,
          "COVID-like (R0~5)":0.80, "influenza (R0~1.5)":0.33}

print("="*94)
print("TEST 1 — VOLUNTARY COVERAGE under different conditions")
print("="*94)
print(f"{'scenario':<46}{'trust':>7}{'friction':>10}{'outreach':>10}{'coverage':>11}")
scenarios = [
 ("today: mixed trust, cost & access barriers",      0.45, 0.25, 0.30),
 ("today: high-trust welfare state",                 0.70, 0.08, 0.50),
 ("this architecture, founding era (low trust)",     0.35, 0.02, 0.70),
 ("this architecture, established (trust built)",    0.85, 0.01, 0.80),
 ("this architecture, mature + learning commons",    0.92, 0.00, 0.90),
]
res={}
for lab,t_,f_,o_ in scenarios:
    c=uptake(t_,f_,o_); res[lab]=c
    print(f"{lab:<46}{t_:>7.2f}{f_:>10.2f}{o_:>10.2f}{c:>11.1%}")

print("\n"+"="*94)
print("TEST 2 — WHICH DISEASES ARE CONTROLLED, WITHOUT ANY MANDATE?")
print("="*94)
print(f"{'':<46}" + "".join(f"{k.split(' ')[0]:>12}" for k in THRESH))
for lab,c in res.items():
    row=f"{lab:<46}"
    for k,th in THRESH.items():
        row += f"{('YES' if c>=th else 'no'):>12}"
    print(row)
print("\nthresholds: " + " | ".join(f"{k.split(' ')[0]} {v:.0%}" for k,v in THRESH.items()))

print("\n"+"="*94)
print("TEST 3 — WHAT MATTERS MOST? (sensitivity, from the mature baseline)")
print("="*94)
base = uptake(0.85, 0.01, 0.80)
print(f"  baseline coverage: {base:.1%}")
for lab, kw in [("trust drops to 0.55", dict(trust=0.55, friction=0.01, outreach=0.80)),
                ("friction rises to 0.20 (cost/access)", dict(trust=0.85, friction=0.20, outreach=0.80)),
                ("outreach falls to 0.30", dict(trust=0.85, friction=0.01, outreach=0.30)),
                ("hesitancy shock (seed 0.25)", dict(trust=0.85, friction=0.01, outreach=0.80, hesitancy_seed=0.25))]:
    c=uptake(**kw)
    print(f"  {lab:<40} {c:>7.1%}  ({c-base:+.1%})")

print("\n"+"="*94)
print("TEST 4 — THE RESIDUAL: what happens to diseases that are NOT controlled?")
print("="*94)
c = res["this architecture, mature + learning commons"]
for k,th in THRESH.items():
    gap = th-c
    if gap>0:
        print(f"  {k:<24} coverage {c:.1%} vs threshold {th:.0%} -> shortfall {gap:.1%}")
        print(f"      outbreaks remain possible; response is isolation of infectious")
        print(f"      individuals under Section VII restraint rules, not mandates.")
    else:
        print(f"  {k:<24} controlled ({c:.1%} >= {th:.0%})")
