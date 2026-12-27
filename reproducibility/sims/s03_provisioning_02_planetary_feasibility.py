"""
Planetary Cohort Simulation v6 — The Attractive Society at Earth scale
======================================================================
Method: population-weighted regional cohorts (the approach of climate IAMs),
NOT 8 billion individual agents. Data: approximate real-world figures from
training knowledge (~2024): UN population, age structure, WHO disability
prevalence, Global Footprint Network biocapacity (global hectares, gha).
All figures approximate; results are structural findings, not forecasts.

Tests at planetary scale:
 1. FEASIBILITY  - does a thriving-template of X gha/person fit Earth's budget?
 2. SUBSIDIARITY - which regions provision locally; how much must flow between?
 3. CARE BALANCE - do creditable volunteer hours cover care demand?
 4. TRUST ROLLOUT- staged opening per region given different scarcity scars.
"""
import math

# region: (pop_millions, biocap_gha_pc, pct_under15, pct_over65, init_trust)
# biocapacity per capita ~GFN 2022; trust proxied by current need-security.
REGIONS = {
    "Sub-Saharan Africa":  (1200, 1.20, 0.42, 0.03, 0.15),
    "South Asia":          (2000, 0.42, 0.25, 0.07, 0.20),
    "East Asia":           (1650, 0.92, 0.15, 0.15, 0.45),
    "Southeast Asia":      ( 700, 1.15, 0.24, 0.08, 0.30),
    "MENA":                ( 550, 0.55, 0.30, 0.05, 0.25),
    "Europe":              ( 745, 3.00, 0.16, 0.20, 0.60),
    "Russia+Central Asia": ( 240, 4.50, 0.24, 0.11, 0.40),
    "North America":       ( 380, 4.80, 0.18, 0.17, 0.55),
    "Latin America":       ( 660, 5.20, 0.23, 0.10, 0.30),
    "Oceania":             (  45,10.50, 0.22, 0.13, 0.60),
}
DISABILITY = 0.16          # WHO: ~16% live with significant disability
CAPABILITY_UPLIFT = 0.25   # extra provision share for disabled persons

# Thriving-template ecological cost (gha/person/yr), assuming decarbonized
# energy (carbon component collapses from ~1.6 to residual ~0.2):
#   food 0.80 | housing+goods 0.35 | mobility 0.15 | services+edu 0.10 | carbon residual 0.20
TEMPLATE_COMPONENTS = {"food":0.80,"housing+goods":0.35,"mobility":0.15,
                       "services":0.10,"carbon residual":0.20}
TEMPLATE = sum(TEMPLATE_COMPONENTS.values())   # = 1.60 gha/person

ECO_RESERVE = 0.20  # share of biocapacity reserved for wild nature & enclaves

def feasibility():
    total_pop = sum(r[0] for r in REGIONS.values())*1e6
    total_bio = sum(r[0]*1e6*r[1] for r in REGIONS.values())
    usable = total_bio*(1-ECO_RESERVE)
    print(f"Global population: {total_pop/1e9:.2f} B | biocapacity: {total_bio/1e9:.1f} B gha")
    print(f"Usable after {ECO_RESERVE:.0%} nature/enclave reserve: {usable/1e9:.1f} B gha")
    print(f"Max feasible template: {usable/total_pop:.2f} gha/person")
    need_pc = TEMPLATE*(1+DISABILITY*CAPABILITY_UPLIFT)
    print(f"Template (decarbonized): {TEMPLATE:.2f} +capability adj -> {need_pc:.2f} gha/person")
    print(f"Global demand: {need_pc*total_pop/1e9:.1f} B gha  ({need_pc*total_pop/usable:.0%} of usable)")
    print(f"[Reference: today's actual mean footprint ~2.6 gha/person = "
          f"{2.6*total_pop/usable:.0%} of usable -- the overshoot we inherit]")
    return need_pc

def subsidiarity(need_pc):
    print(f"\n{'Region':<22}{'pop(M)':>7}{'need':>7}{'local':>7}{'balance':>9}  status")
    total_need=total_import=0
    rows=[]
    for name,(pop,bio,_,_,_) in REGIONS.items():
        need = pop*1e6*need_pc
        local = pop*1e6*bio*(1-ECO_RESERVE)
        bal = local-need
        total_need += need
        if bal<0: total_import += -bal
        status = "self-sufficient" if bal>=0 else f"imports {min(1,-bal/need):.0%} of need"
        rows.append((name,pop,need_pc,bio*(1-ECO_RESERVE),bal,status))
        print(f"{name:<22}{pop:>7}{need_pc:>7.2f}{bio*(1-ECO_RESERVE):>7.2f}{bal/1e9:>8.2f}B  {status}")
    print(f"\nInter-regional flow required: {total_import/1e9:.2f} B gha = "
          f"{total_import/total_need:.0%} of all provisioning (subsidiarity score: "
          f"{1-total_import/total_need:.0%} met locally)")

def care_balance():
    print(f"\n{'Region':<22}{'care demand':>12}{'volunteer supply':>17}{'ratio':>7}")
    for name,(pop,_,u15,o65,_) in REGIONS.items():
        p=pop*1e6
        # weekly hours: elderly support (25% of 65+ x20h) + non-parental child
        # care share (u15 x4h) + non-elderly disabled support (8% x10h)
        demand = p*(o65*0.25*20 + u15*4 + 0.08*10)
        adults = p*(1-u15-o65)
        supply = adults*0.60*3.0   # 60% participate, 3h/week credited care
        print(f"{name:<22}{demand/1e9:>10.2f}Bh{supply/1e9:>15.2f}Bh{supply/demand:>7.2f}")

def rollout():
    print(f"\n{'Region':<22}{'init trust':>10}{'stable at (yrs)':>16}")
    for name,(pop,_,_,_,t0) in REGIONS.items():
        # from v5 dynamics: stabilization time scales with trust deficit;
        # staged opening pace ~ proportional to (1-t0); calibrated to v5:
        yrs = 5*(1-t0)/(1-0.2)   # v5: trust 0.2 stabilized with 5-yr staging
        print(f"{name:<22}{t0:>10.2f}{max(1.0,yrs):>16.1f}")

print("="*78); print("1. PLANETARY FEASIBILITY"); print("="*78)
need_pc = feasibility()
print("\n"+"="*78); print("2. SUBSIDIARITY: LOCAL vs IMPORTED PROVISION"); print("="*78)
subsidiarity(need_pc)
print("\n"+"="*78); print("3. CARE-HOURS BALANCE (weekly)"); print("="*78)
care_balance()
print("\n"+"="*78); print("4. TRUST ROLLOUT BY REGION (staged opening)"); print("="*78)
rollout()
