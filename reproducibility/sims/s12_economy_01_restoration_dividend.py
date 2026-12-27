"""
v9: Restoration Dividend Trajectory — 100-year run
==================================================
Tests the temporal fix (option d): allowance = share of headroom between
biocapacity and guaranteed needs, so it grows as the planet heals.

Key question: when does the personal allowance cross the pluralism-gap-closing
threshold (0.50-0.75 of a person's need-budget, from sandbox v3)?

Includes UN medium-variant population: ~8.2B now, peak ~10.3B in the 2080s,
then decline. Population growth DILUTES per-capita headroom — tested explicitly.

Parameters (all invented but plausible; sensitivity swept):
 - restoration: biocapacity grows R %/yr (rewilding, soil carbon, agroforestry,
   fishery recovery). Real-world plausible range 0.3-1.0%/yr under sustained effort.
 - efficiency: template cost falls E %/yr (circular materials, precision
   fermentation, denser settlement, better logistics).
 - dividend share: fraction of headroom allocated to personal allowances
   (rest retained as buffer + collective projects).
"""

BASE_BIO = 13.9e9        # gha, current global biocapacity
ECO_RESERVE = 0.20
TEMPLATE_0 = 1.14        # gha/person, revised template incl. capability adj
GAP_CLOSE_LOW = 0.50     # allowance/need ratio where pluralism gap starts closing
GAP_CLOSE_HIGH = 0.75    # ratio where gap is ~closed

def population(year):
    """UN medium variant, approximate: 8.2B (2025) -> 10.3B (2085) -> 10.0B (2125)."""
    if year <= 2085:
        return 8.2e9 + (10.3e9-8.2e9)*((year-2025)/60)
    return 10.3e9 - (0.3e9)*((year-2085)/40)

def run(R, E, share, label, cap_bio_growth=1.6):
    """cap_bio_growth: max multiple of today's biocapacity (ecological limit to restoration)"""
    print(f"\n{label}")
    print(f"{'year':>6}{'pop(B)':>8}{'biocap(B)':>11}{'template':>10}{'allowance':>11}{'alw/need':>10}  status")
    milestones = {}
    for year in range(2025, 2126, 10):
        t = year-2025
        bio = min(BASE_BIO*(1+R)**t, BASE_BIO*cap_bio_growth)
        usable = bio*(1-ECO_RESERVE)
        template = TEMPLATE_0*(1-E)**t
        pop = population(year)
        need_total = template*pop
        headroom = usable - need_total
        alw = max(0.0, headroom*share/pop)
        ratio = alw/template
        st = ("gap CLOSED" if ratio>=GAP_CLOSE_HIGH else
              "gap closing" if ratio>=GAP_CLOSE_LOW else
              "thin" if ratio>0.15 else "SQUEEZED")
        if ratio>=GAP_CLOSE_LOW and "closing" not in milestones: milestones["closing"]=year
        if ratio>=GAP_CLOSE_HIGH and "closed" not in milestones: milestones["closed"]=year
        print(f"{year:>6}{pop/1e9:>8.2f}{bio/1e9:>11.2f}{template:>10.2f}{alw:>11.2f}{ratio:>10.0%}  {st}")
    if "closing" in milestones:
        print(f"  -> gap begins closing {milestones['closing']} "
              f"({milestones['closing']-2025} yrs = {(milestones['closing']-2025)//25} generations)")
    else:
        print("  -> gap NEVER closes on this trajectory")
    if "closed" in milestones:
        print(f"  -> gap fully closed {milestones['closed']} ({milestones['closed']-2025} yrs)")
    return milestones

print("="*84)
print("RESTORATION DIVIDEND TRAJECTORIES (dividend share = 60% of headroom)")
print("="*84)
run(0.005, 0.005, 0.60, "A. Baseline: restoration 0.5%/yr, efficiency 0.5%/yr")
run(0.010, 0.010, 0.60, "B. Ambitious: restoration 1.0%/yr, efficiency 1.0%/yr")
run(0.003, 0.003, 0.60, "C. Sluggish: restoration 0.3%/yr, efficiency 0.3%/yr")
run(0.000, 0.005, 0.60, "D. Restoration STALLS (efficiency only) — the failure case")

print("\n"+"="*84)
print("SENSITIVITY: dividend share (baseline restoration/efficiency 0.5%/yr)")
print("="*84)
for s in [0.40, 0.60, 0.80]:
    m = run(0.005, 0.005, s, f"dividend share {s:.0%} of headroom")
