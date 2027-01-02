# Reproducibility Package — *Consentism*

This package contains every simulation behind the essay, organised so that the
claims can be checked, the assumptions can be attacked, and the results can be
reproduced or refuted by someone who did not write them.

**It exists because the essay's central methodological weakness is that all of
its modelling comes from a single source.** Every script here was written and run
by the same process that designed the mechanism it tests — the weakest possible
arrangement for catching motivated error. Independent replication is the single
most valuable contribution anyone could make to this work, and this package is
an attempt to make that as easy as possible.

---

## Contents

| File | Purpose |
|---|---|
| `README.md` | This file |
| `PARAMETERS.md` | Every invented number, its value, and what it rests on |
| `CLAIMS.md` | Every quantitative claim in the essay, traced to its script and classified by robustness |
| `run_all.py` | Reproduces everything in Tier 1 |
| `sims/` | Tier 1: 48 point-study scripts (`s*.py`), one mechanism each, named by essay section; plus `extension_HH.py`, which imports from Tier 1 |
| `integrated_model/` | Tier 2: the integrated agent-based model (`calibration.py`, `abm_core.py`, `experiments.py`) and extensions |
| `integrated_model/TIER2_FINDINGS.md` | What the integrated model and its extensions found, including the bugs caught and fixed along the way |
| `EXTENSIONS.md` | Index of the 36 Tier 2 extensions (A–JJ), one line each, with how to run them |
| `ISSUES_INDEX.md` | Every issue the modelling has surfaced: unresolved vulnerabilities, design flaws and modelling bugs, and claims sharpened or resolved |

## Two tiers

**Tier 1** (`sims/`) tests each mechanism against a population-average
scalar — one number for trust, one for coverage. This is the original
package: fast, simple, and blind to anything that depends on individuals
differing from or being connected to one another.

**Tier 2** (`calibration.py` → `abm_core.py` → `experiments.py`) builds one
integrated model instead: 15,000 heterogeneous agents, each with their own
trust, disposition, and position in a realistic social network, interacting
through coupled provisioning, labour, trust, and governance subsystems every
month. It asks four questions Tier 1 structurally could not: does trust
contagion through real social networks behave differently from an aggregate
trust average; does heterogeneity produce a persistent underclass; does a
proposer's network position affect their success independent of their
eccentricity; and does the compound-stress finding survive when it has to
emerge from individual behaviour rather than being hand-coded.

**It found something Tier 1 did not have**: near the trust-collapse tipping
point, adding nothing but peer-to-peer trust diffusion turns a scenario that
almost always survives (10% collapse) into one that almost always fails
(90% collapse), with identical starting conditions otherwise. This is a real
gap in the essay's Section III, which specifies aggregate trust thresholds
and says nothing about how the *distribution* of distrust across a social
network might matter independently of its average level. See
`TIER2_FINDINGS.md` for the full account, including the same finding-then-
correcting-then-reporting pattern this package's Tier 1 already documents.

## Running Tier 1

```
python3 run_all.py            # everything (about 25 minutes)
python3 run_all.py --list     # list scripts by section
python3 run_all.py --section 12   # one section
python3 sims/s12_economy_02_labour_requirement.py   # one script
```

Python 3.8+. Tier 1 needs no dependencies beyond the standard library — deliberately, so that
nothing here depends on a package version that will drift. Tier 2 and the extensions need
`numpy`, `scipy`, `networkx`, `pandas` and `matplotlib` (see `../requirements.txt`).

## Running Tier 2 and the extensions

Run each script from its own directory; several import their siblings.

```
cd integrated_model && python3 extension_N.py
cd sims && python3 extension_HH.py
```

`run_all.py` covers Tier 1 only. The extensions are listed in `EXTENSIONS.md`. Several run for
minutes to tens of minutes. Note that the extension scripts are not all fully
seed-deterministic in the same way; some (e.g. EE, GG) are deterministic by construction.

All randomness is seeded. Re-running should reproduce identical output; if it
does not, that is a bug worth reporting.

## Naming

`s{section}_{topic}_{nn}_{description}.py` — the section number matches the essay.
One file is marked `SUPERSEDED`: it is retained because the essay reports the
error it contained and the correction that followed, and deleting it would
conceal part of the record.

