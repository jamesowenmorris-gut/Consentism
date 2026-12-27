"""
abm_core.py — Integrated agent-based model of the provisioning/trust/labour/
governance system
================================================================================
Unlike the 46 point-study scripts (each testing one mechanism against a
population-average scalar), this model gives every agent individual state —
trust, civic disposition, capacity, network position — and couples four
subsystems every time step so that cross-system effects can emerge rather
than being hand-coded:

  PROVISIONING  agents declare need as a function of THEIR OWN trust (not the
                population average), exactly as s03's bistability mechanism,
                but individually
  TRUST         updates from (a) personal experience of being shorted or not,
                asymmetrically as in s03, and (b) a NEW mechanism: diffusion
                from network neighbours' trust, which the original compartmental
                model could not represent at all
  LABOUR        agents contribute hours as a function of civic disposition and
                their own trust (distrust -> disengagement, a free-rider
                dynamic absent from the aggregate compound-stress model)
  GOVERNANCE    routed voting (only agents in the affected region vote);
                eccentric agents' personal projects go through the
                algorithm-then-vote pipeline of s04, letting the pluralism gap
                be measured on a real heterogeneous, networked population
                rather than assumed via two population-level probabilities

Performance: state is held in numpy arrays; network diffusion is a sparse
matrix-vector product (scipy.sparse). At n=15,000 agents and 600 monthly
steps (50 years), a full run completes in well under a minute.
"""
import numpy as np
from scipy import sparse
import calibration as cal


