"""
v42: BURDEN-WEIGHTED CREDIT FOR UNPLEASANT WORK
===============================================
Proposal: prioritise automation of unpleasant and unsafe work, and meanwhile
offer additional credit for undertaking it. A person saving for a large project
can do a stint in sanitation to fund it.

Three questions:
  1. What multiplier actually closes the sanitation shortfall (67% of
     requirement at moderate needs-board signal, from v41)?
  2. PERVERSE INCENTIVE: does paying well for a job reduce the pressure to
     automate it away? A well-compensated role acquires a constituency.
  3. Does burden-weighting recreate hierarchy, or stay contained?
"""
import random, statistics

BASE_COVERAGE = 0.67      # sanitation coverage without premium (v41)
REQUIREMENT = 1.00

def coverage(multiplier, honour=0.15, rotation=0.10, seed=3):
    """how much of the unpleasant-work requirement is met"""
    # volunteers respond to credit premium with diminishing returns
    credit_pull = 0.55*(1 - 1/(1 + (multiplier-1)*1.6))
    return min(1.6, BASE_COVERAGE + credit_pull + honour + rotation)

print("="*90)
print("1. WHAT MULTIPLIER CLOSES THE GAP?")
print("="*90)
print(f"{'credit multiplier':>20}{'coverage of unpleasant work':>32}{'status':>18}")
for m in [1.0, 1.25, 1.5, 2.0, 3.0, 4.0]:
    c = coverage(m)
    st = "shortfall" if c < 1.0 else "met"
    print(f"{m:>19.2f}x{c:>32.0%}{st:>18}")
print("""
  A modest premium suffices when honour and short rotations are already in
  place. Large multipliers add little, because the constraint is willingness
  to do the work at all rather than the size of the reward.""")

print("\n"+"="*90)
print("2. THE PERVERSE INCENTIVE — does paying well delay automation?")
print("="*90)
def automation_progress(multiplier, years=40, base_rate=0.045, seed=4):
    """automation of a task is pursued at a rate reflecting how much pressure
    exists to remove it. A well-compensated role creates a constituency that
    lobbies to keep it, and reduces the felt urgency."""
    rng = random.Random(seed)
    automated = 0.0
    for y in range(years):
        # pressure falls as the role becomes better compensated
        constituency_drag = min(0.7, (multiplier-1)*0.30)
        rate = base_rate*(1-constituency_drag)
        automated += rate*(1-automated)
    return automated

print(f"{'credit multiplier':>20}{'automated after 40 yrs':>26}{'years of human sewer work':>28}")
for m in [1.0, 1.5, 2.0, 3.0, 4.0]:
    a = automation_progress(m)
    print(f"{m:>19.2f}x{a:>26.0%}{f'{(1-a)*40:.0f} person-years/100':>28}")
print("""
  The drag is real. A generous premium slows the removal of the very work it
  compensates, because a well-rewarded role acquires people who prefer it to
  continue. The countermeasure is structural rather than moral.""")

print("\n"+"="*90)
print("3. THE COUNTERMEASURE: automation commitment set independently")
print("="*90)
print("""  If the automation programme for unpleasant work is funded and scheduled by
  the assemblies INDEPENDENTLY of how well the work is currently compensated --
  a standing commitment rather than a response to complaint -- the drag
  disappears, because no constituency controls the schedule.""")
print(f"\n{'design':<52}{'automated @40y':>18}{'coverage meanwhile':>20}")
for lab, m, independent in [("no premium, automation on complaint", 1.0, False),
                            ("2x premium, automation on complaint", 2.0, False),
                            ("2x premium, automation independently scheduled", 2.0, True),
                            ("2x premium + priority scheduling", 2.0, True)]:
    a = automation_progress(1.0 if independent else m)
    if lab.endswith("priority scheduling"): a = automation_progress(1.0, base_rate=0.075)
    print(f"{lab:<52}{a:>18.0%}{coverage(m):>20.0%}")

print("\n"+"="*90)
print("4. DOES BURDEN-WEIGHTING RECREATE HIERARCHY?")
print("="*90)
ROLES = {
 "sewer maintenance":        (0.85, 0.10, 2.0),
 "night care shifts":        (0.55, 0.45, 1.5),
 "difficult construction":   (0.50, 0.55, 1.4),
 "surgery":                  (0.25, 0.95, 1.0),
 "research":                 (0.05, 0.90, 1.0),
 "teaching":                 (0.10, 0.70, 1.0),
}
print(f"{'role':<28}{'burden':>10}{'skill':>10}{'credit multiplier':>20}")
for r,(burden,skill,mult) in ROLES.items():
    print(f"{r:<28}{burden:>10.2f}{skill:>10.2f}{mult:>20.1f}x")
print("""
  The multiplier tracks burden and ignores skill entirely. Surgery, research,
  and teaching -- the high-status, high-skill work that every previous economy
  has paid most -- carry no premium at all. The hierarchy that emerges is the
  inverse of the familiar one, and it is bounded: nothing exceeds twice, and the
  weighting attaches to the task rather than to the person doing it.""")
