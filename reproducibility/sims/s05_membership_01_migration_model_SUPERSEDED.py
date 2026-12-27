"""
v14: THE WAGER — does attraction outcompete coercion?
=====================================================
Section V claims a non-coercive framework grows by being worth joining, and
accepts that some people remain unreachable. Both claims are testable as
population dynamics.

MODEL
Three population compartments:
  FRAMEWORK  - the attractive society
  POROUS     - communities apart from it, but in contact with the world
  SEALED     - communities that block outside information entirely

Each person has: awareness (knows the framework exists), and a community.
Movement is voluntary and driven by perceived wellbeing difference, damped by:
  - exit cost (resources, skills, housing on arrival)   -> funded welcome cuts this
  - irreversibility (fear of one-way doors)             -> re-entry rights cut this
  - social ties / belonging (people do not optimise alone)
  - adaptive preference (long-settled people under-perceive their own deprivation)

Awareness spreads by: contact at boundaries (the lit door), diaspora ties,
returnees, and trade. Sealed communities suppress it; sealing itself decays
slowly unless actively maintained, and is renewed each generation with some
probability of failure.

RIVAL SYSTEM (the comparison that matters):
  A COERCIVE state that forcibly integrates communities -- fast growth, but
  generates resistance (some flee into deeper sealing) and internal legitimacy
  loss modelled as a wellbeing penalty from enforcement.

Outputs: framework share over 200 years, unreachable fraction, and whether
coercion or attraction ends larger -- swept over how attractive the society is.
"""
import random, statistics

YEARS = 200
POP0 = 1_000_000

class World:
    def __init__(self, wb_framework, funded_welcome=True, reversible=True,
                 coercive=False, seed=1):
        self.rng = random.Random(seed)
        # compartments (counts)
        self.framework = POP0*0.02          # small seed: 2%
        self.porous    = POP0*0.78
        self.sealed    = POP0*0.20
        self.aware_porous = 0.25            # share of porous who know it exists
        self.aware_sealed = 0.01
        self.wb_f = wb_framework            # framework wellbeing (0-10)
        self.wb_p = 5.0                     # porous baseline
        self.wb_s = 5.2                     # sealed communities: cohesive, poorer
        self.funded = funded_welcome
        self.reversible = reversible
        self.coercive = coercive
        self.forced_total = 0

    def exit_friction(self):
        """probability damping on a person who wants to move"""
        f = 0.55                               # baseline inertia: ties, home, habit
        if not self.funded:  f += 0.30         # arriving destitute
        if not self.reversible: f += 0.15      # one-way door -> people stay put
        return min(0.97, f)

    def step(self):
        rng = self.rng
        # --- awareness dynamics ---
        # the lit door + diaspora + returnees; proportional to framework size
        pull = min(0.35, 0.02 + 0.5*(self.framework/(self.framework+self.porous+self.sealed)))
        self.aware_porous = min(0.995, self.aware_porous + pull*0.25*(1-self.aware_porous))
        # sealed communities suppress, but sealing sometimes fails generationally
        leak = 0.004 + (0.02 if rng.random() < 0.03 else 0.0)   # rare sealing failure
        self.aware_sealed = min(0.85, self.aware_sealed + leak*(1-self.aware_sealed))

        # --- voluntary movement ---
        friction = self.exit_friction()
        # adaptive preference: settled people under-perceive their deprivation
        perceived_gap_p = max(0.0, (self.wb_f - self.wb_p)) * 0.6
        perceived_gap_s = max(0.0, (self.wb_f - self.wb_s)) * 0.45   # stronger adaptation
        move_p = self.porous * self.aware_porous * (perceived_gap_p/10) * (1-friction) * 0.12
        move_s = self.sealed * self.aware_sealed * (perceived_gap_s/10) * (1-friction) * 0.12
        # some return (reversibility means real two-way flow)
        back = self.framework * (0.004 if self.reversible else 0.001)

        self.porous -= move_p; self.sealed -= move_s
        self.framework += move_p + move_s - back
        self.porous += back

        # --- coercive rival: forcible integration ---
        if self.coercive:
            seize_p = self.porous*0.02
            seize_s = self.sealed*0.012
            self.porous -= seize_p; self.sealed -= seize_s
            self.framework += seize_p + seize_s
            self.forced_total += seize_p + seize_s
            # resistance: some flee into deeper sealing; enforcement costs legitimacy
            flee = (seize_p+seize_s)*0.35
            self.framework -= flee*0.15
            self.sealed += flee*0.5
            self.porous  += flee*0.35
            self.wb_f = max(3.0, self.wb_f - 0.006)     # legitimacy erosion
            self.aware_sealed = max(0.0, self.aware_sealed - 0.002)  # hardened sealing

        # --- demography: births follow community, sealing renewed per generation ---
        for attr in ("framework","porous","sealed"):
            setattr(self, attr, getattr(self, attr)*1.002)

    def run(self, years=YEARS):
        for _ in range(years): self.step()
        tot = self.framework+self.porous+self.sealed
        return dict(framework=self.framework/tot, porous=self.porous/tot,
                    sealed=self.sealed/tot, unreachable=self.sealed*(1-self.aware_sealed)/tot,
                    forced=self.forced_total/tot, wb=self.wb_f)

