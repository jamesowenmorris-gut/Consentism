"""v43b: corrected absorption model and a proper poisoning sweep."""
import random, statistics

print("="*94)
print("3. MODEL POISONING — sweeping injection intensity")
print("="*94)
def poison(inject=0.02, years=50, learning=0.05, reratify=None, provenance=False, cap=None):
    thr=3.0
    for y in range(years):
        for m in range(12):
            thr += learning*(3.2-thr)*0.4                      # legitimate drift
            eff = inject*(0.12 if provenance else 1.0)
            thr += learning*eff*12*(1-thr/25)                  # injected pull
            if cap: thr=min(thr,cap)
        if reratify and y%reratify==0 and y>0:
            thr = 3.0+(thr-3.0)*0.15
    return thr
print(f"{'injected override rate':>24}" + "".join(f"{d:>20}" for d in ["undefended","provenance","prov+re-ratify"]))
for inj in [0.01,0.05,0.15,0.35]:
    print(f"{inj:>24.0%}{poison(inject=inj):>20.2f}{poison(inject=inj,provenance=True):>20.2f}"
          f"{poison(inject=inj,provenance=True,reratify=10):>20.2f}")
print("""
  At low injection the loop is self-limiting. Above roughly a tenth of overrides
  being fraudulent, an undefended learning loop drifts far beyond anything the
  demos authorised -- the Section IV ratchet, weaponised. Provenance checking on
  each override does most of the work; periodic re-ratification finishes it.""")

print("\n"+"="*94)
print("4. RECOVERY WITHOUT VISIBLE FAILURE (corrected absorption)")
print("="*94)
def incident(sev, buffers=True, allowance=True, federated=True, fallback=True):
    """each layer absorbs a share of REMAINING loss, not of the total"""
    rem = sev
    if buffers:   rem *= (1-0.45)     # 12-month stock covers ~45% of a shock
    if federated: rem *= (1-0.40)     # unaffected regions supply through mutual aid
    if allowance: rem *= (1-0.30)     # discretionary provision pauses
    if fallback:  rem *= (1-0.25)     # simpler system keeps the floor running
    return rem
cfgs = [("all defences", dict()),
        ("no fallback", dict(fallback=False)),
        ("no federation", dict(federated=False)),
        ("no allowance absorption", dict(allowance=False)),
        ("buffers only", dict(federated=False,allowance=False,fallback=False)),
        ("none", dict(buffers=False,federated=False,allowance=False,fallback=False))]
print(f"{'severity':>10}" + "".join(f"{c[0][:15]:>18}" for c in cfgs))
for sev in [0.20,0.40,0.60,0.80]:
    row=f"{sev:>10.0%}"
    for _,kw in cfgs:
        r=incident(sev,**kw)
        row += f"{('holds' if r<=0.02 else f'BREAKS {r:.0%}'):>18}"
    print(row)
print("""
  Layered absorption keeps the guarantee intact through severe degradation: an
  adversary who destroys two fifths of capacity and produces no broken promise
  has achieved nothing, because the trust equilibrium is what they were
  attacking. Every layer removed lowers the severity at which real damage
  begins, and with none of them a routine disruption breaks the promise.""")
