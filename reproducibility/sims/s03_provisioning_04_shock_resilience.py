"""v10b: corrected — production carries headroom (the allowance layer), and
allowances act as the shock absorber: in a crisis, allowance capacity is
redirected to needs before any guarantee breaks. Tests graceful degradation."""
import random, statistics
from s03_provisioning_04_base import REGIONS, POP, YEARS, TRIALS, P_HARVEST,S_HARVEST,P_INFRA,S_INFRA,P_CHAIN,S_CHAIN,P_PANDEMIC,S_PANDEMIC

def trial(localism, buffer_months, mutual_aid, headroom, absorb, seed):
    rng=random.Random(seed)
    buf=[buffer_months/12.0]*len(REGIONS); trust=[0.9]*len(REGIONS)
    breaks=0; alw_suspended=0
    for y in range(YEARS):
        pan = rng.random()<P_PANDEMIC; pan_s = rng.uniform(*S_PANDEMIC) if pan else 0
        chain = rng.random()<P_CHAIN;  ch_s  = rng.uniform(*S_CHAIN) if chain else 0
        supply=[]
        for i in range(len(REGIONS)):
            cap = 1.0+headroom      # capacity = needs + allowance layer
            loss=0.0
            if rng.random()<P_HARVEST: loss += localism*rng.uniform(*S_HARVEST)
            if rng.random()<P_INFRA:   loss += localism*rng.uniform(*S_INFRA)
            if chain:                  loss += (1-localism)*ch_s
            loss += pan_s
            supply.append(max(0.0, cap*(1-loss)))
        deficits=[]; surpluses=[]
        for i in range(len(REGIONS)):
            avail = supply[i]+buf[i]
            if absorb and avail < 1.0+headroom and avail >= 1.0:
                alw_suspended += 1   # allowances pause; needs still met
            if avail>=1.0:
                buf[i]=min(buffer_months/12.0, avail-1.0)
                deficits.append(0.0); surpluses.append(max(0.0, avail-1.0-buf[i]))
            else:
                buf[i]=0.0; deficits.append(1.0-avail); surpluses.append(0.0)
        if mutual_aid:
            ts=sum(surpluses[i]*POP[i] for i in range(len(REGIONS)))
            td=sum(deficits[i]*POP[i] for i in range(len(REGIONS)))
            if td>0:
                cov=min(1.0, ts/td); deficits=[d*(1-cov) for d in deficits]
        for i in range(len(REGIONS)):
            if deficits[i]>0.02:
                breaks+=1; trust[i]=max(0.0,trust[i]-0.5*trust[i]*min(1,deficits[i]*10))
            else: trust[i]=min(1.0,trust[i]+0.03*(1-trust[i]))
    return breaks, statistics.mean(trust), alw_suspended

def sweep(label, mutual_aid, buffer_months, headroom, absorb=True):
    print(f"\n{label}")
    print(f"{'localism':>9}{'breaks/region/century':>23}{'final trust':>13}{'alw-pause yrs':>15}")
    for L in [0.5,0.7,0.9,1.0]:
        r=[trial(L,buffer_months,mutual_aid,headroom,absorb,s) for s in range(TRIALS)]
        b=statistics.mean(x[0] for x in r)/len(REGIONS)
        t=statistics.mean(x[1] for x in r); a=statistics.mean(x[2] for x in r)/len(REGIONS)
        print(f"{L:>9.0%}{b:>23.1f}{t:>13.2f}{a:>15.1f}")

print("="*74); print("CORRECTED: allowance layer as shock absorber"); print("="*74)
sweep("A. headroom 19% (today), buffer 3mo, aid ON", True, 3, 0.19)
sweep("B. headroom 19%, buffer 12mo, aid ON", True, 12, 0.19)
sweep("C. headroom 40% (mid-dividend era), buffer 12mo, aid ON", True, 12, 0.40)
sweep("D. headroom 40%, buffer 12mo, aid OFF (no commons)", False, 12, 0.40)
sweep("E. headroom 19%, buffer 12mo, NO absorption (rigid allowances)", True, 12, 0.19, absorb=False)

print("\n"+"="*74)
print("STRESS: severe climate era (harvest failure 2x more likely & severe)")
print("="*74)
import s03_provisioning_04_base as S
S.P_HARVEST = 0.25; S.S_HARVEST = (0.25, 0.65); S.P_CHAIN = 0.10
globals().update(dict(P_HARVEST=0.25, S_HARVEST=(0.25,0.65), P_CHAIN=0.10))
sweep("F. severe era: headroom 19%, buffer 12mo, aid ON", True, 12, 0.19)
sweep("G. severe era: headroom 19%, buffer 6mo, aid ON", True, 6, 0.19)
sweep("H. severe era: headroom 19%, buffer 6mo, aid OFF", False, 6, 0.19)
