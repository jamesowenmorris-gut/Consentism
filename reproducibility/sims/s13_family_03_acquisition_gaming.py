"""v37: does having children to acquire housing actually pay?
Two candidate exploits:
  A. large household -> large dwelling (immediate)
  B. children leave, parents retain the large dwelling (delayed, ~25 years)
Plus: does a large household capture more ECOLOGICAL ALLOWANCE by pooling?"""
SPACE_PER_PERSON = 30   # m2 allocated per person, all households

print("="*86)
print("EXPLOIT A — 'have children, get a bigger house'")
print("="*86)
print(f"{'household':<34}{'dwelling m2':>13}{'m2 per person':>16}{'personal gain':>16}")
for kids in [0,1,2,4,8]:
    occ = 2+kids
    print(f"{f'couple + {kids} children':<34}{occ*SPACE_PER_PERSON:>13}{SPACE_PER_PERSON:>16}{'none':>16}")
print("""
  Allocation by composition holds space-per-person constant. The eight-bedroom
  house is not luxury; it is eight bedrooms for ten people, which is what two
  bedrooms are for two people. Nothing whatever is acquired for oneself.""")

print("\n"+"="*86)
print("EXPLOIT B — wait for the children to leave, keep the house")
print("="*86)
print(f"{'strategy':<40}{'crowded years':>16}{'m2/person after':>18}")
print(f"{'couple, no children':<40}{0:>16}{SPACE_PER_PERSON:>18}")
print(f"{'couple + 8 children, then empty nest':<40}{'~25':>16}{10*SPACE_PER_PERSON/2:>18.0f}")
print(f"""
  The delayed exploit is real: after roughly twenty-five years of raising eight
  children, two people occupy a dwelling sized for ten. Whether that is a
  rational acquisition strategy is another matter -- it costs a quarter century
  of one's life, and the reward arrives at about fifty.""")

print("\n"+"="*86)
print("DOES A LARGE HOUSEHOLD CAPTURE MORE ALLOWANCE?")
print("="*86)
ALW = 0.17
print(f"{'rule for childrens allowance':<46}{'household pool (10 people)':>28}")
print(f"{'full adult allowance from birth, parent-directed':<46}{10*ALW:>28.2f}")
print(f"{'child allowance held in trust for the child':<46}{2*ALW:>28.2f}")
print(f"{'child allowance scaled to childhood needs':<46}{2*ALW+8*ALW*0.25:>28.2f}")
print("""
  If children's allowances are directed by parents, a large household controls
  a large pooled budget -- a real acquisition route. If they are held for the
  child, the route closes entirely.""")

print("\n"+"="*86)
print("WHAT DOES DOWNSIZING RECOVER?")
print("="*86)
for uptake in [0.0,0.3,0.6,0.85]:
    retained = (1-uptake)
    print(f"  downsizing uptake {uptake:>4.0%}: {retained:>4.0%} of empty-nest households retain the large dwelling")
print("""
  Incentives cannot be compulsion here -- nobody is ever made to move. What
  they can do is make the smaller, warmer, cheaper-to-run home with the pick
  of locations more attractive than rattling around in a house built for ten.""")
