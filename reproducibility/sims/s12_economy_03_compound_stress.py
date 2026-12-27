"""v39b: recalibrated. v38 established that 429 h/cap/yr is met at ~70%
participation x 20 hrs/week (97% coverage) or 85% x 20 (118%). Baseline set
accordingly. Compound stress then applied to a system that actually starts
in balance."""
import random, statistics
REQ_FULL=429; YEARS=60

def run(automation=1.0, participation=0.75, hours=20, shock_rate=0.12,
        shock_severity=(0.10,0.35), buffer_months=12, allowance_absorb=True,
        seed=3):
    rng=random.Random(seed)
    req = REQ_FULL*(1+(1-automation)*1.30)
    trust=0.90; buffer=buffer_months/12
    broken=0; collapse=None; cov=[]
    for y in range(YEARS):
        eff_part = participation*(0.80+0.20*trust)   # milder erosion
        supply = eff_part*hours*48*0.62
        shock = rng.uniform(*shock_severity) if rng.random()<shock_rate else 0.0
        eff_supply = supply*(1-shock*0.4)
        need = req*(1+shock*0.4)
        coverage = eff_supply/need; cov.append(coverage)
        gap = max(0.0, 1-coverage)
        cushion = buffer + (0.19 if allowance_absorb else 0.0)
        residual = max(0.0, gap-cushion)
        buffer = max(0.0, buffer-max(0.0, gap-(0.19 if allowance_absorb else 0.0)))
        if residual>0.02:
            broken+=1; trust=max(0.0,trust-0.45*trust*min(1,residual*8))
        else:
            trust=min(1.0,trust+0.05*(1-trust))
            buffer=min(buffer_months/12, buffer+0.08)
        if trust<0.25 and collapse is None: collapse=y
    return dict(cov=statistics.mean(cov), trust=trust, broken=broken,
                collapsed=collapse is not None, cy=collapse)

print("="*92); print("1. SINGLE STRESSORS (baseline: 75% participation, 20 h/wk)"); print("="*92)
print(f"{'scenario':<42}{'mean coverage':>16}{'promises broken':>18}{'final trust':>14}")
for lab,kw in [("baseline: assumptions hold",dict()),
               ("automation at 70% of assumed",dict(automation=0.70)),
               ("severe climate era",dict(shock_rate=0.25,shock_severity=(0.20,0.50))),
               ("participation falls to 55%",dict(participation=0.55))]:
    r=run(**kw); print(f"{lab:<42}{r['cov']:>16.2f}{r['broken']:>18}{r['trust']:>14.2f}")

print("\n"+"="*92); print("2. COMPOUND STRESS"); print("="*92)
print(f"{'scenario':<42}{'mean coverage':>16}{'promises broken':>18}{'collapse?':>14}")
for lab,kw in [("low automation + climate shocks",dict(automation=0.70,shock_rate=0.25,shock_severity=(0.20,0.50))),
               ("low automation + low participation",dict(automation=0.70,participation=0.55)),
               ("all three, moderate",dict(automation=0.85,participation=0.65,shock_rate=0.20,shock_severity=(0.15,0.45))),
               ("all three, severe",dict(automation=0.70,participation=0.55,shock_rate=0.25,shock_severity=(0.20,0.50)))]:
    r=run(**kw); c=f"yes, yr {r['cy']}" if r['collapsed'] else "no"
    print(f"{lab:<42}{r['cov']:>16.2f}{r['broken']:>18}{c:>14}")

print("\n"+"="*92); print("3. WHICH DEFENCE CARRIES THE LOAD? (all three, moderate)"); print("="*92)
base=dict(automation=0.85,participation=0.65,shock_rate=0.20,shock_severity=(0.15,0.45))
print(f"{'defence':<48}{'promises broken':>18}{'collapse?':>14}")
for lab,kw in [("no buffers, no allowance absorption",dict(buffer_months=1,allowance_absorb=False)),
               ("12-month buffers only",dict(buffer_months=12,allowance_absorb=False)),
               ("allowance absorption only",dict(buffer_months=1,allowance_absorb=True)),
               ("both, as designed",dict(buffer_months=12,allowance_absorb=True)),
               ("both + 24-month buffers",dict(buffer_months=24,allowance_absorb=True))]:
    r=run(**{**base,**kw}); c=f"yes, yr {r['cy']}" if r['collapsed'] else "no"
    print(f"{lab:<48}{r['broken']:>18}{c:>14}")

print("\n"+"="*92); print("4. THE SURVIVAL FRONTIER under compound stress"); print("="*92)
print("   (climate shocks at 20%/yr, participation 65%)")
print(f"{'automation':>12}" + "".join(f"{h:>12}h/wk" for h in [16,20,24,28]))
for am in [1.0,0.85,0.70,0.55]:
    row=f"{am:>12.0%}"
    for h in [16,20,24,28]:
        r=run(automation=am,hours=h,participation=0.65,shock_rate=0.20,shock_severity=(0.15,0.45))
        row+=f"{('OK' if not r['collapsed'] else 'FAIL'):>16}"
    print(row)
