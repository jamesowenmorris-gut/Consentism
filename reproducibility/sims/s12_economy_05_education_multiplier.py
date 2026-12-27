"""
v41: EDUCATION AS A LABOUR MULTIPLIER — and the skill-mix problem
================================================================
Universal education to the fullest extent of interest affects the labour
requirement through three channels, two favourable and one adverse.

  TALENT ALLOCATION — capability currently wasted by cost, credential barriers,
    discrimination, and geography is released. Hsieh et al. attributed a
    substantial share of US productivity growth 1960-2010 to exactly this,
    arising from removing barriers rather than from new technology.
  PRODUCTIVITY PER HOUR — better-trained people produce more per hour in
    skilled sectors, though the effect is small in some and large in others.
  SKILL-MIX DIVERGENCE — freely chosen interest need not match what a
    civilization requires. Existing societies produce graduate oversupply
    alongside acute shortages in trades and care.

Tested: does the net effect ease the survival frontier, and can a needs board
without wage signals allocate talent well enough?
"""
import random, statistics

REQ_BASE = 429     # h/capita/yr at feasible automation, undifferentiated hours

# sector: (share of requirement, productivity gain available from education,
#          natural interest share, unpleasantness)
SECTORS = {
 "care & clinical":            (0.36, 0.20, 0.22, 0.32),
 "education & commons":        (0.11, 0.30, 0.18, 0.10),
 "construction & maintenance": (0.12, 0.35, 0.09, 0.45),
 "engineering & energy":       (0.08, 0.55, 0.11, 0.35),
 "food & land":                (0.08, 0.40, 0.10, 0.35),
 "restoration & ecology":      (0.06, 0.45, 0.12, 0.25),
 "repair & circular systems":  (0.05, 0.35, 0.07, 0.30),
 "governance & audit":         (0.05, 0.25, 0.06, 0.15),
 "research & development":     (0.04, 0.70, 0.14, 0.05),
 "sanitation & difficult work": (0.05, 0.25, 0.01, 0.85),
}

def requirement(education=0.0, talent_release=0.0):
    """education: 0 = present-day skill levels, 1 = universal to full interest"""
    total = 0.0
    for s,(share, gain, _, _) in SECTORS.items():
        hours = REQ_BASE*share
        # productivity: education reduces hours needed in that sector
        hours *= (1 - gain*education*0.6)
        total += hours
    # talent allocation gain applies across the board
    total *= (1 - talent_release*0.18)
    return total

print("="*94)
print("1. DOES EDUCATION REDUCE THE REQUIREMENT?")
print("="*94)
print(f"{'scenario':<50}{'h/capita/yr':>16}{'hrs/wk at 50% band':>22}")
for lab, ed, tr in [("present-day education and access", 0.0, 0.0),
                    ("universal access, no talent barriers", 0.4, 0.6),
                    ("education to fullest interest", 0.8, 0.9),
                    ("as above, mature over generations", 1.0, 1.0)]:
    r = requirement(ed, tr)
    print(f"{lab:<50}{r:>16.0f}{r/0.505/48:>22.1f}")
print("""
  Education is a genuine labour multiplier: better capability means fewer hours
  for the same output. The effect is largest where knowledge compounds --
  engineering, research, restoration -- and smallest in care, which resists it
  because presence cannot be made more efficient.""")

print("\n"+"="*94)
print("2. THE SKILL-MIX PROBLEM — does free interest match what is needed?")
print("="*94)
def mix(signal_strength=0.0, seed=4):
    """signal_strength: how much needs-board information shifts educational choice"""
    rng=random.Random(seed)
    supply={}; total_interest=sum(v[2] for v in SECTORS.values())
    for s,(share,_,interest,_) in SECTORS.items():
        base = interest/total_interest
        # needs-board signal pulls choice toward under-supplied sectors
        pull = (share - base)*signal_strength
        supply[s] = max(0.0, base + pull)
    tot=sum(supply.values())
    supply={k:v/tot for k,v in supply.items()}
    shortfalls={s: supply[s]/SECTORS[s][0] for s in SECTORS}
    worst=min(shortfalls.items(), key=lambda x:x[1])
    return supply, shortfalls, worst

print(f"{'needs-board signal strength':>30}{'worst-supplied sector':>28}{'coverage':>12}")
for sig in [0.0, 0.3, 0.6, 0.85, 1.0]:
    _,sf,worst = mix(sig)
    print(f"{sig:>30.0%}{worst[0]:>28}{worst[1]:>12.0%}")
print("\n  detail at moderate signal strength (0.6):")
_,sf,_ = mix(0.6)
for s,c in sorted(sf.items(), key=lambda x:x[1]):
    flag = "  <-- shortfall" if c<0.85 else ("  surplus" if c>1.3 else "")
    print(f"    {s:<30}{c:>8.0%}{flag}")

print("\n"+"="*94)
print("3. THE ADVERSE CHANNEL — does education worsen the unpleasant residue?")
print("="*94)
print("""  Nobody's freely chosen interest is sanitation. Existing societies show
  graduate oversupply alongside shortages in exactly the work this architecture
  also finds hardest to staff, and a better-educated population has more
  attractive alternatives, not fewer.""")
_,sf,_ = mix(0.6)
print(f"\n{'sector':<32}{'unpleasantness':>16}{'coverage at signal 0.6':>24}")
for s,(share,_,_,unp) in sorted(SECTORS.items(), key=lambda x:-x[1][3])[:4]:
    print(f"  {s:<30}{unp:>16.2f}{sf[s]:>24.0%}")
print("""
  The pattern is unambiguous: the least pleasant work is the least chosen, and
  information alone does not fix it. What must close the gap is what Section XII
  already specifies -- honour, credit weighting, short rotations, and automation
  aimed deliberately at the worst jobs rather than the easiest ones.""")

print("\n"+"="*94)
print("4. COMPOUNDING: education accelerates the automation it depends on")
print("="*94)
print(f"{'education level':>22}{'R&D hours available':>22}{'automation growth/yr':>24}")
for ed,lab in [(0.0,"present day"),(0.5,"universal access"),(1.0,"to fullest interest")]:
    rd = REQ_BASE*SECTORS["research & development"][0]*(1+ed*1.8)
    growth = 0.006 + ed*0.012
    print(f"{lab:>22}{rd:>22.0f}{growth:>23.1%}")
print("""
  A society that educates everyone to the limit of their interest produces more
  research capacity, which accelerates the automation on which its labour
  arithmetic depends. The loop is favourable and slow, and it is the same loop
  that governs the restoration dividend.""")
