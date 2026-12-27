"""
extension_N.py -- does AI capability concentrate despite plural, open providers,
and does that translate into governance influence the way social hub position did?
==============================================================================
Section IX names concentration as "the deepest threat in this architecture"
and specifies a remedy -- open weights, plural independent providers,
federated compute, personal agents running on infrastructure citizens
control -- without testing whether that remedy actually holds. Real AI
development shows a documented rich-get-richer dynamic of its own: training
compute budgets have grown by orders of magnitude and concentrated among a
handful of well-resourced labs, capability gains from scale are well
established (scaling laws), and usage concentration in AI services is
already observably high in real markets. This is structurally the same
mechanism Extension F found for social networks -- resourced leaders
attract more resources -- transplanted into a different domain.

O1: starting from many nominally-independent, plural providers (the
    essay's stated aspiration), does capability/adoption concentration
    emerge anyway under realistic feedback dynamics, and how much does
    genuine openness (weight-sharing, letting others build on a leader's
    gains) slow it?
O2: if concentration occurs, does it translate into governance influence
    the way structural network position did in Extensions F and I -- even
    without any deliberate manipulation, simply because a large share of
    personal agents inherit the same dominant model's unavoidable, genuinely
    non-malicious systematic leanings on ambiguous questions?
"""
import numpy as np
import time


def run_market(n_providers, years, seed, openness=0.0, resource_feedback=0.35,
               baseline_growth=0.02, switching_friction=0.85, capability_noise=0.05):
    rng = np.random.default_rng(seed)
    capability = np.clip(rng.normal(1.0, 0.05, n_providers), 0.7, 1.3)
    share = np.full(n_providers, 1.0 / n_providers)

    hist_top1 = []
    hist_top3 = []
    hist_gini = []

    for y in range(years):
        # FIXED: resource_gain no longer multiplies by n_providers, which had
        # no economic justification and made the feedback loop's strength --
        # and hence long-run concentration -- scale unpredictably with how
        # many competitors existed, producing an erratic, non-monotonic
        # relationship between starting provider count and outcome that was
        # a scaling artefact, not a finding.
        resource_gain = resource_feedback * share
        organic = baseline_growth
        noise = rng.normal(0, capability_noise, n_providers)
        capability = np.clip(capability * (1 + organic + resource_gain) + noise * 0.02, 0.1, None)

        if openness > 0:
            # FIXED: openness now pulls each non-leader provider PARTWAY
            # TOWARD the leader's capability (genuine catch-up from building
            # on open weights), which changes RELATIVE standing and therefore
            # the softmax adoption distribution. The first version added the
            # same constant to every provider, which is close to shift-
            # invariant under softmax and had almost no effect -- explaining
            # why every openness level produced an identical early trajectory.
            leader = np.argmax(capability)
            gap = capability[leader] - capability
            capability = capability + openness * gap * 0.12

        preference = np.exp(capability * 3) / np.exp(capability * 3).sum()
        share = switching_friction * share + (1 - switching_friction) * preference
        share = share / share.sum()

        sorted_share = np.sort(share)[::-1]
        hist_top1.append(sorted_share[0])
        hist_top3.append(sorted_share[:3].sum())
        s = np.sort(share)
        n = len(s)
        cum = np.cumsum(s)
        gini = (n + 1 - 2 * np.sum(cum) / cum[-1]) / n
        hist_gini.append(gini)

    return dict(top1=hist_top1, top3=hist_top3, gini=hist_gini, final_share=share, final_capability=capability)


def opinion_from_concentration(share, lean_std=0.15, seed=1, n_citizens=50000):
    rng = np.random.default_rng(seed)
    n_providers = len(share)
    provider_lean = rng.normal(0, lean_std, n_providers)
    assigned = rng.choice(n_providers, size=n_citizens, p=share)
    population_lean = provider_lean[assigned].mean()
    equal_share = np.full(n_providers, 1 / n_providers)
    assigned_equal = rng.choice(n_providers, size=n_citizens, p=equal_share)
    equal_lean = provider_lean[assigned_equal].mean()
    return population_lean, equal_lean, provider_lean


