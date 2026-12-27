"""
v10: SHOCK RESILIENCE — does subsidiarity actually protect the guarantee?
=========================================================================
The essay claims local sourcing improves reliability because long supply chains
are where guarantees break. Diversification theory says the opposite: local
production concentrates risk; trade pools it. Given bistability (v5), a broken
guarantee is catastrophic. This test adjudicates.

Model: 10 regions, 100 years, monthly-ish resolution (annual for tractability).
Shock types (annual probabilities, magnitude as fraction of regional output):
  - local harvest failure (drought/flood/blight): common, regional
  - regional infrastructure failure: uncommon, regional
  - global supply chain disruption: hits only IMPORTED fraction
  - pandemic: global, hits labor-dependent output everywhere
Levers:
  - localism L: share of need met locally (1.0 = full autarky)
  - buffer B: months of stock held
  - mutual aid: surplus regions cover deficits (the planetary commons in action)
Outcome: guarantee-break years (region-years where need unmet after buffers+aid),
and resulting trust trajectory (using v5 asymmetric dynamics).
"""
import random, statistics

REGIONS = ["SSA","SouthAsia","EastAsia","SEAsia","MENA","Europe","RusCA","NorthAm","LatAm","Oceania"]
POP = [1200,2000,1650,700,550,745,240,380,660,45]
YEARS = 100
TRIALS = 40

# annual shock probabilities and severities
P_HARVEST, S_HARVEST = 0.12, (0.15, 0.45)   # regional crop failure
P_INFRA,   S_INFRA   = 0.04, (0.10, 0.30)
P_CHAIN,   S_CHAIN   = 0.06, (0.30, 0.80)   # applies to imported share only
P_PANDEMIC,S_PANDEMIC= 0.02, (0.10, 0.25)   # global, labor-dependent

def trial(localism, buffer_months, mutual_aid, seed):
    rng = random.Random(seed)
    buf = [buffer_months/12.0]*len(REGIONS)   # in years of need
    trust = [0.9]*len(REGIONS)
    breaks = 0; break_years_by_region=[0]*len(REGIONS)
    for y in range(YEARS):
        pandemic = rng.random() < P_PANDEMIC
        pan_sev = rng.uniform(*S_PANDEMIC) if pandemic else 0.0
        chain = rng.random() < P_CHAIN
        chain_sev = rng.uniform(*S_CHAIN) if chain else 0.0
        supply = []
        for i,_ in enumerate(REGIONS):
            local_out = localism
            imported  = 1.0 - localism
            loss = 0.0
            if rng.random() < P_HARVEST:
                loss += local_out * rng.uniform(*S_HARVEST)
            if rng.random() < P_INFRA:
                loss += local_out * rng.uniform(*S_INFRA)
            if chain:
                loss += imported * chain_sev
            loss += (local_out+imported) * pan_sev
            supply.append(max(0.0, 1.0 - loss))
        # buffers absorb
        deficits = []
        for i in range(len(REGIONS)):
            need = 1.0
            avail = supply[i] + buf[i]
            if avail >= need:
                buf[i] = min(buffer_months/12.0, avail-need)  # refill up to cap
                deficits.append(0.0)
            else:
                buf[i] = 0.0
                deficits.append(need-avail)
        # mutual aid: surpluses cover deficits (weighted by population)
        if mutual_aid:
            total_surplus = sum(max(0.0, supply[i]-1.0)*POP[i] for i in range(len(REGIONS)))
            total_deficit = sum(deficits[i]*POP[i] for i in range(len(REGIONS)))
            if total_deficit > 0:
                cover = min(1.0, total_surplus/total_deficit)
                deficits = [d*(1-cover) for d in deficits]
        for i in range(len(REGIONS)):
            if deficits[i] > 0.02:       # >2% shortfall = visible broken guarantee
                breaks += 1; break_years_by_region[i]+=1
                trust[i] = max(0.0, trust[i]-0.5*trust[i]*min(1,deficits[i]*10))
            else:
                trust[i] = min(1.0, trust[i]+0.03*(1-trust[i]))
    return breaks, statistics.mean(trust)

def sweep(label, mutual_aid, buffer_months):
    print(f"\n{label} (buffer {buffer_months} months, mutual aid {'ON' if mutual_aid else 'OFF'})")
    print(f"{'localism':>9}{'break region-yrs':>18}{'per region/century':>20}{'final trust':>13}")
    for L in [0.5, 0.7, 0.9, 1.0]:
        res = [trial(L, buffer_months, mutual_aid, s) for s in range(TRIALS)]
        b = statistics.mean(r[0] for r in res); t = statistics.mean(r[1] for r in res)
        print(f"{L:>9.0%}{b:>18.1f}{b/len(REGIONS):>20.1f}{t:>13.2f}")

print("="*72)
print("SHOCK RESILIENCE: does localism protect the guarantee?")
print("="*72)
sweep("A. No mutual aid", False, 3)
sweep("B. Mutual aid (planetary commons)", True, 3)
sweep("C. Mutual aid + deep buffers", True, 12)
sweep("D. Mutual aid + very deep buffers", True, 24)
