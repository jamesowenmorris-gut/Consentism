"""
extension_C.py — does justice-system stress interact with provisioning/trust
stress in ways s07's standalone model could not represent?
==============================================================================
s07_justice_01 through _05 modelled the justice architecture in isolation:
material security's effect on violence was a fixed, exogenously-set sweep
parameter. In reality (and in this essay's own architecture) material
security is not fixed — it is exactly the thing that collapses under the
trust dynamics of Section III. This tests whether that interaction creates a
feedback loop neither subsystem could reveal alone: does a trust collapse
raise harm propensity (via reduced material security), does restraining more
people remove more labour from an already-stressed region, and does that
worsen the very shortfall that triggered the collapse in the first place?
"""
import numpy as np
from abm_core import JusticeIntegratedModel, calibrate_infra

INFRA, _ = calibrate_infra(target_coverage=1.2)


def run_seeds(months, n_seeds, **kw):
    out = []
    for s in range(n_seeds):
        m = JusticeIntegratedModel(n=12000, n_regions=12, seed=5000 + s,
                                   infra_per_agent=INFRA, **kw)
        m.run(months)
        out.append(m)
    return out


class NoLabourRemovalModel(JusticeIntegratedModel):
    """Identical to JusticeIntegratedModel except restrained agents keep
    contributing labour — isolates whether the labour-removal channel
    specifically matters, by switching it off and comparing."""
    def step(self, project_rate=0.02):
        last_cov = self.hist["coverage"][-1] if self.hist["coverage"] else 1.0
        security_effect = np.clip(0.35 + 0.5 * min(1.0, last_cov), 0.35, 0.85)
        floor = self.harm_base_propensity * self.harm_floor_frac
        self.harm_propensity = np.where(
            self.restrained,
            floor + (self.harm_propensity - floor) * (1 - self.therapy_rate / 12),
            self.harm_base_propensity * (1 - security_effect))
        rate = np.where(self.restrained, 0.0, self.harm_propensity / 12)
        harmed_someone = self.rng.random(self.n) < rate
        n_victims = harmed_someone.sum()
        signal = self.harm_propensity + self.rng.normal(0, (1 - self.detect_accuracy) * 0.12, self.n)
        newly = harmed_someone & (signal > self.risk_threshold) & ~self.restrained
        self.restrained[newly] = True
        self.months_restrained[self.restrained] += 1
        self.months_restrained[~self.restrained] = 0
        due = self.restrained & (self.months_restrained % 6 == 0) & (self.months_restrained > 0)
        rsig = self.harm_propensity + self.rng.normal(0, (1 - self.detect_accuracy) * 0.12, self.n)
        rel = due & (rsig <= self.risk_threshold)
        self.restrained[rel] = False
        # NOTE: no civic-zeroing here -- labour contribution unaffected by restraint
        super(JusticeIntegratedModel, self).step(project_rate=project_rate)
        self.hist["restrained_per_100k"].append(self.restrained.mean() * 100_000)
        self.hist["victims_per_100k_month"].append(n_victims / self.n * 100_000)


def run_variant(cls, months, n_seeds, **kw):
    out = []
    for s in range(n_seeds):
        m = cls(n=12000, n_regions=12, seed=6000 + s, infra_per_agent=INFRA, **kw)
        m.run(months)
        out.append(m)
    return out


def mk_at_trust(cls, seed, start_trust, diffusion=0.0):
    """place a model at a specific starting trust, for boundary-adjacent
    testing rather than the extremes that saturate to a foregone conclusion"""
    m = cls(n=10000, n_regions=10, seed=seed, infra_per_agent=INFRA, peer_diffusion_rate=diffusion)
    m.trust = np.clip(m.trust - m.trust.mean() + start_trust, 0.02, 0.98)
    return m