print("="*88)
print("TEST 1 — HOW ATTRACTIVE MUST IT BE? (200 years, voluntary only)")
print("="*88)
print(f"{'framework wellbeing':>21}{'share after 200y':>19}{'still sealed':>15}{'unreachable':>14}")
for wb in [5.2, 5.5, 6.0, 6.5, 7.0, 8.0]:
    r = World(wb).run()
    print(f"{wb:>21.1f}{r['framework']:>19.1%}{r['sealed']:>15.1%}{r['unreachable']:>14.2%}")

print("\n" + "="*88)
print("TEST 2 — DO THE SECTION V MECHANISMS MATTER? (wellbeing 7.0)")
print("="*88)
print(f"{'design':>44}{'share after 200y':>19}{'unreachable':>14}")
for funded, rev, label in [(True,True,"funded welcome + repeated re-entry (as written)"),
                           (True,False,"funded welcome, one-way door only"),
                           (False,True,"re-entry allowed, but arrive destitute"),
                           (False,False,"neither (exit rights on paper only)")]:
    r = World(7.0, funded_welcome=funded, reversible=rev).run()
    print(f"{label:>44}{r['framework']:>19.1%}{r['unreachable']:>14.2%}")

print("\n" + "="*88)
print("TEST 3 — THE WAGER: attraction vs coercion, head to head")
print("="*88)
print(f"{'system':>34}{'share':>10}{'sealed':>9}{'unreachable':>13}{'people coerced':>16}{'final wb':>10}")
for wb in [6.0, 7.0, 8.0]:
    a = World(wb).run()
    c = World(wb, coercive=True).run()
    print(f"{('attraction (wb '+str(wb)+')'):>34}{a['framework']:>10.1%}{a['sealed']:>9.1%}"
          f"{a['unreachable']:>13.2%}{0.0:>16.1%}{a['wb']:>10.2f}")
    print(f"{('coercion  (wb '+str(wb)+')'):>34}{c['framework']:>10.1%}{c['sealed']:>9.1%}"
          f"{c['unreachable']:>13.2%}{c['forced']:>16.1%}{c['wb']:>10.2f}")

print("\n" + "="*88)
print("TEST 4 — WELLBEING-WEIGHTED OUTCOME: which system produces more flourishing?")
print("(coercion's larger population lives at lower wellbeing; who wins on total human good?)")
print("="*88)
print(f"{'wb':>5}{'attraction: share x wb':>25}{'coercion: share x wb':>23}{'winner':>12}")
for wb in [5.5, 6.0, 6.5, 7.0, 8.0]:
    a=World(wb).run(); c=World(wb, coercive=True).run()
    # outside-framework people live at ~5.0-5.2; weight the whole population
    a_tot = a['framework']*a['wb'] + (1-a['framework'])*5.1
    c_tot = c['framework']*c['wb'] + (1-c['framework'])*5.1
    win = "attraction" if a_tot>c_tot else "coercion"
    print(f"{wb:>5.1f}{a_tot:>25.3f}{c_tot:>23.3f}{win:>12}")

print("\n" + "="*88)
print("TEST 5 — TIME PATH: when does attraction overtake, if ever? (wb 7.0)")
print("="*88)
a=World(7.0); c=World(7.0, coercive=True)
print(f"{'year':>6}{'attraction share':>19}{'coercion share':>17}{'attr. wb':>10}{'coer. wb':>10}")
for y in range(1,201):
    a.step(); c.step()
    if y%40==0:
        ta=a.framework+a.porous+a.sealed; tc=c.framework+c.porous+c.sealed
        print(f"{y:>6}{a.framework/ta:>19.1%}{c.framework/tc:>17.1%}{a.wb_f:>10.2f}{c.wb_f:>10.2f}")
