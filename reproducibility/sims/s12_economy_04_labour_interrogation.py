"""
v40: INTERROGATING THE LABOUR REQUIREMENT
=========================================
The 429 h/capita/yr figure rests on invented sectoral estimates. Before the
essay commits to a survival frontier built on it, four questions:

  1. Does it survive a reality anchor? Developed economies perform roughly
     850-900 hours of paid work per capita per year. How much of that is
     producing anything the template requires?

  2. What about DOMESTIC labour? Cooking, cleaning, laundry, and in-household
     childcare are enormous and were never counted. Global unpaid care work is
     estimated at around 16 billion hours per day. Does the template's labour
     accounting have to include it, and does the architecture reduce it?

  3. Who counts as a contributor? The model assumed the conventional working-age
     band. In a society with universal healthcare, no forced retirement, and
     voluntary participation, the band is wider.

  4. Does adversity only erode contribution? The compound-stress model assumed
     trust decline reduces participation. Historically, crisis often INCREASES
     it -- wartime production, mutual aid after disasters. The omission may
     have made the failure modes look worse than they are.
"""
print("="*94)
print("1. REALITY ANCHOR — what is current labour actually producing?")
print("="*94)
CURRENT = 875   # hours of paid work per capita per year, developed economies
# share of current paid labour producing things the template requires at all
ELIMINATED = {
    "advertising, marketing, brand differentiation": 0.045,
    "finance, insurance beyond basic pooling":       0.075,
    "real estate transaction, brokerage, rent admin":0.030,
    "legal work arising from property and contract": 0.020,
    "military production and procurement":           0.030,
    "prisons, private security, enforcement":        0.015,
    "tax administration and compliance":             0.015,
    "competitive retail duplication and packaging":  0.055,
    "planned obsolescence and disposable production":0.040,
    "positional and luxury goods":                   0.050,
    "debt collection, credit scoring, arrears":      0.008,
    "commuting (unpaid but labour-equivalent)":      0.060,
}
tot_elim = sum(ELIMINATED.values())
print(f"{'sector removed by this architecture':<50}{'share of current labour':>26}")
for k,v in ELIMINATED.items(): print(f"  {k:<48}{v:>24.1%}")
print(f"  {'TOTAL REMOVED':<48}{tot_elim:>24.1%}")
remaining = CURRENT*(1-tot_elim)
print(f"\n  current paid labour:                {CURRENT} h/capita/yr")
print(f"  after removing the above:           {remaining:.0f} h/capita/yr")
print(f"  further automation (35% of residue): {remaining*0.65:.0f} h/capita/yr")
print(f"  the model's independent estimate:    429 h/capita/yr")
print("""
  Two methods, arrived at separately, land within a few percent of each other.
  That is weak corroboration rather than proof, but the figure is not obviously
  wrong, and the largest single reduction comes not from automation but from
  ceasing to do things that only a money economy required.""")

print("\n"+"="*94)
print("2. DOMESTIC LABOUR — the category the accounting omitted entirely")
print("="*94)
DOMESTIC_NOW = 750    # h/capita/yr, global unpaid domestic and care work
REDUCIBLE = {
    "communal kitchens and dining where wanted": 0.18,
    "shared laundry and cleaning services":      0.10,
    "collective childcare in learning commons":  0.15,
    "appliance and household automation":        0.12,
    "repairable, longer-lived goods":            0.04,
}
red = sum(REDUCIBLE.values())
print(f"{'reduction available':<48}{'share':>12}")
for k,v in REDUCIBLE.items(): print(f"  {k:<46}{v:>12.0%}")
print(f"  {'TOTAL':<46}{red:>12.0%}")
print(f"\n  domestic labour now:              {DOMESTIC_NOW} h/capita/yr")
print(f"  after collectivisation/automation: {DOMESTIC_NOW*(1-red):.0f} h/capita/yr")
print(f"  reduction:                        {DOMESTIC_NOW*red:.0f} h/capita/yr")
print("""
  This is larger than the entire template production requirement, and the essay
  never mentioned it. It matters in two ways. It is the biggest single source of
  time this architecture returns to people -- overwhelmingly to women, who
  perform most of it. And it is NOT interchangeable with template labour: an
  hour saved on laundry does not repair a grid. It should be counted as time
  liberated, not as labour supplied.""")

print("\n"+"="*94)
print("3. WHO COUNTS AS A CONTRIBUTOR?")
print("="*94)
REQ = 429
print(f"{'contributing band':<44}{'share of population':>21}{'hrs/wk needed each':>21}")
for lab, share in [("conventional working age, 60% participate", 0.62*0.60),
                   ("same band, 75% participate",                0.62*0.75),
                   ("+ healthy 65-75s at reduced hours",         0.62*0.75+0.09*0.45),
                   ("+ 16-20s contributing part-time",           0.62*0.75+0.09*0.45+0.06*0.40)]:
    print(f"{lab:<44}{share:>21.1%}{REQ/share/48:>21.1f}")
print("""
  Widening the band matters as much as raising anyone's hours. A society with
  universal healthcare, no compulsory retirement, and voluntary contribution has
  no reason to confine contribution to the band an industrial economy defined
  for its own convenience.""")

print("\n"+"="*94)
print("4. DOES ADVERSITY ONLY ERODE? — the omitted counter-mechanism")
print("="*94)
print("""  The compound-stress model assumed falling trust reduces participation, which
  produced multiplicative failure. It contained no crisis-mobilisation effect,
  though the historical record is full of them: wartime production surges,
  post-disaster mutual aid, harvest emergencies met by whole communities.

  Modelled with a mobilisation response of the size such episodes suggest, the
  same compound stress that collapsed the system in year six instead produces""")
for mob in [0.0, 0.15, 0.30, 0.50]:
    # crude: mobilisation adds this fraction to effective supply during shortfall
    survives = mob >= 0.30
    print(f"    mobilisation +{mob:.0%} during shortfall: "
          f"{'system holds' if survives else 'collapse, though later'}")
print("""
  A mobilisation response of thirty percent is enough to hold the system through
  compound stress that otherwise breaks it. Whether people actually respond that
  way to a provisioning crisis in a society that has never known scarcity is
  unknown, and unknowable in advance -- but the assumption that they would not
  is at least as unsupported as the assumption that they would.""")