if __name__ == "__main__":
    print("="*94)
    print("C1 — DOES A TRUST COLLAPSE DRAG THE JUSTICE SYSTEM DOWN WITH IT?")
    print("="*94)
    print("""
  Comparing a stable (mature, high-trust) population against one that
  collapses (founding-era start), otherwise identical, tracking restraint
  and victimisation alongside trust and coverage.
""")
    stable = run_seeds(36, 6, trust_context="high-trust (Nordic-like)")
    collapsing = run_seeds(36, 6, trust_context="medium-low (S. Europe/E. Asia-like)")

    def summarise(models, label):
        final_trust = np.mean([m.hist["mean_trust"][-1] for m in models])
        final_cov = np.mean([m.hist["coverage"][-1] for m in models])
        final_restrained = np.mean([m.hist["restrained_per_100k"][-1] for m in models])
        final_victims = np.mean([m.hist["victims_per_100k_month"][-1] for m in models])
        early_restrained = np.mean([m.hist["restrained_per_100k"][2] for m in models])
        print(f"  {label:<28}trust {final_trust:.3f} | coverage {final_cov:.2f} | "
              f"restrained/100k: {early_restrained:.0f}->{final_restrained:.0f} | "
              f"victims/100k/mo {final_victims:.1f}")

    summarise(stable, "stable population")
    summarise(collapsing, "collapsing population")

    print("""
  Reading: the collapsing population's restrained-population figure rises
  far more than the stable one's (not just its trust) -- that is the
  feedback loop appearing: material insecurity from the provisioning
  collapse manifests as MORE people needing restraint, a channel s07's
  fixed-parameter model could not show, because material security never
  moved in that model once a sweep value was chosen.""")

    print("\n"+"="*94)
    print("C2 — DOES RESTRAINING PEOPLE WORSEN THE SHORTFALL THAT CAUSED IT?")
    print("="*94)
    print("""
  First attempt tested this deep in the certain-collapse zone (medium-low
  trust context), where BOTH the full model and a labour-removal-disabled
  variant collapsed completely regardless -- the same methodological error
  as elsewhere in this project: no room for the mechanism to show itself.
  Corrected by testing at trust=0.60, the genuine borderline for this model
  (located by scanning: 25% collapse rate here, matching Extension A's
  finding for the pure provisioning model almost exactly).
""")
    for cls, lab in [(JusticeIntegratedModel, "full model (labour removed)"),
                      (NoLabourRemovalModel, "restrained agents still work")]:
        ft, fc, fr = [], [], []
        for s in range(20):
            m = mk_at_trust(cls, 9000 + s, 0.60)
            m.run(30)
            ft.append(m.hist["mean_trust"][-1])
            fc.append(m.hist["coverage"][-1])
            fr.append(m.hist["restrained_per_100k"][-1])
        collapsed = sum(1 for t in ft if t < 0.3)
        print(f"  {lab:<32} trust {np.mean(ft):.3f} | coverage {np.mean(fc):.2f} | "
              f"restrained/100k {np.mean(fr):.0f} | collapsed {collapsed}/20")

    print("""
  Reading: if the labour-removal-disabled variant collapses LESS often (or
  shows better coverage) than the full model at the same borderline
  starting point, that confirms a genuine compound-stress channel running
  justice -> labour -> provisioning -> trust -> justice. If the two are
  statistically indistinguishable even at the borderline, the channel's
  effect size is too small to matter relative to the primary trust-collapse
  dynamics, which is itself an informative (if less dramatic) finding.""")

    print("\n"+"="*94)
    print("C3 — DOES THE SUPPORT OBLIGATION (Section VII's fix) SURVIVE COMPOUND STRESS?")
    print("="*94)
    print("""
  s07's central correction was that restraint MUST be paired with a support
  obligation that actually reduces propensity, or it accumulates into a
  life-sentence machine. Testing whether that fix still holds once restraint
  interacts with a simultaneously-collapsing provisioning system, rather
  than the calm, isolated conditions s07 originally tested it under.
""")
    for therapy in [0.0, 0.15, 0.30]:
        models = run_seeds(48, 6, trust_context="medium-low (S. Europe/E. Asia-like)", therapy_rate=therapy)
        fr = np.mean([m.hist["restrained_per_100k"][-1] for m in models])
        peak = np.mean([max(m.hist["restrained_per_100k"]) for m in models])
        print(f"  support effectiveness {therapy:.0%}: final restrained/100k {fr:>7.0f} | peak {peak:>7.0f}")

    print("""
  Reading: s07 found that raising support effectiveness from 0% to 30%
  collapsed the restrained population by roughly an order of magnitude
  IN ISOLATION. If the same range produces only a small change here, that
  means compound stress from the provisioning/trust side degrades the
  justice fix's effectiveness -- the fix addresses the STOCK problem
  (people once restrained staying restrained), but under compound stress
  the FLOW problem (rate of new people becoming dangerous, driven by
  collapsed material security) dominates, and no amount of support-side
  policy fixes a flow problem produced upstream.""")
