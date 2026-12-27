"""
v13: HWI FAILURE MODES — Goodhart gaming and adaptive preferences
=================================================================

TEST A — GAMING: communities learn what the indicator rewards and optimise the
measure rather than the reality. Does periodic re-authoring (rotating indicator
panels) defeat this? Rotation resets gaming knowledge but costs comparability:
a freshly rotated panel has measurement noise and no trend history, so a society
that rotates constantly cannot see whether it is improving at all.

TEST B — ADAPTIVE PREFERENCES: people in long deprivation report contentment
(Sen, Nussbaum). Does the two-layer design (objective capabilities + subjective
reports) detect deprivation that a subjective-only index would miss -- and does
it also catch the inverse case (materially comfortable, inwardly wretched)?
"""
import random, statistics
random.seed(17)

# ---------------------------------------------------------------- TEST A
def test_gaming(rotation_years, years=80, learn_rate=0.055, noise_after_rotation=0.35):
    """
    true_wellbeing improves slowly with genuine effort.
    gaming_gap grows as communities learn the current panel (logistic learning),
    inflating measured HWI above truth. Rotation resets learned gaming to ~0
    but injects measurement noise and destroys trend continuity for a period.
    """
    true_w = 5.0
    gap = 0.0
    age = 0
    measured_series, true_series, blind_years = [], [], 0
    for y in range(years):
        # genuine improvement: assemblies respond to what the index shows.
        # if the index is inflated by gaming, real effort is misdirected:
        # effort goes to the gamed metric instead of the real problem.
        misdirection = gap / (gap + 1.0)          # 0 = honest, ->1 = fully gamed
        true_w += 0.06 * (1 - misdirection)
        # gaming learning curve on the current panel
        age += 1
        gap += learn_rate * (1 - gap/3.0) * min(1.0, age/4)
        # rotation
        if rotation_years and age >= rotation_years:
            age = 0
            gap *= 0.15                            # most gaming knowledge obsolete
            blind_years += 2                       # two years of unusable trend
        noise = random.gauss(0, noise_after_rotation if age <= 2 else 0.06)
        measured_series.append(true_w + gap + noise)
        true_series.append(true_w)
    final_gap = measured_series[-1] - true_series[-1]
    return dict(rotation=rotation_years, final_true=true_series[-1],
                final_measured=measured_series[-1], distortion=final_gap,
                blind_years=blind_years,
                trend_visible=years-blind_years)

print("="*90)
print("TEST A — GOODHART GAMING: does rotating the indicator panel defeat it?")
print("="*90)
print(f"{'rotation':>12}{'true HWI':>11}{'measured':>11}{'distortion':>12}{'blind yrs':>11}{'usable trend':>14}")
for rot in [0, 20, 10, 5, 3, 2]:
    r = test_gaming(rot)
    lab = "never" if rot == 0 else f"every {rot} yrs"
    print(f"{lab:>12}{r['final_true']:>11.2f}{r['final_measured']:>11.2f}"
          f"{r['distortion']:>12.2f}{r['blind_years']:>11}{r['trend_visible']:>14}")
print("\n(distortion = how far the published index overstates reality after 80 years;")
print(" blind yrs = years in which no reliable trend could be read)")

# ---------------------------------------------------------------- TEST B
print("\n" + "="*90)
print("TEST B — ADAPTIVE PREFERENCES: which index sees genuine deprivation?")
print("="*90)

N = 20000
def make_people():
    people = []
    for _ in range(N):
        # objective capability score 0-10 (health, housing, education, safety...)
        cap = max(0.2, min(10, random.gauss(6.5, 1.8)))
        # years spent in deprivation (only meaningful if cap is low)
        dep_years = random.choice([0, 0, 0, 2, 5, 12, 25]) if cap < 4.5 else 0
        # subjective report: tracks capability BUT adapts upward with duration
        # of deprivation (Sen/Nussbaum), plus独立 psychological variation
        adaptation = min(3.2, 0.18 * dep_years)
        subj = max(0.2, min(10, cap + adaptation + random.gauss(0, 1.1)))
        # inverse case: materially fine but inwardly wretched (isolation, meaninglessness)
        if cap > 6.5 and random.random() < 0.13:
            subj = max(0.2, subj - random.uniform(2.5, 4.5))
        # GROUND TRUTH: someone is genuinely badly off if either their real
        # capabilities are low OR their inner life is genuinely bad
        genuinely_bad = (cap < 4.0) or (subj < 4.0 and cap > 6.5)
        people.append((cap, subj, genuinely_bad, dep_years))
    return people

people = make_people()
truly_bad = [p for p in people if p[2]]
print(f"Population {N}, genuinely badly off: {len(truly_bad)} ({len(truly_bad)/N:.1%})")

def detection(index_fn, label, threshold_pct=0.20):
    """flag the worst threshold_pct by the index; how many genuinely bad are caught?"""
    scored = sorted(people, key=index_fn)
    flagged = scored[:int(N*threshold_pct)]
    caught = sum(1 for p in flagged if p[2])
    recall = caught/len(truly_bad)
    precision = caught/len(flagged)
    # who is missed?
    missed = [p for p in truly_bad if p not in set(flagged)]
    long_dep_missed = sum(1 for p in missed if p[3] >= 12)
    inner_missed = sum(1 for p in missed if p[0] > 6.5)
    print(f"{label:<34}{recall:>9.0%}{precision:>11.0%}{long_dep_missed:>22}{inner_missed:>18}")

print(f"\n{'index design':<34}{'recall':>9}{'precision':>11}{'long-deprived missed':>22}{'inner-misery missed':>18}")
detection(lambda p: p[1], "subjective only (satisfaction)")
detection(lambda p: p[0], "objective only (capabilities)")
detection(lambda p: min(p[0], p[1]), "two-layer: WORSE of the two")
detection(lambda p: (p[0]+p[1])/2, "two-layer: average of the two")

print("\n" + "="*90)
print("TEST B2 — the長 deprived specifically (12+ years of low capability)")
print("="*90)
long_dep = [p for p in people if p[3] >= 12]
if long_dep:
    print(f"count: {len(long_dep)}")
    print(f"  mean objective capability : {statistics.mean(p[0] for p in long_dep):.2f}")
    print(f"  mean subjective report    : {statistics.mean(p[1] for p in long_dep):.2f}  <-- adaptation")
    print(f"  gap (adaptation illusion) : "
          f"{statistics.mean(p[1] for p in long_dep)-statistics.mean(p[0] for p in long_dep):+.2f}")
    above = sum(1 for p in long_dep if p[1] >= 5.0)
    print(f"  reporting 'fine' (>=5/10) despite deprivation: {above} ({above/len(long_dep):.0%})")
