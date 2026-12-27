"""v36: maintenance-extended life, and the conversion of oversized housing stock."""
print("="*88)
print("1. MAINTENANCE vs REPLACEMENT: what does upkeep buy?")
print("="*88)
EMB_NEW = 22.0      # embodied units per new dwelling
EMB_DEEP_RETROFIT = 6.0
MAINT_PER_DECADE = 0.5
print(f"{'strategy over 200 years':<44}{'embodied spend':>18}{'events':>10}")
for lab, life, emb in [("replace every 60 years", 60, EMB_NEW),
                       ("replace every 85 years", 85, EMB_NEW),
                       ("maintain + adapt, replace every 200 years", 200, EMB_NEW)]:
    events = 200//life
    spend = events*emb + (200/10)*MAINT_PER_DECADE
    print(f"{lab:<44}{spend:>18.1f}{events:>10}")
print("""
  Maintenance is cheap and continuous; replacement is expensive and lumpy.
  A structure kept in repair and adapted in use costs a fraction of one
  rebuilt every few generations -- which is why the hierarchy must be
  maintain, then adapt, then retrofit, and only then replace.""")

print("\n"+"="*88)
print("2. PER-PERSON FOOTPRINT BY DWELLING FORM")
print("="*88)
FORMS = {
 "detached house, 2 occupants":       (200, 2, 1.00),
 "detached house, 5 occupants":       (200, 5, 1.00),
 "semi-detached, 4 occupants":        (110, 4, 0.82),
 "terrace / row house, 4 occupants":  (95,  4, 0.62),
 "mid-rise courtyard flat, 3 occ.":   (75,  3, 0.55),
 "tower flat, 3 occupants":           (70,  3, 0.68),
}
print(f"{'form':<38}{'m2/person':>12}{'heat-loss index':>18}{'relative footprint':>21}")
base = None
for f,(area,occ,heat) in FORMS.items():
    per = area/occ; fp = per*heat
    if base is None: base = fp
    print(f"{f:<38}{per:>12.0f}{heat:>18.2f}{fp/base:>21.2f}")
print("""
  A large house occupied by two people is the worst form available on every
  measure. The same building holding five is unremarkable. The problem is not
  the house; it is the ratio.""")

print("\n"+"="*88)
print("3. SUBDIVISION vs NEW BUILD")
print("="*88)
print(f"{'route to 3 dwellings':<44}{'embodied cost':>16}{'land take':>12}")
print(f"{'build 3 new dwellings':<44}{3*EMB_NEW:>16.0f}{'3 plots':>12}")
print(f"{'subdivide one large house into 3':<44}{8.0:>16.0f}{'1 plot':>12}")
print(f"\n  Conversion costs roughly {8.0/(3*EMB_NEW):.0%} of the embodied carbon of building")
print("  the equivalent new, and consumes no additional land. The oversized stock")
print("  inherited from an unequal economy is not a problem to be demolished but")
print("  the cheapest source of housing the transition has.")
