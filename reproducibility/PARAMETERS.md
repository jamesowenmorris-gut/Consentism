# PARAMETERS.md — Every Invented Number, and What It Rests On

Every parameter used anywhere in the modelling behind *Consentism* is listed
here with its value, its basis, and an honest label. **No result in the essay
should be read without knowing which category its inputs fall into.**

## Categories

| Label | Meaning |
|---|---|
| **MEASURED** | Taken from published real-world data. Approximate, from training knowledge, not independently verified against primary sources. |
| **DERIVED** | Computed from MEASURED values by stated arithmetic. |
| **ANCHORED** | Invented, but calibrated so that a known real-world case is reproduced. |
| **INVENTED** | Chosen by judgement. No empirical basis. The result depends on it. |

**Roughly 60% of parameters below are INVENTED.** That is the central limitation
of this entire body of work.

---

## Ecological and planetary (Section III, XII)

| Parameter | Value | Label | Basis |
|---|---|---|---|
| Global biocapacity | 13.9 bn gha | MEASURED | Global Footprint Network, approx. 2022 |
| Regional biocapacity per capita | 0.42–10.5 gha | MEASURED | GFN by region |
| World population | 8.17 bn | MEASURED | UN, 2024 |
| Population trajectory | peak 10.3 bn ~2085 | MEASURED | UN medium variant |
| Age structure by region | varies | MEASURED | UN |
| Disability prevalence | 16% | MEASURED | WHO |
| Nature/enclave reserve | 20% of biocapacity | **INVENTED** | No basis. Drives the template ceiling directly. |
| Capability uplift for disability | +25% provision | **INVENTED** | No basis. |
| Template components (food, housing, mobility…) | 0.45–1.60 gha | **INVENTED** | Constructed to be plausible; the food line dominates and is the least certain. |
| gha per tonne CO₂ | 0.27 | ANCHORED | GFN carbon-footprint convention |
| Restoration rate | 0.3–1.8 %/yr | **INVENTED** | Swept explicitly because unknown. |
| Efficiency gain rate | 0.3–2.5 %/yr | **INVENTED** | Swept explicitly. |
| Dividend share of headroom | 60% | **INVENTED** | Sensitivity tested; low impact. |

## Trust dynamics (Section III)

| Parameter | Value | Label | Basis |
|---|---|---|---|
| Hoard factor at zero trust | 2.5× true need | **INVENTED** | No basis. **Drives the bistability result.** |
| Trust build rate | 0.03/month | **INVENTED** | Chosen to be slow. |
| Trust destruction rate | 0.5 on shortfall | **INVENTED** | Chosen ≫ build rate, reflecting the qualitative finding that trust is built slowly and lost fast. Magnitude unjustified. |
| Incorrigible overclaimers | 5% | **INVENTED** | |
| Staged rollout period | 36–60 months | DERIVED | Emerges from the above; not independent. |

## Governance and franchise (Sections IV, X)

| Parameter | Value | Label | Basis |
|---|---|---|---|
| Initial flag threshold | 3.0 cost units | **INVENTED** | Arbitrary scale. |
| Threshold learning rate | 0.05 | **INVENTED** | |
| Vote participation | 35–75% | ANCHORED | Range spans real turnout in deliberative and electoral settings. |
| Eccentric share of population | 10% | **INVENTED** | |
| Eccentric project popularity | 0.35 vs 0.72 | **INVENTED** | **Drives the pluralism-gap result.** |
| Project cost distribution | lognormal σ=0.8 | **INVENTED** | Shape chosen for heavy tail. |
| Delegation willingness | 55% | **INVENTED** | |
| Delegate prominence | Pareto α=1.6 | ANCHORED | Heavy-tailed attention distributions are well documented; exponent chosen. |
| Detector sensitivity/specificity | 0.95–0.99 / 0.99–0.9999 | ANCHORED | Optimistic end of real anomaly-detection performance. |

## Justice (Section VII)

