"""v19: engineered safer psychoactives — how good must they be, and how widely
adopted, to matter? Substitution is VOLUNTARY, so uptake depends on whether the
alternatives are genuinely preferred. Residual intoxication-driven violence from
v18 = 65 per 100k/yr after care coverage."""
RESIDUAL = 65.0     # intoxication-driven violence per 100k/yr, post-care
print("="*84)
print("SUBSTITUTION EFFECT on intoxication-driven violence (65/100k/yr residual)")
print("="*84)
print(f"{'voluntary uptake':>18}" + "".join(f"{h:>15.0%} safer" for h in [0.4,0.7,0.9]))
for up in [0.20, 0.40, 0.60, 0.80]:
    row=f"{up:>18.0%}"
    for h in [0.4,0.7,0.9]:
        row += f"{RESIDUAL*(1-up*h):>21.0f}"
    print(row)
print("\n(columns: how much less aggression-inducing the substitute is per user)")

print("\n"+"="*84)
print("WHAT DRIVES UPTAKE? — the architecture's structural advantages")
print("="*84)
print("""  1. No profit motive. Commercial alcohol revenue concentrates in heavy users;
     a moneyless system has no incentive to maximise consumption, and can
     develop for LOW harm rather than high engagement.
  2. Iron law of prohibition reversed. Legal, non-market supply removes the
     pressure toward ever-higher potency that illegality creates.
  3. Care-embedded supply. Substances reach people inside a health relationship,
     where substitution can be offered, explained, and supported.
  4. Needs board. 'Safer psychoactives' becomes a research project the
     democratic layer can fund directly.""")

print("\n"+"="*84)
print("CAUTIONARY CASE — engineered substitutes can be WORSE")
print("="*84)
print("""  Synthetic cannabinoids ('spice') were designed as cannabis substitutes and
  proved far more dangerous: full agonists at CB1 with no ceiling, causing
  psychosis, seizures, and deaths that natural cannabis does not.
  Lesson: novel molecules carry novel risks, and 'engineered safer' is a
  hypothesis requiring decades of evidence, not a design assumption.""")

print("\n"+"="*84)
print("HOW MUCH IS CHEMISTRY, HOW MUCH IS CULTURE?")
print("="*84)
print("""  MacAndrew & Edgerton's cross-cultural work found drunken comportment varies
  enormously between societies drinking comparable amounts -- aggression while
  intoxicated is substantially learned expectancy, not pure pharmacology.
  Implication: a safer molecule addresses part of the channel; the rest belongs
  to culture, and culture is not engineered from a laboratory.""")
