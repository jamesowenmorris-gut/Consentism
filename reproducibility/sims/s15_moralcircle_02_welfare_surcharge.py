"""v31b: welfare-weighted accounting — does a surcharge change what people eat,
or how animals are kept? Allowance cost = ecological footprint x welfare factor,
with the welfare factor democratically set and published SEPARATELY from the
biophysical figure, so the ethical judgement stays visible."""
SYSTEMS = {
 # system: (gha/kg biophysical, welfare factor)
 "intensive indoor poultry":      (0.016, 2.5),
 "free-range poultry":            (0.021, 1.2),
 "pasture poultry":               (0.026, 1.0),
 "intensive indoor pork":         (0.024, 2.6),
 "outdoor-reared pork":           (0.031, 1.2),
 "feedlot beef":                  (0.070, 2.2),
 "pasture beef (silvopasture)":   (0.095, 1.0),
 "farmed salmon (cage)":          (0.016, 1.9),
 "bivalves (rope-grown)":         (0.001, 1.0),
}
ALW_FOOD = 0.17*0.5   # founding-era allowance, food half

print("="*86)
print("WELFARE-WEIGHTED ALLOWANCE COST (founding era, food half of allowance)")
print("="*86)
print(f"{'production system':<32}{'biophysical':>13}{'welfare x':>11}{'charged':>10}{'kg/yr affordable':>19}")
for s,(g,w) in SYSTEMS.items():
    charged = g*w
    print(f"{s:<32}{g:>13.3f}{w:>11.1f}{charged:>10.3f}{ALW_FOOD/charged:>19.1f}")

print("\n"+"="*86)
print("WHAT THE SURCHARGE ACTUALLY CHANGES")
print("="*86)
pairs = [("intensive indoor poultry","pasture poultry"),
         ("intensive indoor pork","outdoor-reared pork"),
         ("feedlot beef","pasture beef (silvopasture)"),]
for a,b in pairs:
    ga,wa = SYSTEMS[a]; gb,wb = SYSTEMS[b]
    print(f"  {a:<30} -> {b}")
    print(f"     biophysical alone favours the intensive system by {gb/ga:>4.1f}x")
    print(f"     welfare-weighted, the extensive system is cheaper by {(ga*wa)/(gb*wb):>4.1f}x")
print("""
  A welfare surcharge barely changes how much animal produce a person can
  afford in total -- the allowance was already the binding constraint. What it
  changes decisively is WHICH systems are viable: without it, the biophysical
  figures actively favour intensive confinement, because cramming animals
  indoors uses less land and feed per kilogram. Ecological accounting alone
  therefore REWARDS cruelty. The surcharge is what stops the footprint logic
  driving production the wrong way.""")
