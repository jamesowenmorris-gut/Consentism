"""v15: CORRECTED — joining modelled as ADOPTION (the layer arrives), not migration.
Communities adopt provisioning where they already live, keeping culture and place.
Holdouts are genuine value-rejection + sealed communities, not friction."""
import random

YEARS=200
def run(wb_gap, value_reject_share, sealed_share=0.20, contagion=0.06, seed=1,
        partial_allowed=True):
    """wb_gap: visible benefit vs status quo (drives adoption speed)
       value_reject_share: communities whose beliefs rule out participation entirely"""
    rng=random.Random(seed)
    # community-level compartments
    adopted=0.02; open_=1.0-0.02-value_reject_share-sealed_share
    reject=value_reject_share; sealed=sealed_share
    aware_sealed=0.01
    for y in range(YEARS):
        # S-curve diffusion: adoption spreads by demonstration among open communities
        pressure = contagion*(wb_gap/2.0)*adopted*(1-adopted)
        moved = min(open_, open_*pressure*4)
        open_-=moved; adopted+=moved
        # sealed communities: awareness leaks slowly; some then adopt partially
        leak=0.004+(0.02 if rng.random()<0.03 else 0)
        aware_sealed=min(0.85, aware_sealed+leak*(1-aware_sealed))
        s_move = sealed*aware_sealed*0.004*(wb_gap/2.0)
        sealed-=s_move; adopted+=s_move
        # value-rejecting communities: a trickle reconsider generationally,
        # and partial membership lets some take the floor while rejecting the rest
        if partial_allowed:
            r_move=reject*0.0015
            reject-=r_move; adopted+=r_move
    return dict(adopted=adopted, open=open_, reject=reject, sealed=sealed,
                unreachable=sealed*(1-aware_sealed))

print("="*80)
print("ADOPTION MODEL: the layer arrives where people already live")
print("="*80)
print(f"{'visible benefit':>16}{'adopted':>10}{'undecided':>11}{'value-reject':>14}{'sealed':>9}{'unreachable':>13}")
for gap in [1.0, 2.0, 3.0]:
    r=run(gap, 0.08)
    print(f"{gap:>16.1f}{r['adopted']:>10.1%}{r['open']:>11.1%}{r['reject']:>14.1%}{r['sealed']:>9.1%}{r['unreachable']:>13.2%}")

print("\nSensitivity to how many communities reject on principle:")
print(f"{'value-rejecters':>16}{'adopted @200y':>15}{'unreachable':>13}")
for vr in [0.03, 0.08, 0.15, 0.25]:
    r=run(2.0, vr)
    print(f"{vr:>16.0%}{r['adopted']:>15.1%}{r['unreachable']:>13.2%}")

print("\nWithout partial membership (all-or-nothing joining):")
r=run(2.0,0.08,partial_allowed=False)
print(f"  adopted {r['adopted']:.1%} | value-reject {r['reject']:.1%} | unreachable {r['unreachable']:.2%}")

print("\nHistorical comparison — global adoption of non-coercive goods:")
print("  mobile telephony ~95% | electrification ~90% | childhood vaccination ~85%")