class IntegratedModel:
    def __init__(self, n=15000, n_regions=16, seed=1, trust_context="medium-trust (W. Europe-like)",
                 hoard_factor=cal.HOARD_FACTOR_ZERO_TRUST,
                 trust_build_rate=0.03, trust_loss_rate=0.5,
                 peer_diffusion_rate=0.06,
                 civic_trust_sensitivity=0.5,
                 infra_per_agent=2.2,        # calibrated so a MATURE population
                                              # (trust ~0.85-0.9) reaches coverage
                                              # near 1.0; see calibrate_infra() below
                 buffer_months=12,
                 allowance_rate=0.02,        # per-step allowance accrual (normalised)
                 eccentric_share=0.10,
                 mean_degree=cal.NETWORK_MEAN_DEGREE,
                 network=None, region_override=None):
        self.rng = np.random.default_rng(seed)
        self.n = n
        self.n_regions = n_regions
        self.hoard_factor = hoard_factor
        self.trust_build_rate = trust_build_rate
        self.trust_loss_rate = trust_loss_rate
        self.peer_diffusion_rate = peer_diffusion_rate
        self.civic_trust_sensitivity = civic_trust_sensitivity
        self.infra_per_agent = infra_per_agent
        self.buffer_months = buffer_months
        self.allowance_rate = allowance_rate

        # --- agent state (calibrated) ---
        self.capacity = cal.sample_capacity(n, self.rng)
        self.trust = cal.sample_trust(n, self.rng, context=trust_context)
        self.civic = cal.sample_civic_disposition(n, self.rng)
        self.eccentric = cal.sample_eccentricity(n, self.rng, share=eccentric_share)
        self.region = self.rng.integers(0, n_regions, size=n) if region_override is None else region_override
        self.allowance = np.zeros(n)
        self.credit = np.zeros(n)
        self.true_need = np.ones(n)  # normalised units

        # --- network (injectable, for experiments needing custom topology) ---
        self.net = network if network is not None else cal.build_small_world_network(n, self.rng, mean_degree=mean_degree)
        self.degree = np.asarray(self.net.sum(axis=1)).flatten()
        self.degree[self.degree == 0] = 1  # avoid div by zero for isolates

        # --- regional buffers ---
        self.buffer = np.full(n_regions, buffer_months / 12.0)

        # --- shocks (set externally per experiment) ---
        self.capacity_shock = np.zeros(n_regions)   # fractional capacity loss this step

        # --- history ---
        self.hist = {k: [] for k in
                     ["mean_trust", "trust_std", "mean_declared", "labour_supplied",
                      "coverage", "broken_promise_regions", "eccentric_success",
                      "ordinary_success", "bottom_decile_coverage", "top_decile_coverage",
                      "gini_trust"]}

    # ------------------------------------------------------------------
    def step(self, project_rate=0.02):
        n, R = self.n, self.n_regions
        rng = self.rng

        # 1. PROVISIONING DECLARATION — individual bistability mechanism
        declared = self.true_need * (1 + self.hoard_factor * (1 - self.trust))

        # 2. LABOUR SUPPLY — civic disposition damped by distrust (free-riding)
        willingness = self.civic * (0.55 + 0.45 * self.trust)
        supplied = willingness * self.capacity  # normalised hours

        # 3. REGIONAL AGGREGATION (vectorised via bincount)
        reg_declared = np.bincount(self.region, weights=declared, minlength=R)
        reg_supplied = np.bincount(self.region, weights=supplied, minlength=R)
        reg_count = np.bincount(self.region, minlength=R).astype(float)
        reg_infra = reg_count * self.infra_per_agent * (1 - self.capacity_shock)

        reg_available = reg_supplied + reg_infra   # labour-linked production + base infra
        coverage = np.divide(reg_available, reg_declared, out=np.ones(R), where=reg_declared > 0)

        # 4. BUFFER ABSORPTION — graceful degradation, as in s03/s17
        gap = np.clip(1 - coverage, 0, None)
        absorbed = np.minimum(gap, self.buffer)
        self.buffer = np.clip(self.buffer - absorbed, 0, self.buffer_months / 12.0)
        residual = gap - absorbed
        broken = residual > 0.02
        # buffer slowly refills when not in deficit
        self.buffer[~broken] = np.minimum(self.buffer_months / 12.0, self.buffer[~broken] + 0.05)

        # 5. WHO EXPERIENCES THE SHORTFALL — proportional random assignment
        # within broken regions (captures that shortfall isn't felt identically
        # by everyone, which the compartmental model could not represent)
        agent_broken = np.zeros(n, dtype=bool)
        for r in np.where(broken)[0]:
            mask = self.region == r
            idx = np.where(mask)[0]
            n_hit = int(len(idx) * min(1.0, residual[r] * 2.5))
            if n_hit > 0:
                hit = rng.choice(idx, size=n_hit, replace=False)
                agent_broken[hit] = True

        # 6. TRUST UPDATE — personal experience (asymmetric) + network diffusion
        exp_update = np.where(
            agent_broken,
            -self.trust_loss_rate * self.trust,                      # sharp loss
            self.trust_build_rate * (1 - self.trust)                 # slow gain
        )
        # peer diffusion: nudge toward neighbours' mean trust (NEW mechanism,
        # not present in any compartmental script)
        neighbour_trust_sum = self.net.dot(self.trust)
        neighbour_trust_mean = neighbour_trust_sum / self.degree
        diffusion_update = self.peer_diffusion_rate * (neighbour_trust_mean - self.trust)

        self.trust = np.clip(self.trust + exp_update + diffusion_update, 0.01, 0.99)

        # 7. CIVIC ENGAGEMENT ALSO ERODES WITH SUSTAINED LOW TRUST (feedback)
        # (soft coupling; civic disposition is a stable trait but can be damped)
        self.civic = np.clip(
            self.civic - self.civic_trust_sensitivity * 0.01 * agent_broken +
            0.002 * (~agent_broken) * (1 - self.civic) * 0.1,
            0.02, 0.98)

        # 8. ALLOWANCE ACCRUAL AND ECCENTRIC PROJECTS (routed governance)
        self.allowance += self.allowance_rate * (1 - 0.5 * agent_broken)
        proposers = (rng.random(n) < project_rate)
        cost = rng.lognormal(0, 0.7, size=n)
        can_fund = self.allowance >= cost
        # algorithm-then-vote pipeline: cheap projects auto-clear; costly ones
        # need a "vote" whose success probability depends on the PROPOSER'S
        # network neighbourhood's mean trust (distrustful neighbours are less
        # supportive) and on eccentricity (a real, measurable pluralism-gap
        # mechanism rather than an assumed probability)
        needs_vote = proposers & ~can_fund & (cost < self.allowance * 3)
        neighbour_trust_of_proposers = neighbour_trust_mean
        vote_support = 0.5 + 0.3 * neighbour_trust_of_proposers - 0.25 * self.eccentric
        vote_pass = rng.random(n) < np.clip(vote_support, 0.05, 0.97)
        funded = proposers & (can_fund | (needs_vote & vote_pass))
        self.allowance = np.where(funded, np.maximum(0, self.allowance - cost), self.allowance)

        # --- logging ---
        self.last_proposers = proposers
        self.last_funded = funded
        self._log(coverage, broken, proposers, funded)

    def _log(self, coverage, broken, proposers, funded):
        h = self.hist
        h["mean_trust"].append(self.trust.mean())
        h["trust_std"].append(self.trust.std())
        h["mean_declared"].append((self.true_need * (1 + self.hoard_factor * (1 - self.trust))).mean())
        h["labour_supplied"].append((self.civic * (0.55 + 0.45 * self.trust) * self.capacity).mean())
        h["coverage"].append(coverage.mean())
        h["broken_promise_regions"].append(broken.sum())
        ecc_prop = proposers & (self.eccentric > 0)
        ord_prop = proposers & (self.eccentric == 0)
        h["eccentric_success"].append(funded[ecc_prop].mean() if ecc_prop.sum() else np.nan)
        h["ordinary_success"].append(funded[ord_prop].mean() if ord_prop.sum() else np.nan)
        order = np.argsort(self.capacity)
        bottom = order[:self.n // 10]
        top = order[-self.n // 10:]
        h["bottom_decile_coverage"].append(1 - self.trust[bottom].mean() < 0.5)  # placeholder, refined below
        h["top_decile_coverage"].append(self.trust[top].mean())
        h["bottom_decile_coverage"][-1] = self.trust[bottom].mean()
        t = self.trust
        sorted_t = np.sort(t)
        cum = np.cumsum(sorted_t)
        gini = (self.n + 1 - 2 * np.sum(cum) / cum[-1]) / self.n
        h["gini_trust"].append(gini)

    def run(self, months, project_rate=0.02, verbose_every=None):
        for m in range(months):
            self.step(project_rate=project_rate)
            if verbose_every and m % verbose_every == 0:
                print(f"  month {m:>4}: trust {self.trust.mean():.3f} "
                      f"(sd {self.trust.std():.3f}) | coverage {self.hist['coverage'][-1]:.2f} "
                      f"| broken regions {self.hist['broken_promise_regions'][-1]}")
        return self.hist


def calibrate_infra(target_coverage=1.08, mature_trust=0.85, seed=1, n=200000):
    """Solve infra_per_agent ANALYTICALLY from the model's own equations,
    using the REAL sampled population statistics (not an artificially
    adjusted probe population, which was the source of an earlier bug: a
    mismatch between the calibration population and the run population left
    the 'mature' scenario structurally under-resourced from month zero, so
    it read as a temporary shock the buffer could absorb when it was in fact
    a permanent deficit, and cascaded into collapse within months once the
    buffer drained).

    Model identity per agent, at fixed trust T:
        declared  = 1 + hoard*(1-T)
        supplied  = civic * (0.55 + 0.45*T) * capacity
        coverage  = (supplied + infra) / declared
    Solve infra so that E[coverage] = target at T = mature_trust, using large
    -sample Monte Carlo means of civic and capacity (their SHAPE matters, not
    just a point estimate, because both are heavy-tailed)."""
    rng = np.random.default_rng(seed)
    civic = cal.sample_civic_disposition(n, rng)
    capacity = cal.sample_capacity(n, rng)
    declared = 1 + cal.HOARD_FACTOR_ZERO_TRUST * (1 - mature_trust)
    supplied_mean = (civic * (0.55 + 0.45 * mature_trust) * capacity).mean()
    infra = target_coverage * declared - supplied_mean
    return max(0.1, infra), dict(declared=declared, supplied_mean=supplied_mean)


def stability_check(infra, months=36, n=15000, n_regions=16, seed=2,
                     trust_context="high-trust (Nordic-like)"):
    """Run a free-running (not fixed-trust) simulation from a mature start
    and report whether it holds or collapses. This is the check that should
    have been run before trusting the earlier calibration, and is now run
    automatically every time infra is calibrated."""
    m = IntegratedModel(n=n, n_regions=n_regions, seed=seed, infra_per_agent=infra,
                        trust_context=trust_context)
    m.run(months)
    final_trust = m.hist["mean_trust"][-1]
    final_cov = m.hist["coverage"][-1]
    broken_ever = max(m.hist["broken_promise_regions"])
    holds = final_trust > 0.5 and final_cov > 0.85
    return dict(holds=holds, final_trust=final_trust, final_coverage=final_cov,
                max_broken=broken_ever, model=m)


class JusticeIntegratedModel(IntegratedModel):
    """Extends the validated base model with the Section VII justice
    architecture: heterogeneous harm propensity, material-security effect on
    it (s07's central finding), imperfect risk detection, protective
    restraint with a mandatory support obligation (the fix for the original
    "restrain until safe" bug that produced 3x US incarceration), and —
    the genuinely new question — feedback with the provisioning/trust
    subsystem: does regional coverage collapse raise harm propensity, does
    restraint remove people from the labour pool and worsen an already
    -stressed region, and can this create a compound-stress loop that s07's
    standalone model (which took material security as a fixed exogenous
    input) could not represent?
    """
    def __init__(self, *a, harm_floor_frac=0.30, therapy_rate=0.30,
                 risk_threshold=0.020, detect_accuracy=0.68, **kw):
        super().__init__(*a, **kw)
        n = self.n
        # heterogeneous harm propensity: heavy tail, as in s07_justice_01
        base = np.where(self.rng.random(n) < 0.97, 0.0002,
                        self.rng.uniform(0.02, 0.25, n))
        self.harm_base_propensity = base
        self.harm_propensity = base.copy()
        self.harm_floor_frac = harm_floor_frac   # irreducible fraction, s07 finding
        self.therapy_rate = therapy_rate          # support-obligation effectiveness
        self.risk_threshold = risk_threshold
        self.detect_accuracy = detect_accuracy
        self.restrained = np.zeros(n, dtype=bool)
        self.months_restrained = np.zeros(n)

        self.hist["restrained_per_100k"] = []
        self.hist["victims_per_100k_month"] = []

    def step(self, project_rate=0.02):
        # material-security effect: use LAST STEP's regional coverage (the
        # provisioning subsystem's own output) to modulate harm propensity --
        # this is the feedback channel s07 could not represent, since its
        # "material security effect" was a fixed sweep parameter, not
        # something that could itself fluctuate with a trust collapse
        last_cov = self.hist["coverage"][-1] if self.hist["coverage"] else 1.0
        security_effect = np.clip(0.35 + 0.5 * min(1.0, last_cov), 0.35, 0.85)
        floor = self.harm_base_propensity * self.harm_floor_frac
        self.harm_propensity = np.where(
            self.restrained,
            floor + (self.harm_propensity - floor) * (1 - self.therapy_rate / 12),
            self.harm_base_propensity * (1 - security_effect)
        )

        rate = np.where(self.restrained, 0.0, self.harm_propensity / 12)
        harmed_someone = self.rng.random(self.n) < rate
        n_victims = harmed_someone.sum()

        signal = self.harm_propensity + self.rng.normal(0, (1 - self.detect_accuracy) * 0.12, self.n)
        newly_restrained = harmed_someone & (signal > self.risk_threshold) & ~self.restrained
        self.restrained[newly_restrained] = True
        self.months_restrained[self.restrained] += 1
        self.months_restrained[~self.restrained] = 0

        due_review = self.restrained & (self.months_restrained % 6 == 0) & (self.months_restrained > 0)
        review_signal = self.harm_propensity + self.rng.normal(0, (1 - self.detect_accuracy) * 0.12, self.n)
        release = due_review & (review_signal <= self.risk_threshold)
        self.restrained[release] = False

        # restrained agents contribute no labour but still declare/receive
        # needs (Section VII: provision continues undiminished) -- zero their
        # civic disposition for this step's labour-supply calculation only
        saved_civic = self.civic.copy()
        self.civic = np.where(self.restrained, 0.0, self.civic)
        super().step(project_rate=project_rate)
        self.civic = saved_civic

        self.hist["restrained_per_100k"].append(self.restrained.mean() * 100_000)
        self.hist["victims_per_100k_month"].append(n_victims / self.n * 100_000)


if __name__ == "__main__":
    import time

    print("="*78)
    print("CALIBRATING infra_per_agent ANALYTICALLY (real sampled population)")
    print("="*78)
    infra, detail = calibrate_infra()
    print(f"  at mature trust=0.85: declared/agent={detail['declared']:.3f}, "
          f"supplied_mean/agent={detail['supplied_mean']:.3f}")
    print(f"  -> infra_per_agent = {infra:.3f}\n")

    print("="*78)
    print("VALIDATING: does this calibration actually hold when run freely?")
    print("(this check would have caught the earlier bug before it was reported)")
    print("="*78)
    r = stability_check(infra, months=36)
    print(f"  after 36 months: trust={r['final_trust']:.3f}, coverage={r['final_coverage']:.3f}, "
          f"max regions ever broken={r['max_broken']}")
    print(f"  VERDICT: {'HOLDS — safe to use as a mature baseline' if r['holds'] else 'STILL COLLAPSES — do not trust this calibration'}")

    if not r["holds"]:
        print("\n  Calibration failed validation. Increasing target_coverage and retrying...")
        for target in [1.2, 1.4, 1.7]:
            infra2, _ = calibrate_infra(target_coverage=target)
            r2 = stability_check(infra2, months=36)
            print(f"    target_coverage={target}: infra={infra2:.3f} -> "
                  f"{'HOLDS' if r2['holds'] else 'still collapses'} "
                  f"(trust={r2['final_trust']:.2f}, coverage={r2['final_coverage']:.2f})")
            if r2["holds"]:
                infra = infra2
                print(f"  -> using infra_per_agent = {infra:.3f}")
                break

    print("\n" + "="*78)
    print(f"FOUNDING-ERA COMPARISON at the same infra ({infra:.3f}): low starting trust")
    print("="*78)
    m2 = IntegratedModel(n=15000, n_regions=16, seed=1, infra_per_agent=infra,
                          trust_context="medium-low (S. Europe/E. Asia-like)")
    m2.run(36, verbose_every=6)
