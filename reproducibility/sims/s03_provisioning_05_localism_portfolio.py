"""v11: The resilience frontier — optimal localism under different shock regimes.
Local shocks (drought/flood/blight/regional infra) favour DIVERSIFICATION.
Global shocks (war, deglobalization, chain collapse, pandemic) favour LOCALISM.
Sweep localism 0-100% in three worlds and find the minimum-break point."""
import random, statistics
REG=10; POP=[1200,2000,1650,700,550,745,240,380,660,45]; YEARS=100; TRIALS=60

def trial(L, regime, seed, buffer_m=12, headroom=0.19, aid=True):
    rng=random.Random(seed)
    ph,sh,pc,sc,pp,sp,pi = regime
    buf=[buffer_m/12]*REG; trust=[0.9]*REG; breaks=0
    for y in range(YEARS):
        pan = rng.random()<pp; pan_s = rng.uniform(*sp) if pan else 0
        chain = rng.random()<pc; ch_s = rng.uniform(*sc) if chain else 0
        supply=[]
        for i in range(REG):
            loss=0.0
            if rng.random()<ph: loss += L*rng.uniform(*sh)          # local shock
            if rng.random()<pi: loss += L*rng.uniform(0.10,0.30)    # local infra
            if chain:           loss += (1-L)*ch_s                  # global shock
            loss += pan_s
            supply.append(max(0.0,(1+headroom)*(1-loss)))
        defs=[];surp=[]
        for i in range(REG):
            av=supply[i]+buf[i]
            if av>=1.0: buf[i]=min(buffer_m/12,av-1.0); defs.append(0); surp.append(max(0,av-1.0-buf[i]))
            else: buf[i]=0; defs.append(1.0-av); surp.append(0)
        if aid:
            ts=sum(surp[i]*POP[i] for i in range(REG)); td=sum(defs[i]*POP[i] for i in range(REG))
            if td>0:
                cov=min(1,ts/td); defs=[d*(1-cov) for d in defs]
        for i in range(REG):
            if defs[i]>0.02: breaks+=1; trust[i]=max(0,trust[i]-0.5*trust[i]*min(1,defs[i]*10))
            else: trust[i]=min(1,trust[i]+0.03*(1-trust[i]))
    return breaks/REG, statistics.mean(trust)

REGIMES = {
 "1. CLIMATE-STRESSED WORLD (local shocks dominate)":
    (0.25,(0.25,0.65), 0.06,(0.30,0.60), 0.02,(0.10,0.25), 0.06),
 "2. FRACTURED WORLD (war/deglobalization; global shocks dominate)":
    (0.12,(0.15,0.45), 0.25,(0.50,0.95), 0.04,(0.10,0.30), 0.04),
 "3. MIXED WORLD (both elevated — the realistic case)":
    (0.20,(0.20,0.55), 0.15,(0.40,0.80), 0.03,(0.10,0.28), 0.05),
}
for name,rg in REGIMES.items():
    print(f"\n{name}")
    print(f"{'localism':>9}{'breaks/region/century':>23}{'final trust':>13}")
    best=(None,1e9)
    for L in [0.0,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1.0]:
        r=[trial(L,rg,s) for s in range(TRIALS)]
        b=statistics.mean(x[0] for x in r); t=statistics.mean(x[1] for x in r)
        mark=""
        if b<best[1]: best=(L,b)
        print(f"{L:>9.0%}{b:>23.2f}{t:>13.2f}")
    print(f"  => OPTIMUM: {best[0]:.0%} local")

print("\n" + "="*70)
print("ROBUSTNESS: which single setting survives ALL THREE worlds best?")
print("(you cannot know which world you will get — minimax regret)")
print("="*70)
print(f"{'localism':>9}{'climate':>10}{'fractured':>12}{'mixed':>9}{'WORST CASE':>13}")
rows=[]
for L in [0.0,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1.0]:
    vals=[]
    for rg in REGIMES.values():
        r=[trial(L,rg,s) for s in range(60)]
        vals.append(statistics.mean(x[0] for x in r))
    worst=max(vals); rows.append((L,worst))
    print(f"{L:>9.0%}{vals[0]:>10.2f}{vals[1]:>12.2f}{vals[2]:>9.2f}{worst:>13.2f}")
best=min(rows,key=lambda x:x[1])
print(f"\n=> MINIMAX-ROBUST SETTING: {best[0]:.0%} local (worst case {best[1]:.2f} breaks/region/century)")
