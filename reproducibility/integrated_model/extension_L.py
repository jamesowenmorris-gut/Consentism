"""
extension_L.py — does sustained war behave like a compound stressor, and does
a rotating volunteer force actually sustain itself over years?
==============================================================================
Section XVIII modelled a single campaign: casualties, territory, activation
delay, dispersal versus interception, all over weeks to months. Real
conflicts run for years, which raises two questions a single-campaign model
cannot answer.

M1: Section XII established that two simultaneous stressors can collapse a
    system that survives either alone. Does SUSTAINED WAR function as one
    of those stressors -- survivable by itself, but compounding dangerously
    with an ordinary second shock (an automation shortfall, a bad harvest)
    the way the justice system's compound-stress vulnerability did in
    Extension C?
M2. Section XVIII specifies "no professional caste... volunteers rotate,"
    with roughly 3% of the population trained. Does that stock actually
    sustain itself over years of attrition and rotation, or does the
    training pipeline fail to keep pace, leaving the defence force
    perpetually smaller than the level the original modelling found
    sufficient?

Both extend abm_core.py's validated IntegratedModel in the same pattern
JusticeIntegratedModel used, rather than building a disconnected new model.
"""
import numpy as np
from abm_core import IntegratedModel, calibrate_infra
import time

INFRA, _ = calibrate_infra(target_coverage=1.2)


class WarIntegratedModel(IntegratedModel):
    """Extends the validated base model with sustained external conflict:
    a persistent regional capacity cost (the material burden of war, which
    Section XVII already found is NOT the primary attack surface but still
    has real cost) plus a mobilised-volunteer stock that is drawn from the
    labour pool while active (civic disposition zeroed, exactly as
    JusticeIntegratedModel zeroed restrained agents' labour contribution)
    and subject to attrition and voluntary rotation."""
    def __init__(self, *a, war_severity=0.0, war_regions_frac=0.3,
                target_volunteer_frac=0.03, casualty_rate=0.008,
                rotation_rate=0.05, recruitment_ceiling=0.06, **kw):
        super().__init__(*a, **kw)
        n = self.n
        self.war_severity = war_severity
        self.war_regions = self.rng.choice(self.n_regions,
                                           size=max(1, int(self.n_regions * war_regions_frac)),
                                           replace=False)
        self.target_volunteer_frac = target_volunteer_frac
        self.casualty_rate = casualty_rate
        self.rotation_rate = rotation_rate
        self.recruitment_ceiling = recruitment_ceiling
        self.mobilised = np.zeros(n, dtype=bool)

        self.hist["volunteer_frac"] = []
        self.hist["cumulative_casualties"] = []
        self._casualties = 0

    def step(self, project_rate=0.02):
        if self.war_severity > 0:
            self.capacity_shock[:] = 0
            self.capacity_shock[self.war_regions] = self.war_severity
        else:
            self.capacity_shock[:] = 0

        current_frac = self.mobilised.mean()
        eligible = (~self.mobilised) & (self.civic > 0.4) & (self.trust > 0.4)
        if current_frac < self.target_volunteer_frac:
            n_needed = int((self.target_volunteer_frac - current_frac) * self.n * 0.3)
            idx = np.where(eligible)[0]
            if len(idx) > 0 and n_needed > 0:
                chosen = self.rng.choice(idx, size=min(n_needed, len(idx)), replace=False)
                self.mobilised[chosen] = True

        if self.war_severity > 0 and self.mobilised.any():
            mob_idx = np.where(self.mobilised)[0]
            casualties = self.rng.random(len(mob_idx)) < (self.casualty_rate * self.war_severity)
            self._casualties += casualties.sum()
            self.mobilised[mob_idx[casualties]] = False
        rotating_out = self.mobilised & (self.rng.random(self.n) < self.rotation_rate)
        self.mobilised[rotating_out] = False

        saved_civic = self.civic.copy()
        self.civic = np.where(self.mobilised, 0.0, self.civic)
        super().step(project_rate=project_rate)
        self.civic = saved_civic

        self.hist["volunteer_frac"].append(self.mobilised.mean())
        self.hist["cumulative_casualties"].append(self._casualties)


def run(months, seed, **kw):
    m = WarIntegratedModel(n=12000, n_regions=12, seed=seed, infra_per_agent=INFRA, **kw)
    m.run(months)
    return m


