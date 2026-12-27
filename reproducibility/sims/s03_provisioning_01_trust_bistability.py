"""v5: Overclaiming / hoarding test.
Question: does guaranteed supply extinguish hoarding fast enough that
declaration-based provisioning (no audits, no means tests) stays stable?

Model:
- Each agent has a trust level T in [0,1]: belief that supply is guaranteed.
- Declared need = true need * (1 + hoard_factor * (1 - T)).
  (Low trust -> overclaim as insurance. Scarcity psychology.)
- Trust dynamics: every month requests are fully met, T rises toward 1
  (rate LEARN_UP). Any month of shortfall, T crashes (rate LEARN_DOWN >> up)
  -- trust is built slowly, destroyed quickly (asymmetry from behavioral lit).
- A fixed share of agents are incorrigible overclaimers (never trust).
- System capacity = HEADROOM * true aggregate need. If declared > capacity,
  everyone is rationed pro-rata -> shortfall -> trust crashes -> more
  overclaiming: the death spiral we are testing for.
- Anti-spiral mechanism per our design: declarations above a statistical
  norm (PCTL of declarations) are not denied but routed to the neutral
  assessment channel, which fulfills them with delay -> they don't count
  against same-month capacity. (No accusation, no audit; just scheduling.)

Sweep: initial trust (post-scarcity society starts scarred), headroom,
incorrigible share, with and without the norm-routing mechanism.
"""
import random, statistics

N = 3000
MONTHS = 240
HOARD_FACTOR = 1.5      # a fully distrusting agent claims 2.5x true need
LEARN_UP = 0.03         # slow trust building
LEARN_DOWN = 0.5        # fast trust destruction
NORM_PCTL = 0.95        # declarations above 95th percentile get delay-routed

def run(init_trust, headroom, incorrigible_share, norm_routing, seed=3):
    random.seed(seed)
    true_need = [random.uniform(0.8, 1.2) for _ in range(N)]
    trust = [init_trust]*N
    incorr = [random.random() < incorrigible_share for _ in range(N)]
    capacity = sum(true_need) * headroom
    shortfall_months = 0
    overshoot = []   # declared/true ratio over time
    for m in range(MONTHS):
        declared = []
        for i in range(N):
            t = 0.0 if incorr[i] else trust[i]
            declared.append(true_need[i] * (1 + HOARD_FACTOR*(1-t)))
        if norm_routing:
            cut = sorted(declared)[int(N*NORM_PCTL)]
            immediate = [min(d, cut) for d in declared]
        else:
            immediate = declared
        total = sum(immediate)
        met_ratio = min(1.0, capacity/total)
        shortfall = met_ratio < 0.999
        if shortfall: shortfall_months += 1
        for i in range(N):
            if incorr[i]: continue
            if shortfall:
                trust[i] = max(0.0, trust[i] - LEARN_DOWN*trust[i]*(1-met_ratio)*10)
            else:
                trust[i] = min(1.0, trust[i] + LEARN_UP*(1-trust[i]))
        overshoot.append(sum(declared)/sum(true_need))
    return dict(shortfall_months=shortfall_months,
                final_overshoot=statistics.mean(overshoot[-12:]),
                peak_overshoot=max(overshoot),
                stable=shortfall_months < MONTHS*0.05)

def show(label, r):
    tag = "STABLE" if r["stable"] else "SPIRAL/UNSTABLE"
    print(f"{label:<58} {tag:>15} | shortfall months: {r['shortfall_months']:>3} | claims peak {r['peak_overshoot']:.2f}x -> settle {r['final_overshoot']:.2f}x true need")

print("--- Post-scarcity launch: population scarred by scarcity (initial trust 0.2) ---")
for hr in [1.3, 1.6, 2.0]:
    show(f"headroom {hr:.1f}x, 5% incorrigible, norm-routing ON",  run(0.2, hr, 0.05, True))
    show(f"headroom {hr:.1f}x, 5% incorrigible, norm-routing OFF", run(0.2, hr, 0.05, False))
print("\n--- Stress: high incorrigible share, norm-routing ON ---")
for inc in [0.05, 0.15, 0.30]:
    show(f"headroom 1.6x, {int(inc*100)}% incorrigible", run(0.2, 1.6, inc, True))
print("\n--- Mature society (initial trust 0.9), thin headroom ---")
for hr in [1.15, 1.3]:
    show(f"headroom {hr:.2f}x, 5% incorrigible, norm-routing ON", run(0.9, hr, 0.05, True))

# --- v5b: staged rollout escape path ---
def run_staged(headroom, stage_months, seed=3):
    """Open provisioning category by category: in early stages only a fraction
    of need is declarable, so even scarred-population claims fit inside capacity.
    Trust builds on the delivered categories before the next opens."""
    random.seed(seed)
    true_need=[random.uniform(0.8,1.2) for _ in range(N)]
    trust=[0.2]*N; incorr=[random.random()<0.05 for _ in range(N)]
    capacity=sum(true_need)*headroom
    shortfall_months=0; series=[]
    for m in range(MONTHS):
        open_frac = min(1.0, 0.25 + 0.75*(m/stage_months)) if stage_months>0 else 1.0
        declared=[]
        for i in range(N):
            t=0.0 if incorr[i] else trust[i]
            declared.append(true_need[i]*open_frac*(1+HOARD_FACTOR*(1-t)))
        total=sum(declared); met=min(1.0,capacity/total)
        sf = met<0.999
        if sf: shortfall_months+=1
        for i in range(N):
            if incorr[i]: continue
            trust[i]= max(0.0,trust[i]-LEARN_DOWN*trust[i]*(1-met)*10) if sf else min(1.0,trust[i]+LEARN_UP*(1-trust[i]))
        series.append(sum(declared)/ (sum(true_need)*open_frac))
    return dict(shortfall_months=shortfall_months, settle=statistics.mean(series[-12:]),
                stable=shortfall_months<MONTHS*0.05)

print("\n--- Escape path: staged rollout, scarred population (trust 0.2) ---")
for hr,sm in [(1.3,36),(1.3,60),(1.6,36),(1.15,60)]:
    r=run_staged(hr,sm)
    tag="STABLE" if r["stable"] else "SPIRAL"
    print(f"headroom {hr:.2f}x, full opening over {sm} months: {tag:>7} | shortfall months {r['shortfall_months']:>3} | claims settle {r['settle']:.2f}x")
