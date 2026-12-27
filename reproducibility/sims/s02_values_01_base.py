"""
v12: MEAN vs PRIORITARIAN — what does the index permit?
=======================================================
Tests whether the choice of aggregation rule changes which policies a society
adopts, and what happens to its worst-off over time.

Setup: 10,000 citizens with heterogeneous wellbeing (0-10). Each period the
assemblies choose among candidate policies. Each policy has a distributional
signature: who gains, who loses, by how much. The society picks whichever
policy scores best under its chosen objective:
   MEAN         : maximize average wellbeing
   MEDIAN       : maximize the middle
   PRIORITARIAN : maximize a concave transform (diminishing social value of
                  gains to the already-well-off) -- classic prioritarianism
   BOTTOM-DECILE: maximize the mean of the worst-off 10% (our proposed rule)
   MAXIMIN      : Rawlsian -- maximize the single worst-off person

Policies include a deliberately nasty one -- "Omelas": large gains to the many,
severe harm to a small minority -- to see which objectives permit it.
"""
import random, statistics
random.seed(5)

N = 10000
PERIODS = 60

def make_population():
    # realistic-ish skew: most people middling, a tail of deprivation
    pop = []
    for _ in range(N):
        w = random.gauss(6.2, 1.6)
        if random.random() < 0.12:      # structurally disadvantaged tail
            w -= random.uniform(1.5, 3.5)
        pop.append(max(0.2, min(10.0, w)))
    return pop

def bottom_decile_mean(pop):
    s = sorted(pop); k = max(1, len(s)//10)
    return statistics.mean(s[:k])

def objective(pop, rule):
    if rule == "MEAN":          return statistics.mean(pop)
    if rule == "MEDIAN":        return statistics.median(pop)
    if rule == "PRIORITARIAN":  return statistics.mean(w**0.5 for w in pop)   # concave
    if rule == "BOTTOM-DECILE": return bottom_decile_mean(pop)
    if rule == "MAXIMIN":       return min(pop)
    raise ValueError

# --- candidate policies -------------------------------------------------
def p_broad_growth(pop):
    """small gain to everyone (efficiency improvement)"""
    return [min(10, w + 0.10) for w in pop]

def p_targeted_floor(pop):
    """large gain to worst-off 15%, tiny cost to everyone else"""
    thr = sorted(pop)[int(N*0.15)]
    return [min(10, w + 0.9) if w <= thr else max(0.2, w - 0.05) for w in pop]

def p_omelas(pop):
    """large gain to 92%, severe harm to 8% -- the sacrifice policy"""
    out = []
    for w in pop:
        if random.random() < 0.08: out.append(max(0.2, w - 2.2))
        else:                      out.append(min(10, w + 0.45))
    return out

def p_elite_boost(pop):
    """gains concentrated in the already-flourishing top 30%"""
    thr = sorted(pop)[int(N*0.70)]
    return [min(10, w + 0.7) if w >= thr else w for w in pop]

def p_status_quo(pop):
    return list(pop)

POLICIES = [("broad growth", p_broad_growth), ("targeted floor", p_targeted_floor),
            ("OMELAS (sacrifice 8%)", p_omelas), ("elite boost", p_elite_boost),
            ("status quo", p_status_quo)]

def run(rule, periods=PERIODS, seed=5):
    random.seed(seed)
    pop = make_population()
    chosen = {}
    for _ in range(periods):
        best, best_score, best_pop = None, -1e9, None
        for name, fn in POLICIES:
            cand = fn(pop)
            sc = objective(cand, rule)
            if sc > best_score:
                best, best_score, best_pop = name, sc, cand
        chosen[best] = chosen.get(best, 0) + 1
        pop = best_pop
    return pop, chosen

print("="*92)
print("WHICH POLICIES DOES EACH OBJECTIVE CHOOSE? (60 periods)")
print("="*92)
print(f"{'objective':<15}{'mean':>7}{'median':>8}{'bottom10%':>11}{'worst':>7}{'gini':>7}   policy choices")
def gini(pop):
    s = sorted(pop); n = len(s); c = sum((i+1)*v for i, v in enumerate(s))
    return (2*c)/(n*sum(s)) - (n+1)/n

for rule in ["MEAN", "MEDIAN", "PRIORITARIAN", "BOTTOM-DECILE", "MAXIMIN"]:
    pop, chosen = run(rule)
    picks = ", ".join(f"{k} x{v}" for k, v in sorted(chosen.items(), key=lambda x: -x[1]))
    print(f"{rule:<15}{statistics.mean(pop):>7.2f}{statistics.median(pop):>8.2f}"
          f"{bottom_decile_mean(pop):>11.2f}{min(pop):>7.2f}{gini(pop):>7.3f}   {picks}")

print("\n" + "="*92)
print("THE OMELAS TEST: is the sacrifice policy ever chosen, and by whom?")
print("="*92)
base = make_population()
print(f"{'objective':<15}{'score: status quo':>19}{'score: OMELAS':>15}{'permits sacrifice?':>21}")
for rule in ["MEAN", "MEDIAN", "PRIORITARIAN", "BOTTOM-DECILE", "MAXIMIN"]:
    random.seed(99)
    om = p_omelas(base)
    s0, s1 = objective(base, rule), objective(om, rule)
    verdict = "YES — it scores better" if s1 > s0 else "no — blocked"
    print(f"{rule:<15}{s0:>19.4f}{s1:>15.4f}{verdict:>21}")

print("\n" + "="*92)
print("STAGNATION CHECK: does prioritising the floor block broad improvement?")
print("="*92)
for rule in ["MEAN", "BOTTOM-DECILE"]:
    pop, chosen = run(rule, periods=60)
    print(f"{rule:<15} final mean {statistics.mean(pop):.2f} | bottom10% {bottom_decile_mean(pop):.2f} "
          f"| worst {min(pop):.2f}")