if __name__ == "__main__":
    print("="*94)
    print("SANITY CHECK")
    print("="*94)
    m = run(24, seed=1, trust_context="high-trust (Nordic-like)", war_severity=0.0)
    print(f"  no war, mature population, 24 months: trust {m.hist['mean_trust'][-1]:.3f}, "
          f"coverage {m.hist['coverage'][-1]:.2f}, volunteer frac {m.hist['volunteer_frac'][-1]:.2%}")

    print("\n"+"="*94)
    print("M1 — DOES SUSTAINED WAR BEHAVE LIKE A COMPOUND-STRESS VECTOR?")
    print("="*94)
    print("""
  Testing war alone, a second ordinary stressor alone (automation shortfall,
  matching Extension C's setup), and both together, over a multi-year
  horizon -- at a starting trust near Extension A/D's tipping boundary,
  where a compound effect has room to appear.
""")
    print("""
  First attempt started the population at trust 0.60 -- Extension A's
  boundary -- WITHOUT also correcting the diffusion rate, so the baseline
  itself (no war, no shortfall) already sat in the guaranteed-collapse zone
  at the default diffusion rate, and everything collapsed uninformatively.
  A war-severity scan then found that 0.30, intended as "moderate," was
  ALSO already catastrophic alone (trust collapsed to 0.010 by year 5 with
  nothing else going wrong), for the same reason: no stressor magnitude had
  been checked for survivability before being labelled moderate. Corrected
  by scanning severity against a NATURAL starting population (no artificial
  boundary placement) first: 0.10 is genuinely survivable over a decade
  (trust actually rises slightly), 0.15 collapses it. Using 0.10 as the
  survivable "war alone" condition below.
""")
    t0 = time.time()
    configs = [
        ("neither: baseline", dict(war_severity=0.0, infra_per_agent=INFRA)),
        ("war alone (severity 0.10, survivable per scan)", dict(war_severity=0.10, infra_per_agent=INFRA)),
        ("automation shortfall alone (-15%)", dict(war_severity=0.0, infra_per_agent=INFRA * 0.85)),
        ("BOTH: war + automation shortfall", dict(war_severity=0.10, infra_per_agent=INFRA * 0.85)),
    ]
    print(f"  {'scenario':<48}{'trust @3y':>12}{'trust @10y':>13}{'collapsed @10y?':>17}")
    for lab, kw in configs:
        r3, r10 = [], []
        for s in range(8):
            mm = WarIntegratedModel(n=10000, n_regions=12, seed=100 + s,
                                    trust_context="high-trust (Nordic-like)", **kw)
            mm.run(120)
            r3.append(mm.hist["mean_trust"][35])
            r10.append(mm.hist["mean_trust"][119])
        collapsed = sum(1 for t in r10 if t < 0.3)
        print(f"  {lab:<48}{np.mean(r3):>12.3f}{np.mean(r10):>13.3f}{collapsed:>14}/8")
    print(f"\n  ({time.time()-t0:.0f}s)")
    print("""
  Reading: if war alone and the automation shortfall alone are both
  survivable while the combination collapses most seeds, that reproduces
  Extension C's compound-stress pattern for a third, independent stressor
  -- sustained conflict is not a special case exempt from the architecture's
  general vulnerability to simultaneous shocks, it is another instance of it,
  and should be named as such in Section XVIII rather than analysed only on
  its own terms.""")

    print("\n"+"="*94)
    print("M2 — DOES THE VOLUNTEER FORCE SUSTAIN ITSELF OVER YEARS?")
    print("="*94)
    print("""
  First attempt used severity 0.30, which the M1 scan showed collapses
  trust to 0.010 by itself within five years -- meaning the declining
  volunteer share was not a rotation/attrition finding at all, just the
  recruitment-eligibility pool (trust > 0.4) collapsing along with
  everything else. Corrected to severity 0.10, survivable per the same
  scan, isolating what M2 actually intends to test: whether the volunteer
  stock sustains itself over a decade of war that is not itself collapsing
  the society around it.
""")
    print(f"\n  {'scenario':>36}{'volunteer frac @2y':>20}{'@5y':>10}{'@10y':>10}")
    for casualty, rotation, lab in [
        (0.004, 0.05, "low casualties, ordinary rotation"),
        (0.008, 0.05, "moderate casualties, ordinary rotation"),
        (0.016, 0.05, "heavy casualties, ordinary rotation"),
        (0.008, 0.10, "moderate casualties, high rotation"),
        (0.008, 0.02, "moderate casualties, low rotation"),
    ]:
        rs = []
        for s in range(6):
            mm = run(120, seed=200 + s, trust_context="high-trust (Nordic-like)",
                    war_severity=0.10, casualty_rate=casualty, rotation_rate=rotation)
            rs.append(mm.hist["volunteer_frac"])
        arr = np.array(rs)
        print(f"  {lab:>36}{arr[:,23].mean():>20.2%}{arr[:,59].mean():>10.2%}{arr[:,119].mean():>10.2%}")
    print("""
  Reading: the 3% figure Section XVIII treats as sufficient was derived
  from a single-campaign model with no attrition over time. If the stock
  stabilises near 3% across these years, that validates the "volunteers
  rotate" design as sustainable in practice, not just in principle. If
  casualties or low rotation drive it persistently below that level, the
  defence the essay describes may be smaller in year ten than the modelling
  it actually cites assumed, and that gap deserves a name.""")
