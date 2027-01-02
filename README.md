# Consentism: A Blueprint for a Post-Scarcity Civilisation

A long-form political-philosophy essay proposing a radically non-coercive, post-scarcity civilisation, together with the simulation programme used to stress-test it. The essay's central claim is that a society can grow by being attractive rather than by compelling anyone, and that this can be made institutionally concrete. The simulations test whether specific mechanisms actually do what the essay says they do, and the essay reports where they did not.

**This work is offered for scrutiny, not for agreement.** All of the modelling was written and run by one process, and most parameters are invented. Independent replication and adversarial critique are the most useful contributions anyone can make.

## What is here

| Path | Contents |
|---|---|
| [`essay/consentism.md`](essay/consentism.md) | The full essay: 21 sections in 7 parts, about 48,000 words, with a closing ledger of unresolved problems |
| [`essay/consentism-short.md`](essay/consentism-short.md) | A roughly 2,800-word version for a general reader |
| [`reproducibility/`](reproducibility/) | Everything needed to check, rerun or attack the modelling |
| [`reproducibility/ISSUES_INDEX.md`](reproducibility/ISSUES_INDEX.md) | Every problem the modelling has surfaced, including the unresolved ones |
| [`reproducibility/integrated_model/TIER2_FINDINGS.md`](reproducibility/integrated_model/TIER2_FINDINGS.md) | Findings from the integrated model and extensions A–JJ, with what each means for the essay |
| [`reproducibility/CLAIMS.md`](reproducibility/CLAIMS.md), [`PARAMETERS.md`](reproducibility/PARAMETERS.md) | Quantitative claims traced to scripts, and every invented number labelled (Tier 1 and the original integrated model only; see the caveat below) |
| [`reproducibility/EXTENSIONS.md`](reproducibility/EXTENSIONS.md) | One-line index of the 36 extensions |

## Where to start

- To read the argument: `essay/consentism-short.md`, then `essay/consentism.md`. Section XXI (the Ledger) lists what the essay does not claim to have solved.
- To attack the modelling: `reproducibility/README.md`, section "How to attack this work".
- To rerun things:

```
pip install -r requirements.txt
cd reproducibility
python3 run_all.py --list          # Tier 1: 48 standard-library scripts
python3 run_all.py --section 12    # one essay section's scripts
cd integrated_model && python3 extension_N.py   # one Tier 2 extension
```

Scripts must be run from their own directory. Python 3.8+; Tier 2 needs numpy, scipy, networkx, pandas and matplotlib.

## Method, in brief

- **Tier 1** (`sims/`): one script per mechanism, standard library only, each tested against population-average scalars.
- **Tier 2** (`integrated_model/`): an agent-based model of heterogeneous agents on realistic social networks, with extensions A–GG and II; extension HH lives in `sims/` because it builds on a Tier 1 model.
- Findings are reported with caveats. A bug caught in a first version is recorded, not hidden, and a zero difference across a parameter sweep is treated as a bug signal until shown otherwise.

## Limits you should know about

1. **Single source.** One author-process designed the mechanisms and wrote the tests.
2. **Invented parameters.** Roughly sixty percent of Tier 1 parameters have no empirical basis. Extension docstrings flag their own.
3. **Ledgers lag the extensions.** `CLAIMS.md` and `PARAMETERS.md` do not yet cover extensions N–II.
4. **Unmodelled human factors.** Status, tribal identity, ideology, revenge, nationalism, charisma and religion appear in no script.
5. **Simulation shows mechanisms, not the world.** It can show that a rule has a failure mode or that two designs differ in direction. It cannot show that people would behave as modelled.

## Contributing

Useful contributions, in rough order of value:

1. Independent reimplementation of a headline result that either confirms or breaks it.
2. Challenges to a specific invented parameter, with evidence.
3. Mechanisms or failure modes the ledger does not list.
4. Corrections to citations, arithmetic or cross-references.

Open an issue naming the section or script concerned.

## Licence

Released under the [MIT License](LICENSE). Reuse, adaptation and redistribution are permitted, provided the copyright notice is kept. This applies to the code and, as the repository stands, to the essay text as well.