if __name__ == "__main__":
    print("="*94)
    print("O1 -- DOES CAPABILITY CONCENTRATE DESPITE MANY PLURAL, INDEPENDENT PROVIDERS?")
    print("="*94)
    print("""
  Starting from 20 nominally-independent providers (a generous version of
  the essay's "plural providers" aspiration), tracking market concentration
  under different levels of genuine openness (weight-sharing / derivative
  building from the leader's gains).
""")
    t0 = time.time()
    print(f"  {'openness':>10}{'top-1 share @10y':>18}{'top-3 share @10y':>18}{'top-1 share @30y':>18}{'gini @30y':>11}")
    for openness in [0.0, 0.10, 0.25, 0.50, 0.80]:
        r = run_market(20, 30, seed=1, openness=openness)
        print(f"  {openness:>10.2f}{r['top1'][9]:>18.1%}{r['top3'][9]:>18.1%}{r['top1'][-1]:>18.1%}{r['gini'][-1]:>11.3f}")
    print(f"\n  ({time.time()-t0:.0f}s)")
    print("""
  Reading: if top-1 share climbs well above the 5% an equal 20-way split
  would produce, EVEN at high openness, that confirms the essay's central
  worry -- plurality of providers at the start does not prevent concentration
  of adoption and influence, because the same resource-feedback loop that
  concentrates social network position (Extension F) concentrates market
  position, and openness slows without stopping it.""")

    print("\n"+"="*94)
    print("SENSITIVITY: does starting with MORE providers change the long-run outcome?")
    print("="*94)
    print(f"  {'starting providers':>20}{'top-1 share @30y':>20}{'top-3 share @30y':>20}")
    for n_prov in [5, 10, 20, 50]:
        r = run_market(n_prov, 30, seed=1, openness=0.25)
        print(f"  {n_prov:>20}{r['top1'][-1]:>20.1%}{r['top3'][-1]:>20.1%}")
    print("""
  Reading: if the long-run top-1 share is similar regardless of how many
  providers existed at the start, that is the same finding Extension F
  produced for social networks -- the number of initial participants barely
  matters once a compounding feedback loop is running; only the loop's
  strength and the countervailing force (here, openness) matter.""")

    print("\n"+"="*94)
    print("O2 -- DOES CONCENTRATION TRANSLATE INTO GOVERNANCE INFLUENCE?")
    print("="*94)
    print("""
  Even with NO deliberate manipulation -- each provider's systematic lean on
  an ambiguous question is genuinely random, centred at zero, not malicious
  -- does market concentration mean the population's aggregate "default"
  position is pulled toward whichever provider happens to dominate, rather
  than averaging out the way it would under equal use?
""")
    scenarios = [
        ("moderate openness (0.25), 10 years", run_market(20, 10, seed=1, openness=0.25)),
        ("moderate openness (0.25), 30 years", run_market(20, 30, seed=1, openness=0.25)),
        ("low openness (0.0), 30 years", run_market(20, 30, seed=1, openness=0.0)),
    ]
    print(f"  {'scenario':<36}{'top-1 share':>13}{'|population lean|':>19}{'|equal-share lean|':>20}{'amplification':>15}")
    for lab, r in scenarios:
        pop_leans = []
        eq_leans = []
        for trial_seed in range(20):
            pl, el, _ = opinion_from_concentration(r["final_share"], seed=trial_seed)
            pop_leans.append(abs(pl))
            eq_leans.append(abs(el))
        amp = np.mean(pop_leans) / max(1e-6, np.mean(eq_leans))
        print(f"  {lab:<36}{r['top1'][-1]:>13.1%}{np.mean(pop_leans):>19.4f}{np.mean(eq_leans):>20.4f}{amp:>15.2f}x")
    print("""
  Reading: "|population lean|" is how far the AGGREGATE population's
  default position sits from neutral, given actual market shares.
  "|equal-share lean|" is what the same random provider leanings would
  produce if every provider were used equally, which is what "plural
  providers" is meant to guarantee. If the actual concentrated market
  produces a larger aggregate lean than the equal-share counterfactual,
  that is the mechanism made concrete: concentration turns many small,
  genuinely accidental, non-malicious biases into one large, systematic
  one, purely through unequal adoption -- with nobody having intended
  anything, and every formal safeguard in Sections IV and X still
  technically intact throughout.""")
