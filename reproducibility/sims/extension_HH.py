"""
extension_HH.py -- what is the minimum safe headroom margin for staged
rollout specifically, down to and including exactly 1.0x true need?
==============================================================================
The original s03_provisioning_01 script established that staged rollout
succeeds where immediate rollout fails even at double capacity, but its
own sweep never tested headroom below 1.15x, and never tested exactly
1.0x -- bare parity, no buffer at all. A critique proposed this matters
because the essay's prose states staging is required without stating what
margin the staged version itself needs, and a founding community reading
"staged rollout works" could reasonably provision to exact calculated
need rather than with any deliberate margin.

This imports and calls the ORIGINAL run_staged function directly rather
than reconstructing the mechanism -- the real HOARD_FACTOR (1.5, not the
2.5 the critique cited, which most likely referred to a different
severity-multiplier parameter in Extensions EE and GG rather than this
script's actual hoarding factor) and the real open_frac staging curve,
unchanged.

HH1: does staged rollout hold at exactly 1.0x headroom, or does it
     require a margin even with proper staging?
HH2: precisely where is the minimum safe margin, and how sensitive is it
     to stage duration?
"""
import sys
sys.path.insert(0, ".")
from s03_provisioning_01_trust_bistability import run_staged

if __name__ == "__main__":
    print("="*94)
    print("HH1 — DOES STAGED ROLLOUT HOLD AT EXACTLY 1.0x HEADROOM (BARE PARITY, NO BUFFER)?")
    print("="*94)
    print(f"\n  {'headroom':>10}{'stage months':>14}{'outcome':>12}{'shortfall months':>18}{'claims settle':>16}")
    for hr in [1.00, 1.05, 1.10, 1.15, 1.20, 1.25, 1.30]:
        for sm in [36, 60, 90]:
            r = run_staged(hr, sm)
            tag = "STABLE" if r["stable"] else "SPIRAL"
            print(f"  {hr:>10.2f}{sm:>14}{tag:>12}{r['shortfall_months']:>18}{r['settle']:>16.2f}x")
        print()
    print("""
  Reading: this is the direct answer to Gap 3. If 1.0x fails at every
  stage duration tested and stability only appears at some higher margin,
  that confirms a real, previously untested minimum headroom requirement
  for staged rollout specifically -- distinct from the already-established
  finding that staging beats immediate rollout at any tested capacity.""")

    print("\n"+"="*94)
    print("HH2 — PRECISE MINIMUM MARGIN, AND ITS SENSITIVITY TO STAGE DURATION")
    print("="*94)
    print(f"\n  {'stage months':>14}{'minimum stable headroom (0.01x resolution)':>44}")
    for sm in [24, 36, 48, 60, 90, 120]:
        threshold = None
        for hr_hundredths in range(100, 135):
            hr = hr_hundredths / 100
            r = run_staged(hr, sm)
            if r["stable"]:
                threshold = hr
                break
        label = f"{threshold:.2f}x" if threshold else "not found by 1.35x"
        print(f"  {sm:>14}{label:>44}")
    print("""
  Reading: if longer staging (more months) reduces the minimum required
  headroom, that is a genuine, actionable trade-off between how slowly a
  community opens categories and how much buffer it needs to carry while
  doing so -- two levers a real founding effort could actually choose
  between, rather than one fixed requirement.""")
