"""
v38: PRODUCTIVE FEASIBILITY — can voluntary labour build what the template promises?
====================================================================================
The essay establishes that the biosphere can absorb the thriving template. It has
never established that humanity can PRODUCE it without compulsion. Those are
different questions and only one has been answered.

This computes total labour hours required to build and maintain the template's
material basis, and compares them with plausible voluntary supply.

Method: sectoral labour accounting per person-year, adjusted for automation.
Figures are approximate, derived from present-day employment shares in developed
economies scaled to a plant-forward, circular, decarbonised template. They are
illustrative, not authoritative: the point is the SHAPE of the balance and which
sectors dominate it.

Present-day reference: developed economies employ roughly 45-55% of population
in paid work at ~1,700-1,900 hours/year, i.e. roughly 800-950 hours per capita
per year across the whole population, producing far more than the template
requires (much of it discretionary consumption, marketing, finance, and
positional goods that do not exist here).
"""
import statistics

# hours per capita per year required, before automation, to produce and maintain
# the template's material basis. Derived from sectoral shares of employment.
SECTORS = {
    # sector: (hours/capita/yr pre-automation, automatable share, unpleasantness)
    "food production & processing":      (95,  0.75, 0.35),
    "construction & maintenance":        (110, 0.55, 0.45),
    "energy generation & grid":          (35,  0.70, 0.40),
    "water, sanitation, waste":          (30,  0.65, 0.70),
    "transport & logistics":             (85,  0.80, 0.30),
    "mining & primary materials":        (30,  0.70, 0.75),
    "manufacturing (durables, tools)":   (90,  0.85, 0.35),
    "electronics & semiconductors":      (25,  0.85, 0.25),
    "healthcare (clinical)":             (75,  0.30, 0.35),
    "care (elder, child, disability)":   (140, 0.25, 0.30),
    "education & learning commons":      (60,  0.20, 0.10),
    "repair, reuse, circular systems":   (45,  0.50, 0.30),
    "ecological restoration":            (40,  0.40, 0.25),
    "governance, deliberation, audit":   (35,  0.35, 0.15),
    "research & development":            (30,  0.45, 0.05),
}

def required_hours(automation_multiplier=1.0):
    """automation_multiplier scales how much of the automatable share is realised"""
    total = 0.0; detail = {}
    for s,(h, autom, _) in SECTORS.items():
        realised = min(0.95, autom*automation_multiplier)
        need = h*(1-realised)
        detail[s] = need; total += need
    return total, detail

def supply(participation, hours_per_week, working_share=0.62):
    """working_share: fraction of population in the age band able to contribute"""
    return participation*hours_per_week*48*working_share

print("="*94)
print("1. LABOUR REQUIRED TO PRODUCE THE TEMPLATE (hours per capita per year)")
print("="*94)
print(f"{'automation level':>22}{'hours/capita/yr':>20}{'hours/week per contributor*':>32}")
for am,lab in [(0.0,"none (all human)"),(0.5,"half of feasible"),(0.8,"most of feasible"),
               (1.0,"feasible automation"),(1.2,"beyond present feasibility")]:
    tot,_ = required_hours(am)
    # if 60% of adults contribute and adults are 62% of population
    per_contributor = tot/(0.60*0.62)/48
    print(f"{lab:>22}{tot:>20.0f}{per_contributor:>32.1f}")
print("  *assuming 60% of adults contribute, adults being 62% of population")

print("\n"+"="*94)
print("2. WHERE THE REMAINING WORK IS (at feasible automation)")
print("="*94)
tot, detail = required_hours(1.0)
for s,h in sorted(detail.items(), key=lambda x:-x[1]):
    bar = "#"*int(h*1.2)
    print(f"  {s:<36}{h:>7.1f} h/cap/yr  {bar}")
print(f"  {'TOTAL':<36}{tot:>7.1f}")

print("\n"+"="*94)
print("3. DOES VOLUNTARY SUPPLY MEET IT?")
print("="*94)
tot,_ = required_hours(1.0)
print(f"  requirement: {tot:.0f} hours per capita per year\n")
print(f"{'participation':>15}{'hrs/week each':>16}{'supply h/cap/yr':>19}{'coverage':>12}")
for part in [0.4, 0.55, 0.70, 0.85]:
    for hw in [6, 10, 15, 20]:
        sup = supply(part, hw)
        cov = sup/tot
        flag = "  <-- sufficient" if cov>=1 else ""
        print(f"{part:>15.0%}{hw:>16}{sup:>19.0f}{cov:>11.0%}{flag}")
    print()

print("="*94)
print("4. THE UNPLEASANT RESIDUE — work nobody would volunteer for by preference")
print("="*94)
unpleasant = sum(detail[s]*SECTORS[s][2] for s in detail)
print(f"  unpleasantness-weighted hours: {unpleasant:.0f} h/capita/yr "
      f"({unpleasant/tot:.0%} of remaining work)")
print(f"  per contributor: {unpleasant/(0.60*0.62)/48:.1f} hours/week")
print("""
  This is the fraction that voluntary contribution must attract through honour,
  credit, and rotation rather than through preference -- the sewage engineer
  problem, quantified. It is small in absolute terms but it does not vanish.""")

print("\n"+"="*94)
print("5. SENSITIVITY: what if automation disappoints?")
print("="*94)
print(f"{'automation realised':>22}{'required h/cap/yr':>21}{'hrs/wk at 60% participation':>31}")
for am in [1.0, 0.8, 0.6, 0.4, 0.2]:
    tot,_ = required_hours(am)
    hw = tot/(0.60*0.62)/48
    print(f"{am:>22.0%}{tot:>21.0f}{hw:>31.1f}")
print("""
  The architecture's viability is a function of automation, and the relationship
  is close to linear. At half the assumed automation the ask roughly doubles;
  at a fifth it approaches a conventional working week.""")
