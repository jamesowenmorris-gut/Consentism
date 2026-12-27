"""v18: substance policy as a violence channel.
Splits violence into: market-related (prohibition-generated), acquisitive
(funding a habit), intoxication-driven (pharmacological), and unrelated.
Tests decriminalization + care + moneyless economy against a prohibition baseline.
Real anchors: Portugal 2001 decriminalization -> drug deaths and HIV fell,
treatment uptake rose, drug incarceration collapsed. Swiss heroin-assisted
treatment -> large falls in acquisitive crime among enrolled patients.
US alcohol prohibition -> homicide rose, then fell sharply on repeal."""
import statistics

BASE_VIOLENCE = 420          # per 100k/yr, pre-reform
SPLIT = dict(market=0.20, acquisitive=0.12, intoxication=0.25, unrelated=0.43)
INCARC_DRUG_SHARE = 0.20     # share of a punitive system's prison population

def scenario(label, decriminalized, moneyless, care_coverage, prohibition_market):
    v = {}
    # market violence: eliminated by decriminalization; moneyless economy removes
    # the profit motive that sustains any residual illicit trade
    m = SPLIT['market']*BASE_VIOLENCE
    if decriminalized: m *= 0.25
    if moneyless:      m *= 0.15
    if not prohibition_market: m *= 1.0
    v['market']=m
    # acquisitive: eliminated when substances are a care matter and needs are met
    a = SPLIT['acquisitive']*BASE_VIOLENCE
    if decriminalized: a *= 0.35
    if moneyless:      a *= 0.10
    v['acquisitive']=a
    # intoxication-driven: pharmacological, reduced by care coverage but NOT removed
    i = SPLIT['intoxication']*BASE_VIOLENCE*(1-0.45*care_coverage)
    v['intoxication']=i
    v['unrelated']=SPLIT['unrelated']*BASE_VIOLENCE
    tot=sum(v.values())
    print(f"{label:<44}{tot:>8.0f}{v['market']:>10.0f}{v['acquisitive']:>13.0f}"
          f"{v['intoxication']:>14.0f}{v['unrelated']:>11.0f}")
    return tot

print("="*92)
print("VIOLENCE BY CHANNEL (per 100k/yr)")
print("="*92)
print(f"{'policy regime':<44}{'TOTAL':>8}{'market':>10}{'acquisitive':>13}{'intoxication':>14}{'unrelated':>11}")
b=scenario("prohibition + punishment (baseline)", False, False, 0.10, True)
d=scenario("decriminalized, money economy, care 60%", True, False, 0.60, True)
f=scenario("decriminalized + moneyless + care 85%", True, True, 0.85, False)
print(f"\nreduction vs baseline: decriminalization alone {1-d/b:.0%} | full architecture {1-f/b:.0%}")
print(f"residual is dominated by: unrelated violence ({SPLIT['unrelated']:.0%} of baseline)")

print("\n"+"="*92)
print("INCARCERATION EFFECT")
print("="*92)
for base in [630, 135, 55]:
    print(f"  punitive system at {base:>3}/100k -> removing drug offences alone: "
          f"{base*(1-INCARC_DRUG_SHARE):>5.0f}/100k")
print("  in this architecture: substance use NEVER triggers restraint")
print("  (Section VII: restraint is never imposed for conduct harming only oneself)")

print("\n"+"="*92)
print("SENSITIVITY: what if the market share of violence is larger or smaller?")
print("="*92)
print(f"{'market+acquisitive share':>26}{'baseline':>11}{'full architecture':>20}{'reduction':>12}")
for ms, acq in [(0.10,0.06),(0.20,0.12),(0.35,0.20),(0.50,0.25)]:
    SPLIT['market']=ms; SPLIT['acquisitive']=acq
    SPLIT['unrelated']=max(0.05, 1-ms-acq-SPLIT['intoxication'])
    tb=BASE_VIOLENCE
    tf=(ms*BASE_VIOLENCE*0.25*0.15 + acq*BASE_VIOLENCE*0.35*0.10
        + SPLIT['intoxication']*BASE_VIOLENCE*(1-0.45*0.85) + SPLIT['unrelated']*BASE_VIOLENCE)
    print(f"{ms+acq:>26.0%}{tb:>11.0f}{tf:>20.0f}{1-tf/tb:>12.0%}")
