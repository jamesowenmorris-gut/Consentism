"""
v31: ANIMALS AND THE ARCHITECTURE — what the design implies without prohibiting
==============================================================================
The plant-forward template arrived on ecological grounds. This asks what the
economic architecture implies for animal use, given that:

  - the template guarantees only what is universalizable to 8 billion people
  - anything above the template draws on the PERSONAL ALLOWANCE
  - the allowance is thin in the founding era and grows with the dividend
  - there is no money, no price competition, and no profit from scale
  - all labour is voluntary

Computes: how much animal product a person can actually consume from their own
allowance across eras, and what the absence of market incentives implies for
intensive confinement.

Footprint figures approximate, from training knowledge: global hectares per kg
of product, including feed, land, and emissions.
"""
GHA_PER_KG = {
    "beef (pasture/feedlot avg)": 0.085,
    "lamb":                       0.075,
    "pork":                       0.028,
    "chicken":                    0.019,
    "farmed fish":                0.016,
    "eggs (per kg)":              0.014,
    "dairy milk (per litre)":     0.006,
    "bivalves (mussels/oysters)": 0.001,
    "legumes":                    0.003,
}
# allowance trajectory from v9 (gha/person/yr), share of need-budget in brackets
ERAS = {"Founding era (~2030)": 0.17, "Mid-dividend (~2075)": 0.37,
        "Late dividend (~2105)": 0.58, "Mature (~2125)": 0.72}

print("="*92)
print("HOW MUCH ANIMAL PRODUCE CAN A PERSON DRAW FROM THEIR OWN ALLOWANCE?")
print("(assuming HALF the personal allowance is spent on food preferences,")
print(" the rest on travel, projects, materials, and everything else)")
print("="*92)
hdr = f"{'product':<30}"
for e in ERAS: hdr += f"{e.split(' (')[0]:>18}"
print(hdr)
print(f"{'':<30}" + "".join(f"{'kg/year':>18}" for _ in ERAS))
for prod, gha in GHA_PER_KG.items():
    row = f"{prod:<30}"
    for e, alw in ERAS.items():
        kg = (alw*0.5)/gha
        row += f"{kg:>18.1f}"
    print(row)

print("\n"+"="*92)
print("IN CONTEXT: current consumption vs what the allowance permits")
print("="*92)
CURRENT = {"beef (pasture/feedlot avg)": 25, "pork": 32, "chicken": 35,
           "dairy milk (per litre)": 90, "eggs (per kg)": 10}
print(f"{'product':<30}{'rich-world avg kg/yr':>22}{'founding-era limit':>21}{'mature limit':>15}")
for prod, cur in CURRENT.items():
    g = GHA_PER_KG[prod]
    f0 = (0.17*0.5)/g; f1 = (0.72*0.5)/g
    print(f"{prod:<30}{cur:>22}{f0:>21.1f}{f1:>15.1f}")

print("""
Note: these are single-product ceilings — spending the entire food half of the
allowance on one item. A realistic mixed diet divides them further.""")

print("\n"+"="*92)
print("WHAT DRIVES INTENSIVE CONFINEMENT, AND WHETHER IT SURVIVES HERE")
print("="*92)
drivers = [
 ("price competition forcing cost minimisation", "absent — there are no prices and no competition"),
 ("scale economies rewarding density",           "absent — nothing is gained by producing more"),
 ("externalised environmental costs",            "absent — ecological caps internalise them by construction"),
 ("cheap labour with no alternative",            "absent — all labour is voluntary and everyone is provisioned"),
 ("consumer demand at low cost",                 "constrained — cost falls on the consumer's own allowance"),
]
for d, status in drivers:
    print(f"  {d:<46} {status}")
print("""
  Every economic driver of intensive animal agriculture is a feature of market
  production. None survives translation into this architecture. Confinement
  systems are not prohibited here; they are simply pointless, and nobody would
  volunteer to build or staff one.""")