| Parameter | Value | Label | Basis |
|---|---|---|---|
| Serious interpersonal violence | 420 per 100k/yr | MEASURED | Approximate developed-economy rate |
| Property crime | 1,900 per 100k/yr | MEASURED | Approximate |
| Incarceration benchmarks | 35–630 per 100k | MEASURED | USA, UK, Norway, Japan |
| Violence propensity distribution | 97% low, 3% tail 0.02–0.25 | **INVENTED** | **Drives the restraint-accumulation result.** |
| Risk-prediction accuracy | 0.68 | ANCHORED | Violence risk instruments perform around AUC 0.65–0.70 |
| Material-security effect on violence | 35–85% reduction | **INVENTED** | Swept. Cross-societal homicide varies ~50-fold, which motivates the range but does not establish causation. |
| Irreducible violence floor | 10–100% | **INVENTED** | Swept explicitly. **The single most consequential unknown in the section.** |
| Restorative process effect | 45% | ANCHORED | Meta-analyses show modest, consistent recidivism reduction; magnitude here is optimistic. |
| Substance channel shares | market 20%, acquisitive 12%, intoxication 25% | **INVENTED** | Highly uncertain and context-dependent. |

## Labour and production (Section XII)

| Parameter | Value | Label | Basis |
|---|---|---|---|
| Current paid labour | 875 h/capita/yr | DERIVED | ~50% employment × ~1,750 h/yr |
| Sectoral hours pre-automation | 25–140 h/capita/yr | **INVENTED** | **The 429-hour headline rests entirely on these.** |
| Automatable share by sector | 0.20–0.85 | **INVENTED** | |
| Eliminated sectors | 44.3% of current labour | **INVENTED** | Individually plausible, collectively unverified. |
| Unpaid domestic labour | 750 h/capita/yr | ANCHORED | ILO estimates ~16.4 bn hours/day globally |
| Domestic reduction available | 59% | **INVENTED** | |
| Education productivity gain | 20–70% by sector | **INVENTED** | Talent-allocation literature motivates direction, not magnitude. |
| Contributing population share | 0.37–0.53 | DERIVED | From age structure and stated participation. |
| Unpleasantness weights | 0.05–0.85 | **INVENTED** | |
| Crisis mobilisation response | 0–50% | **INVENTED** | Historical surges motivate existence, not size. |

## Health, information, security (Sections VIII, XI, XVII)

| Parameter | Value | Label | Basis |
|---|---|---|---|
| Herd immunity thresholds | 33–94% | MEASURED | Standard R₀-derived values |
| Voluntary vaccine coverage benchmarks | 79–98% | MEASURED | Real national figures without mandates |
| Isolation delay, local vs central | 0.5 vs 2.5 days | **INVENTED** | **Drives the containment result.** |
| Containment breach rate | 0.4–10% | **INVENTED** | Swept. |
| Source accuracy / vividness | Beta(2,2) | **INVENTED** | Uncorrelated by construction — itself an assumption. |
| Attack cost and damage | 1–10 / 0.10–0.85 | **INVENTED** | Ordinal judgement only. |
| Byzantine quorum | 0.67 | MEASURED | Classical BFT bound |
| Absorption layer shares | 25–45% each | **INVENTED** | |
| True attack rate | 0.001–1% | **INVENTED** | Swept; the base-rate conclusion holds across the whole range. |

---

## What this means for reading the essay

Findings fall into three groups.

**Robust to parameters.** The conclusion holds across the full swept range and
follows from structure rather than magnitude. Examples: bistability exists;
Byzantine tolerance is bounded at one third; base rates make anomaly alerts
mostly false; averaging wellbeing layers is worse than taking the worse of them;
watching individuals catches no additional attackers.

**Directionally robust, magnitude uncertain.** The sign of the effect is stable;
the size is not. Examples: education reduces labour requirement; localism has an
interior optimum; dispersal beats interception; prevention beats containment.

**Parameter-dependent.** Change one invented number and the conclusion changes.
Examples: the 429-hour requirement; the 12–18 hour weekly ask; the two-to-three
generation dividend timeline; restrained population per 100k; the 70% localism
optimum; adoption reaching 80%.

**Numbers in the third group appear in the essay as illustrations of a
mechanism, not as forecasts.** Where the essay states one without that framing,
it is overreaching, and the fault is the author's rather than the model's.
