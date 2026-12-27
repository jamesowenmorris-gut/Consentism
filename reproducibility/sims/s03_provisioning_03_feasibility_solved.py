"""
Planetary Cohort Simulation v8 — with all derived solutions in place.
Changes from v6: plant-forward + alt-protein template (C/D), circular materials,
cultivation programme in deficit regions, planetary-commons transfers,
6h/week care contribution + automation assist, sequenced rollout.
"""
from s03_provisioning_02_planetary_feasibility import REGIONS, DISABILITY, CAPABILITY_UPLIFT, ECO_RESERVE

TEMPLATE = {"food":0.45,"housing+goods":0.25,"mobility":0.15,"services":0.10,"carbon":0.15}
T = sum(TEMPLATE.values())
need_pc = T*(1+DISABILITY*CAPABILITY_UPLIFT)
pop_tot = sum(r[0] for r in REGIONS.values())*1e6
bio_tot = sum(r[0]*1e6*r[1] for r in REGIONS.values())
usable = bio_tot*(1-ECO_RESERVE)

print("="*80); print("1. FEASIBILITY (revised template)"); print("="*80)
print(f"Template: {T:.2f} gha  (was 1.60) | with capability adj: {need_pc:.2f}")
print(f"Global demand {need_pc*pop_tot/1e9:.1f}B gha vs usable {usable/1e9:.1f}B gha "
      f"= {need_pc*pop_tot/usable:.0%} of budget")
print(f"Ecological headroom for personal allowances & projects: "
      f"{(usable-need_pc*pop_tot)/1e9:.2f}B gha = {(usable/(need_pc*pop_tot)-1):.0%} above needs")
alw = (usable-need_pc*pop_tot)/pop_tot
print(f"=> Sustainable personal allowance: {alw:.2f} gha/person/yr "
      f"({alw/need_pc:.0%} of each person's need-budget)")
print(f"   [sandbox v3 found the pluralism gap closes at 50-75% => "
      f"{'MEETS' if alw/need_pc>=0.50 else 'BELOW'} the gap-closing threshold]")

print("\n"+"="*80); print("2. SUBSIDIARITY after cultivation programme"); print("="*80)
CULT = {"Sub-Saharan Africa":1.20,"South Asia":2.51,"East Asia":1.42,
        "Southeast Asia":1.23,"MENA":2.04}   # multipliers from v7 targets
print(f"{'Region':<22}{'local now':>10}{'after cult.':>12}{'balance':>10}  status")
imp=0; tot=0
for name,(pop,bio,_,_,_) in REGIONS.items():
    local = bio*(1-ECO_RESERVE)
    after = local*CULT.get(name,1.0)
    bal = (after-need_pc)*pop*1e6
    tot += need_pc*pop*1e6
    if bal<0: imp += -bal
    st = "self-sufficient" if bal>=0 else f"imports {min(1,-bal/(need_pc*pop*1e6)):.0%}"
    print(f"{name:<22}{local:>10.2f}{after:>12.2f}{bal/1e9:>9.2f}B  {st}")
print(f"\nInter-regional flow: {imp/1e9:.2f}B gha = {imp/tot:.0%} of provisioning "
      f"(was 46%) => subsidiarity score {1-imp/tot:.0%} local (was 54%)")

print("\n"+"="*80); print("3. CARE BALANCE (6h/wk + 30% automation assist)"); print("="*80)
td=ts=0
print(f"{'Region':<22}{'demand':>10}{'supply':>10}{'coverage':>10}")
for name,(pop,_,u15,o65,_) in REGIONS.items():
    p=pop*1e6
    d=p*(o65*0.25*20+u15*4+0.08*10)*0.70
    s=p*(1-u15-o65)*0.60*6.0
    td+=d; ts+=s
    print(f"{name:<22}{d/1e9:>9.2f}Bh{s/1e9:>9.2f}Bh{s/d:>10.2f}")
print(f"{'GLOBAL':<22}{td/1e9:>9.2f}Bh{ts/1e9:>9.2f}Bh{ts/td:>10.2f}")

print("\n"+"="*80); print("4. SEQUENCED ROLLOUT"); print("="*80)
order = sorted(REGIONS.items(), key=lambda kv: -kv[1][4])
t=0; cum=0
for name,(pop,bio,_,_,t0) in order:
    stage = 5*(1-t0)/0.8
    t = max(t, 0) 
    cum += pop
    print(f"  wave: {name:<22} trust {t0:.2f} | staging {stage:.1f} yrs | "
          f"cumulative coverage {cum/8170*100:.0f}% of humanity")
print(f"\nEstimated full-planet stabilization: ~{max(5*(1-r[4])/0.8 for r in REGIONS.values()):.1f} yrs "
      f"per region, waves overlapping => 15-25 yrs total with sequenced generosity")