---

## How to attack this work

If you want to test whether these conclusions survive contact with someone who
does not want them to, here is where the pressure should be applied.

**1. Attack the parameters, not the code.** The code is simple and probably
correct. The numbers going into it are mostly invented, and `PARAMETERS.md`
labels which. Roughly sixty percent have no empirical basis at all. Start with
the ones marked as driving a headline result:

- the hoard factor (2.5×) — drives the bistability finding
- sectoral labour hours — drives the 429 h/capita/yr requirement
- the violence propensity tail — drives the restraint-accumulation result
- eccentric project popularity (0.35 vs 0.72) — drives the pluralism gap
- isolation delay (0.5 vs 2.5 days) — drives the containment result

**2. Attack the model structures.** Several were wrong and were caught only by
accident. The essay reports these; they indicate the class of error to look for:

- adoption was first modelled as migration, which was simply the wrong mechanism
  and understated the result by nearly half
- the first compound-stress model used a baseline that already failed to meet
  the labour requirement, so everything collapsed and the finding was meaningless
- the first correlation attack looked for single-event uniqueness, which never
  occurs at realistic density, and reported 0% re-identification where the true
  figure was 99.5%
- the first support-reduction model compounded to zero, implying violence could
  be eliminated entirely

**3. Attack the things that were never modelled at all.** Status, tribal
identity, ideology, revenge, nationalism, charisma, and religious conviction
appear nowhere in any script here, and they have dominated political outcomes
throughout recorded history. Where the essay's argument depends on how people
respond to conditions — the transition, the enclaves, the response to
aggression, whether anyone volunteers for anything — it rests on reasoning
rather than on any of this modelling.

**4. Check the arithmetic against real data.** The MEASURED parameters in
`PARAMETERS.md` come from training knowledge rather than from primary sources,
and have not been independently verified. Several are load-bearing: global
biocapacity, regional population and age structure, herd immunity thresholds,
incarceration rates, unpaid domestic labour hours.

---

## What the modelling can and cannot establish

**It can establish** that a mechanism does what its designer believes under
stated conditions, that a rule has a failure mode, that two designs differ in a
particular direction, and that a conclusion does or does not survive changes to
its inputs.

**It cannot establish** that any number here describes the world, that people
would behave as modelled, that a wellbeing index captures flourishing, or that
attraction outcompetes coercion. Those are the essay's central claims and none
of them is settled by anything in this package.

Of 71 traced claims: 42% hold across the full swept parameter range, 38% have a
stable direction but uncertain magnitude, and 20% change materially if an
invented input changes. The essay's structural arguments rest mostly on the
first group. Its numbers rest mostly on the third.

---

## Errors found and corrected during development

Recorded here because a package that only showed successful runs would be
misleading about how the work was done.

| Error | Effect | Where corrected |
|---|---|---|
| Adoption modelled as migration | Understated adoption by ~35 points | Section V |
| Localism assumed to improve reliability | Reversed by shock testing | Section III |
| "Restrain while dangerous" rule | Produced 3× US incarceration | Section VII |
| Compound-stress baseline below requirement | Made every scenario collapse | Section XII |
| Correlation attack tested wrong property | Reported 0% instead of 99.5% | Section IX |
| Support effect compounded to zero | Implied violence eliminable | Section VII |
| Six-hour labour figure generalised from care alone | Understated the ask threefold | Section XII |
| Protected places assumed to ease housing queues | They slightly worsen them | Section XIII |

Eight substantive errors were found in roughly forty simulations. The rate at
which they were found by accident rather than by design suggests others remain.


---

## Known gaps in this package

- `CLAIMS.md` and `PARAMETERS.md` were written for Tier 1 and the original integrated model. They do **not** yet trace the claims and invented parameters introduced by extensions N–II. Each extension's docstring flags its own invented versus anchored parameters, and `TIER2_FINDINGS.md` reports the caveats, but the central ledgers have not been brought up to date.
- Several extensions caught bugs in their own first versions (see `TIER2_FINDINGS.md`). The same process that wrote the mechanisms wrote and checked the tests; nothing here has been independently replicated.
