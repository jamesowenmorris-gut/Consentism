# TIER2_FINDINGS.md — The Integrated Agent-Based Model

## What this is, and how it differs from the original 46 scripts

The original reproducibility package tests each mechanism against a
**population-average scalar**: one number for "trust," one for "coverage," one
for "eccentric project success." That is honest for isolating a single
mechanism, and it cannot represent anything that depends on individuals being
different from each other, or connected to each other.

This tier builds **one integrated model**: `calibration.py` (real-data anchors
for the shape of population heterogeneity) feeding `abm_core.py` (15,000
individual agents — each with their own trust, civic disposition, capacity,
and position in a realistic social network — interacting through coupled
provisioning, labour, trust, and governance subsystems every month), tested by
`experiments.py` (four questions the scalar model could not ask, each run
across multiple random seeds for a confidence interval rather than a point
estimate).

**This is not independent replication.** It is the same author, the same
biases, and a more sophisticated instrument pointed at the same claims. Treat
it as a second, harder test of the essay's mechanisms — one that can fail in
new ways — not as external validation.

## How to run it

```
python3 calibration.py      # ~1s, sanity-checks the population sampling
python3 abm_core.py         # ~5s, calibrates and validates the mature baseline
python3 experiments.py      # ~10 minutes, all four experiments with seed replication
```

Requires numpy, scipy, and networkx (all in the standard scientific Python
stack; not required by the original 46 scripts, which use only the standard
library).

## What went wrong before anything went right

Building this model reproduced, in miniature, the whole history of the
project: four real bugs, caught and fixed in sequence, each one a specific
lesson.

**1. The network had no hubs.** The first network model (Watts-Strogatz)
produced a maximum degree of 11 against a mean of 8 — essentially uniform,
despite the design documentation explicitly claiming a heavy-tailed, hub-based
structure. Fixed by switching to a Holme-Kim power-law-cluster graph, which
gives both realistic local clustering and realistic hubs (max degree 213 in
the same test). *Lesson: a parameter can be documented and simply not used.*

**2. The baseline started already broken.** The first calibration produced a
"mature, high-trust" scenario that collapsed to the trust floor within twenty
months — because the calibration was fitted against an artificially adjusted
population (a boosted civic-engagement floor) that the actual simulation
never used, so the real run was structurally under-resourced from month zero
and a persistent deficit exhausted the buffer and cascaded. Fixed by
calibrating analytically against the real sampled population statistics, and
by adding an automatic post-calibration stability check that would have
caught this before it was reported. *Lesson: calibrate against the population
you actually run, not a convenient proxy for it — and check.*

**3. Three of four experiments were run and reported before being checked
against their own printed numbers.** Experiment A compared only two extreme
starting conditions, both of which were foregone conclusions, and so showed
nothing. Experiment B's interpretive text described a mechanism (unequal
capacity to recover from shortfall) that the reported scenario never actually
triggered, because the baseline never experienced a shortfall. Experiment C
set up a comparison and then never computed the outcome, printing sample
sizes instead of results. Experiment D's own printed data — "single stressor"
collapsing 6/6 seeds on its own — directly contradicted the sentence
describing it as survivable. *Lesson: a plausible-sounding "Reading" paragraph
is not evidence that the experiment behind it worked, and the fix is to check
the printed numbers against the prose before treating either as final.*

**4. A diluted denominator hid a real effect as a fake near-zero.** The first
version of the neighbourhood-trust sub-question in Experiment C computed
funding rates over *all* agents in a trust-quartile group, not just those who
had actually proposed a project — so a 2%-per-month proposal rate diluted
genuine ~35–45% funding rates down to under 1%, making a real signal
unreadable. Fixed by exposing proposer and funded state directly from the
model rather than inferring it from allowance deltas.

All four are recorded here rather than silently corrected, on the same
principle the original package states: *the rate at which errors were found
by accident suggests others remain.*

## Findings

### A. Network diffusion sharply amplifies fragility near the tipping point

This is the most consequential new finding, and it is not in the essay.

Scanning starting trust levels with and without peer-to-peer trust diffusion
(otherwise identical populations, same seeds):

| Starting trust | No diffusion — collapse rate | With diffusion — collapse rate |
|---|---|---|
| 0.45–0.55 | 100% | 100% |
| **0.60** | **10%** | **90%** |
| 0.65–0.70 | 0% | 0% |

Away from the boundary, diffusion makes no difference — a population starting
comfortably above or hopelessly below the tipping point ends up in the same
place either way. **At the boundary itself, adding nothing but peer-to-peer
trust contagion turns a scenario that almost always survives into one that
almost always collapses.**

The mechanism is legible: diffusion pulls each agent's trust toward their
neighbours' average. Where a shortfall hits a few agents and craters their
trust, an aggregate model treats that as a small perturbation to a large
average. A networked model lets that crater pull down everyone connected to
those agents, who pull down everyone connected to *them* — a contagion
process with no counterpart in a population-scalar equation.

**This is a real gap in Section III.** The essay's staged-rollout requirement
targets aggregate trust levels. This finding suggests that near the boundary,
*where* low trust is concentrated in the social network may matter as much as
how much of it there is — a few well-connected distrustful hubs could
plausibly destabilise a population that would otherwise have been safely
above the line. The essay does not currently address this, and probably
should.

*Caveat: based on n=10 seeds per condition at one starting-trust value; the
qualitative direction (diffusion sharpens the transition) is mechanically
clear, but the precise width of the affected trust band is not established
by this sample size.*

### B. No capacity-linked underclass emerges — but the model's channel is narrow

Testing whether heterogeneous capacity (the calibrated proxy for health,
energy, and time availability) produces persistently worse outcomes for the
least-capable decile, even under periodic regional shocks: **no** — trust and
allowance accrual are statistically indistinguishable across every decile
(gap ±0.001 in both, tested WITH periodic shocks after a first, shock-free
version showed nothing to detect at all).

This is a genuine and somewhat reassuring null result, and it should not be
oversold. The model tested exactly one channel: whether low-capacity agents
supply less labour, recover trust more slowly after a regional shortfall, and
therefore fall behind. They do not, in this model, because regional buffers
protect everyone in a region identically regardless of their individual
capacity, and the flat allowance rule (Section XII) does not interact with
capacity at all by design. The model contains **no** representation of the
inequality channels most likely to produce a real underclass — unequal
domestic labour burden, unequal education access, unequal health outcomes —
so this result establishes only that the provisioning-and-trust mechanism
itself is not obviously regressive, not that the architecture as a whole
avoids producing an underclass by any route.

### C. The pluralism gap replicates; a plausible new mechanism does not appear

The base finding from s04 — eccentric projects succeed less often than
conventional ones — replicates in this much richer setting: 56.6% vs 66.4%,
a 9.8-point gap, in the same range as the original population-scalar result.

The genuinely new question — does a proposer's own social-network
neighbourhood trust affect their success, independent of their eccentricity
— returns a null result at a well-powered sample (36.2% vs 35.5% for
eccentrics, 43.2% vs 44.4% for ordinary proposers; roughly 2,800–2,900
attempts per group, effect sizes smaller than one standard error). **The
pluralism gap in this model is driven entirely by eccentricity itself, not by
where an eccentric happens to sit in the social network.** This is a
plausible hypothesis that did not survive testing, and is reported as such.

### D. The compound-stress finding replicates, emergently, once properly calibrated

After the first attempt's miscalibrated "single stressor" (a −25% infrastructure
cut) turned out to collapse the system unaided in 6 of 6 seeds — disqualifying
it as a single stressor — a magnitude scan located a genuinely survivable cut
(−10%, 0/6 collapses) before testing the actual comparison:

| Scenario | Final trust | Collapsed |
|---|---|---|
| Baseline | 0.872 | 0/8 |
| −10% infrastructure alone | 0.861 | 0/8 |
| Regional shock alone | 0.672 | 0/8 |
| **Both together** | **0.010** | **8/8** |

Two stressors, each individually and completely survivable across every
seed, produce certain collapse in combination. This **corroborates** the
compound-stress finding of `s12_economy_03` — but this time the collapse is
not a hand-coded multiplicative penalty; it emerges from thousands of
individual agents independently adjusting their declarations and labour
contributions in response to their own trust, propagating through a real
social network. That is a materially stronger form of evidence for the same
conclusion.

## What this tier does and does not establish

**Strengthened:** the compound-stress finding (D) now has two independent
model structures agreeing, and the pluralism gap (C) survives a much richer
population. Both are more credible than before.

**New:** the diffusion-amplified fragility finding (A) is a genuine
discovery this project did not have — a mechanism by which the essay's own
stated trust dynamics could be worse, in a specific and identifiable way,
than the compartmental model implied.

**Narrowed:** the underclass concern (B) is not supported by the one channel
this model tested, though the model is explicit that it did not test the
channels most likely to matter.

**Not established by any of this:** that real humans behave as these agents
do, that the calibrated parameters describe any actual population, or that
this model's disagreements with the compartmental model (where they exist)
resolve in this model's favour rather than the other way round. Two models
built by the same author agreeing is weak evidence. Two models built by the
same author disagreeing, as they do nowhere in this run but plausibly could
in a different one, would be worth taking seriously precisely because it is
harder to produce by accident than agreement is.

## Extensions — hardening and extending the initial findings

Two further scripts (`extension_A.py`, `extension_B.py`) push on the results
above: one makes the diffusion finding rigorous rather than a single data
point, the other tests a specific essay claim that had never been simulated
at all before this model existed.

### Extension A — the diffusion finding, mapped properly

The original result (10% → 90% collapse from adding diffusion, at one
starting-trust value, ten seeds) was suggestive but thin. Mapping a finer
grid of starting trust against four diffusion rates, twelve seeds each,
revealed something more precise than "diffusion moves the threshold":

| Starting trust | No diffusion | Weak (0.03) | Moderate (0.06) | Strong (0.12) |
|---|---|---|---|---|
| ≤0.58 | 100% | 100% | 100% | 100% |
| **0.60** | **25%** | **67%** | **100%** | **100%** |
| ≥0.62 | 0% | 0% | 0% | 0% |

**Diffusion does not shift the safe/unsafe zones. It eliminates the
probabilistic zone between them.** Without diffusion, a population sitting
exactly on the boundary has genuine seed-to-seed uncertainty — a real
coin-flip, arising from which agents happen to be unlucky first. With even
mild diffusion, that uncertainty collapses into near-certainty one way or
the other. The mechanism is legible: diffusion synchronises the population,
so early bad luck for a few agents drags down everyone connected to them
before the situation can resolve independently elsewhere.

A second test asked a sharper question: does it matter *who* holds the
distrust, not just how much exists? Holding population mean trust fixed and
varying only whether the lowest-trust agents are randomly placed or
concentrated on the network's highest-degree hubs:

| Mean trust | Random placement | Hub-concentrated |
|---|---|---|
| 0.62 | **0% collapse** | **100% collapse** |
| all other tested values | Both conditions agree | |

**The identical average level of societal trust is either perfectly safe or
certainly catastrophic, depending only on whether the distrustful minority
happens to be well-connected community figures or ordinary, peripheral
people.** This is not in the essay. Section III's staged-rollout requirement
targets an aggregate trust level; this finding says the *distribution* of
distrust across a social network matters independently of its average, at
least near the boundary — and suggests transition strategy (Section XVIII/
XIX) should prioritise building trust among well-connected people
specifically, not merely raise the population average by any means.

*Caveat, stated plainly: the transitions above are sharper than should be
trusted as a real-world prediction. This model has few independent sources of
individual-level noise beyond capacity, disposition, and network position; a
real population has far more idiosyncratic variation (personal history, local
information, individual psychology) that would probably blur this knife-edge
considerably. The direction and mechanism are solid. The precise sharpness of
the cliff is very likely a model artefact.*

### Extension B — testing the diaspora-tie claim directly

Section XVII/XIX claims diaspora relationships carry a network's reliability
reputation into low-trust regions faster than infrastructure can travel — a
specific, network-structural claim that no scalar model could test, because a
population-average has no concept of a "tie" between two communities.

The first attempt at testing this taught the same lesson as everything else
in this project: it placed the destination community at trust 0.30 with a
resource shortfall on top, which is so deep in the certain-collapse zone
(per Extension A, anything below ~0.58 collapses regardless of intervention)
that no plausible number of diaspora ties could have mattered, and none did
— a flat null across every condition tested, which was a design failure, not
a finding. Corrected by starting the destination near the actual tipping
boundary (0.58, matching Extension A) with no confounding resource shortfall,
isolating the trust-diffusion channel specifically:

| Cross-ties (of 6,000) | Destination trust @36mo | Collapsed |
|---|---|---|
| 0–20 | 0.010 | 8/8 |
| 60–400 | **0.116** | 7/8 |

And the decisive comparison — does connecting *specifically to a trusting
population* matter, or would any extra connectivity do:

| Extra ties | Cross-community (diaspora) | Within-community only |
|---|---|---|
| 150 | **0.116** | 0.010 |
| 400 | **0.117** | 0.010 |

**The mechanism is real and specific, not an artefact of general network
density.** The same number of extra ties added *within* the low-trust
community produces no effect whatsoever; only ties connecting to the
already-trusting population help. This directly confirms the essay's claim
is about the right thing.

**But "a handful" undersells what is actually needed.** No effect appears at
all below roughly sixty cross-ties per six thousand people — about one
percent of the population needing a cross-community connection — and even
above that threshold, ties cushion the collapse (raising the trust floor
roughly tenfold) rather than reliably preventing it at this near-boundary
starting point. The essay's phrasing should be revised from "a handful of
relationships" to something closer to "a small but non-trivial share of the
population maintaining cross-community ties" — a real effect, more expensive
to obtain than the current text implies, and better described as raising a
population's odds and softening its worst outcomes than as guaranteeing safe
passage.

## Extension caveats specific to these two scripts

Both extensions use a simplified trust-sampling method (direct normal draws
around a target mean) rather than the full calibrated distribution from
`calibration.py`, in order to hold the population mean and shape precisely
constant across compared conditions — a deliberate simplification for
controlled comparison, not an oversight, but one more departure from the
"real" calibrated population than the base model already represents.

### Extension C — does the justice system interact with provisioning collapse?

`s07`'s five scripts modelled the justice architecture in isolation:
material security's effect on violence was a fixed, exogenously-chosen sweep
value. In the essay's own architecture, material security is not fixed — it
is precisely what Section III's trust dynamics can collapse. `extension_C.py`
adds a justice/restraint layer to the integrated model (`JusticeIntegratedModel`
in `abm_core.py`) and asks whether the two subsystems, tested together rather
than separately, reveal anything neither could alone.

**C1 — a trust collapse drags the justice system down with it.** Comparing an
otherwise-identical stable population against one undergoing the founding-era
collapse of Section III: the stable population's restrained rate rises
modestly (11→40 per 100k over 36 months); the collapsing population's rises
far more (22→232), alongside roughly double the victimisation rate (12.5 vs
5.6 per 100k per month). Material insecurity produced by a provisioning
collapse manifests concretely as more people needing restraint — a channel
`s07`'s fixed-parameter model could not show, because its material-security
input never moved once a sweep value was chosen.

**C2 — restraining people worsens the shortfall, but only modestly.** The
first attempt at this test — comparing the full model against a variant
where restrained agents keep contributing labour — was run deep in the
certain-collapse zone, where both variants collapsed completely regardless
and nothing could be learned; the same design error as elsewhere in this
project, corrected by moving to trust 0.60, the model's actual tipping
boundary (independently confirmed by matching Extension A's finding almost
exactly: 25% collapse at the same starting point). There, the two variants
produced the *same* collapse count (6 of 20 seeds each) but a small,
consistently-directional gap on every continuous metric — the
labour-removal variant ran slightly worse on trust (0.388 vs 0.409),
coverage (0.81 vs 0.83), and restrained population (112 vs 106). **The
channel is real and points the expected way, but its magnitude is modest
relative to the dominant trust-collapse dynamics even at the boundary where
it has the most room to matter.** Worth reporting precisely because it is
not dramatic: a mechanism that exists but is secondary is a different,
equally honest finding from one that dominates or one that is absent.

**C3 — the strongest and most important result of the three.** `s07`'s
central design correction was that raising support-obligation effectiveness
from 0% to 30% collapsed the restrained population by roughly an order of
magnitude — the fix that solved the original "restrain until safe" bug.
Tested here under simultaneous provisioning collapse, the same 0%→30% range
produces only a **6% reduction** (292 → 275 restrained per 100k). **Compound
stress substantially degrades the effectiveness of a fix that was validated,
correctly, in isolation.** The mechanism is legible once named: the support
obligation reduces the propensity of people *already* restrained — it treats
the stock. Under provisioning collapse, the *inflow* of newly-dangerous
people (driven by collapsed material security raising everyone's baseline
propensity) rises faster than any plausible support programme can process
outflow. Section VII's fix solves a stock problem. Compound stress turns the
justice system's central challenge into a flow problem, which no amount of
support-side policy addresses on its own — the fix that matters more, per
this finding, is preventing the provisioning collapse that drives the inflow
in the first place, which is exactly the emphasis Section VII already places
on prevention over restraint, now with a specific mechanism explaining why
that ordering matters even more than the original text argued.

**This is a real, previously undocumented dependency between two of the
essay's most heavily-revised sections**, and it was invisible to both `s07`
(which held material security fixed) and `s12`'s compound-stress modelling
(which did not include a justice subsystem at all). Section VII should
probably state explicitly that its justice architecture assumes Section III's
provisioning guarantee is holding, and that a provisioning collapse is also,
by this mechanism, a justice-system crisis.

### Extension D — is the hub-concentration finding robust?

Extension A's most striking result (identical average trust, 0% collapse
with random distrust placement versus 100% with hub-concentrated placement)
was shown at exactly one setting. Before treating it as more than a curiosity,
`extension_D.py` swept population size, network density, and diffusion rate.

**Robust across an order of magnitude in population size (5,000 to 20,000)
and network density (mean degree 4 to 24): the gap stayed exactly 0% vs
100% at every combination tested.** That flatness is itself informative
rather than merely convenient — it is consistent with a small-world property
of the underlying network (path lengths stay short across this whole
density range, so *whether* a cascade eventually completes stops depending
on exact connectivity, even though *how fast* it completes probably still
does; this snapshot-based metric cannot distinguish the two, which is a
genuine limit of the test rather than of the finding).

**Diffusion rate is where the real structure is.** Narrowing the range
precisely: the hub-concentration effect is entirely absent at diffusion
0.020, rises smoothly through 10% (0.023), 50% (0.026), 80% (0.029), and
reaches 100% by 0.035 — a proper transition band, not a step function, and
the random-placement condition stays at 0% throughout the entire range.
**The mechanism only engages once diffusion crosses a specific, identifiable
threshold, and is fully absent below it.** This is reassuring in the way a
correctly-behaving mechanism should be: a claimed mechanism that vanishes
exactly when its own precondition (sufficient peer-to-peer diffusion) is
removed is behaving as its explanation says it should, which is better
evidence for the mechanism being real than uniform results across every
setting would have been.


### Extension E — adversarial hub-targeting: a concrete number for Section XVII

Section XVII argues that fabricating a shortage narrative is the cheapest
attack available against this architecture. Extensions A and D established
that *where* distrust sits in a network matters enormously. `extension_E.py`
combines them: can a hostile actor who identifies a population's most
connected members and targets them specifically achieve collapse far more
cheaply than an undirected campaign reaching the same number of random
people — and does a concrete, realistic defence neutralise it?

The first attempt repeated the project's most common mistake one more time:
it started the population deep in the safe zone (trust 0.85) and found no
effect at any attack size up to 15% of the population directly crashed —
a 15% hit only moves the population *average* to about 0.74, nowhere near
the 0.60–0.65 danger zone Extensions A and D had already located, so the
attack had no room to matter. Scanning starting trust to find where an
attack actually gets traction located it precisely at 0.64.

**E1 — the cost of a targeted attack, quantified.** At a starting trust of
0.64 (comfortably safe against an undirected attack, per Extension A/D):

| Attack size (share of population) | Random targeting | Hub targeting |
|---|---|---|
| 2% | 0% | **50%** |
| 3% | 0% | **92%** |
| 4% | 0% | **100%** |
| 6% | 25% | 100% |

Random targeting shows no effect at all below 6% of the population, and has
not reached certainty even there. Hub targeting reaches certainty at 4%.
**A disinformation campaign reaching a well-chosen four percent of a
population is a more effective attack than one reaching six percent chosen
at random, and the gap widens further below that.** This gives Section
XVII's qualitative "cheapest attack" claim an actual number, and the number
is more alarming than the qualitative claim alone conveyed.

**E2 — the intended test failed by construction; what it revealed instead
is more useful.** The defence was meant to compare "reinforce exactly the
nodes that will later be attacked" (M=K) against broader outreach (M=2K,
M=5K). M=K produced no benefit whatsoever — but this is an artefact of the
test's construction, not a finding: the attack code always applies after
the defence and targets the identical top-K node set, so it simply
overwrites the reinforcement it just applied. M=K could not have shown
anything else, and should not be read as "perfect targeted defence
doesn't work."

What M=2K and M=5K showed, unprompted, is more interesting than what was
being tested for: **defending a wider ring of secondary hubs — not the
exact nodes later attacked, just a broader set of well-connected people —
reduced collapse probability to 0% at every attack size tested**, even
though the directly-attacked primary hubs still crashed to near-zero trust
in every condition. The mechanism this suggests: it is the *secondary* hub
layer that carries a cascade outward from wherever an attack actually
lands, and insulating that layer works without needing to predict exactly
who will be targeted. If this holds up under further testing, it is a
genuinely actionable and realistic design recommendation — proactive
reliability communication prioritised broadly by network centrality,
applied as a continuous standing practice rather than a response to a
specific threat, since the defender does not need to guess correctly who
an attacker will choose.

*Caveat: this finding emerged from a construction accident in the
comparison rather than a deliberately designed test of the secondary-hub
mechanism, and deserves a purpose-built follow-up (varying which ring is
defended, independent of the attacked set, across more attack configurations)
before being treated as established rather than suggestive.*

### Extension CC, continued — correcting the rotation carve-out after an external critique

A document arrived presenting itself as an independent replication of
Extension CC's findings, formatted with the same tables and conventions as
the genuine work in this project. Given this project's prior experience
with documents in that exact register turning out to mix real and
fabricated elements, none of its specific claims were taken at face value.
Instead, everything checkable was checked directly against the actual
code on disk.

**One claim in the critique did not correspond to how the real code
works, and is flagged rather than accepted.** It described a bug in which
exempt workers' tasks were "restored after a global shuffle," duplicating
specialised task slots. The actual code does no such thing — each
rotating agent receives an independent random draw from the tier values;
there is no shared pool of task slots to duplicate, and no permutation
step of the kind the critique's fix presupposes. This means the critique's
specific alternative table was very likely testing a differently
-structured model, not replicating this one, and its precise recovery
percentages cannot be verified against what was actually built here.

**But checking directly against the real code surfaced a genuine error
independent of the critique's own numbers.** The "specialised" tier
exempted from rotation in the original CC6 result is, by construction, the
top third of the population by ability — confirmed directly by rerunning
the actual code, not inferred from the critique. The essay's prose
describing this as "the narrow, genuinely specialised slice" and invoking
"the surgeon" mischaracterised its own finding's scale. A third of the
workforce permanently exempt from rotation is not a narrow carve-out. This
was a real mistake, caught by verification against the original code
rather than by trusting either the critique or the original prose.

**The critique's proposed alternative — decoupling shared-burden hours
from primary-task reassignment — was genuine and worth testing on its own
merits, independent of the surrounding document's reliability.** Modelled
directly: everyone contributes a small, equal, additional share of hours
to generic work on top of their matched primary assignment, rather than
having their entire assignment periodically reassigned. Compared against
the tiered exemption at matched generic-labour output, the two approaches
retain close to the same aggregate capacity — the exemption bought no
real efficiency advantage the hours-based alternative doesn't already
match. What the hours-based version provides that the exemption cannot is
universal participation: nobody's category of work sits permanently
outside the rotation that applies to everyone else.

### What this means for the essay

The passage has been corrected on both counts. The exemption's true scale
is now stated honestly rather than implied to be small. And the design
recommendation itself has changed, from a tiered exemption to
hours-denominated shared burden — not because the exemption was
inefficient, but because it created exactly the kind of permanent,
visible two-class structure this architecture's legitimacy depends on
avoiding, which the original passage did not notice it was proposing.
This is the first instance in the project of a claim being corrected
specifically because an external critique's central diagnosis was right
even though key details of its supporting evidence could not be verified
and one specific claim did not match the actual code at all. Both things
were true at once, and treating them as inseparable — either accepting
the whole document or dismissing it whole — would have missed a real
error this project's own verification standard exists to catch.

### Extension CC, further work — does capability matching's protection hold during the thin-allowance founding years?

A critique of the essay proposed an untested elaboration on Extension CC:
that matching's protective effect against ability-linked outside-option
pull "fixes most of this, but not during the first two generations, when
the personal allowance is thinnest." This connects Extension CC's
participation-channel model, which held the credit rate fixed throughout,
to the essay's own established, real dividend trajectory — allowances
rising from a fifth of the need-budget at founding to parity around year
ninety — and tests whether matching's relative protection genuinely
weakens during the early, thin-allowance years as claimed.

**The result is the opposite of what was proposed, confirmed stable across
seeds with essentially no variance.** Relative protection from capability
matching — the ratio of full-match to no-match capacity — was 2.457x at
founding and fell steadily to 1.226x by year ninety, holding flat
thereafter. **Capability matching's protective value is largest exactly
during the thin-allowance founding years, not weakest.** The mechanism is
a genuine saturation effect in the participation model: at maturity, the
flat credit rate alone is already strong enough to beat most citizens'
outside option, so an additional match bonus faces diminishing returns:
participation is already close to its ceiling without help. At founding,
the flat rate alone is losing decisively against the outside option, so
the identical match bonus does much more proportional work, pulling
participation back from what would otherwise be a severe shortfall.

**A further test found this compounds usefully: a stronger match effect
provides even more relative protection, and provides it most where the
founding years need it most.** Raising the match effect from 0.35 to 0.90
increased relative protection at founding from 2.457x to 4.985x, while
the same increase at maturity only reached 1.360x. Investment in genuine
task fit, tools, and autonomy is highest-leverage precisely during the
founding period this architecture already identifies as its hardest
stretch, not despite it.

One honest qualification travels with this finding: absolute capacity is
low everywhere during the founding years, in both the matched and
unmatched conditions alike, simply because the flat credit rate is thin
for the whole population, not specifically for high-ability citizens. This
is not a new hardship Extension CC discovered — it is the same founding
-generation sacrifice the essay already states plainly elsewhere. What
this extension adds is narrower and more useful: given that hardship
exists regardless, capability matching is not a founding-era luxury to
defer until abundance arrives. It is one of the highest-leverage things
available precisely because abundance has not arrived yet.

### What this means for the essay

The critique's specific claim does not hold, and the corrected finding
points the opposite direction with a real design implication: the essay
should state that capability matching is not merely compatible with the
founding period's thin allowances, but is disproportionately valuable
during exactly that period, and should be prioritised early rather than
treated as a refinement to introduce once the dividend matures.

### Extension DD — is there a real minimum viable size for a community adopting this framework?

A critique proposed that the essay's growth-risk story is one-sided —
worried almost entirely about growing too visibly, silent on whether a
community can stall below self-sustaining scale. The essay's own real
adoption modelling establishes that growth happens by arrival, not
migration ("it arrives where they already live"), which solves the
growth-rate problem but says nothing about whether a small place, once it
adopts, can actually run itself. This tests that directly: not an
aggregate labour shortfall, but a coverage problem — whether a small
population can, by pure sampling variance, simply have nobody drawn to a
critical sector at all.

Anchored to the essay's own established skill-mix ratios (care at roughly
four-fifths of requirement, research at nearly double, restoration a
third above, sanitation and maintenance at two-thirds), a ten-sector model
was built and validated against those real figures before testing at
small population sizes (reproducing 0.85x, 1.42x, 0.71x, and 2.12x against
real targets of 0.80x, 1.33x, 0.67x, and 2.0x — directionally and
magnitudinally close, given six of the ten sectors' interest levels had no
specific anchor and were set near parity as the simplest defensible
assumption).

**The threshold is sharp and real.** The probability that at least one
sector has literally zero people drawn to it fell from 100% at ten
people, to 35.8% at fifty, to 5.3% at a hundred, to negligible (under 1%)
by two to three hundred. **A community of fifty people adopting this
framework in isolation faces better than a one-in-three chance that some
essential sector — overwhelmingly governance or research, the two
thinnest by requirement share — has nobody covering it at all, through no
failure of aggregate effort or willingness.** The mechanism is exactly
what the essay's own requirement-share numbers predict: the smallest
-requirement sectors are the most exposed to small-sample variance,
confirmed directly (governance and research together accounted for
roughly three-quarters of all zero-coverage failures at n=50).

### What this means for the essay

This is a genuine, previously untested finding, not a contradiction of
anything already established — it sits naturally beside the adoption
-by-arrival result rather than against it. The natural resolution is
already present in the essay's own design rather than requiring a new
mechanism: membership in degrees and subsidiarity mean a small community
was never meant to be locally self-sufficient in every sector, and
networked connection — a regional governance body, the global education
platform Section VI already links every commons to — is the answer this
finding gives a number to rather than a new problem it leaves open. The
one thing this does not resolve, and should not be presented as resolving,
is whether networked coverage is fully adequate for sectors like
governance where local presence may carry independent legitimacy value
beyond what remote connection alone provides — that remains a real,
separate question.

### Extension EE — does rapid growth create a real ceiling through consumption-before-contribution?

A critique proposed that new members drawing on the unconditional floor
before they can contribute creates a growth-rate ceiling, via a mechanism
never tested against Section III's established trust bistability — only
demand shocks and capacity shortfalls had been tested against that
mechanism before. This builds a fresh, deterministic aggregate model
(population growth does not fit the fixed-n array structure the shared
abm_core.py model was built around, so this was built separately rather
than risking the file every other extension depends on) anchored to the
essay's own real supply-demand ratio, with the specific ramp-up delay and
growth rates swept and flagged as invented.

Two calibration errors were caught before any result could be trusted,
consistent with this project's record. The first attempt found trust
never moved at all, at any growth rate up to 100% annually — the supply
ratio had been calibrated assuming only half the population contributes,
then applied to a fully-settled starting population, producing a
permanent, unrealistic double surplus large enough to absorb any shock.
The correction overshot in the other direction, collapsing even the
zero-growth validation case, because the starting trust level did not
actually represent a stable equilibrium under the corrected ratio. Solving
exactly for the ratio that balances supply and demand at the starting
trust level, with a modest real-world safety margin, fixed both.

**A real, sharp growth-rate ceiling exists, confirmed deterministic across
seeds (this model has no stochastic elements in its core dynamics, so
seed-to-seed identical results are expected, not evidence of anything
beyond the model's own determinism).** Steady annual growth up to 20% left
trust stable and high (0.980) across a fifteen-year horizon. At 25% and
above, trust collapsed into the same bad equilibrium Section III's
bistable dynamics already describe (0.020), and did not recover within the
tested horizon. **The threshold sits precisely between 20% and 25% annual
growth at this calibration** — confirming Point 6's proposed mechanism is
real, not merely plausible-sounding.

**The essay's own "tipping" scenario — lumpy, single-wave growth from mass
exit rather than steady expansion — showed the identical threshold
structure.** A single influx up to 20% of the existing population
recovered fully; 35% and above did not. This is a genuine, previously
undrawn distinction the essay's tipping language does not currently make:
the mechanism that makes tipping attractive (large numbers of people
leaving failing legacy systems at once) is also close to the mechanism
that could break the receiving community if the wave is large enough
relative to what already exists.

**The ramp-up period is a strong, genuine design lever, not a fixed
constraint.** Shortening the delay before a new joiner becomes a full
contributor from twenty-four months to three raised the safe growth
ceiling from roughly 10% to nearly 100% annually. Faster, better
-resourced integration support does not merely help new members settle in
faster for its own sake — it directly and substantially expands how fast
the whole system can safely grow.

### What this means for the essay

This belongs beside the tipping and gradualism passages as a genuine,
previously unstated boundary condition, not a contradiction of either. The
essay's existing gradualism argument (Section III's staged rollout) is
about trust-building during launch; this is a distinct, later-stage risk
about growth rate once a system is already running, and the essay should
name both rather than let the existing gradualism discussion imply the
growth question is already covered. The actionable finding is the
ramp-up lever: this argues for treating rapid integration support —
helping new members become effective contributors quickly — as core
infrastructure for handling a tipping-point surge, not an afterthought to
the provisioning guarantee itself.

### Extension FF — can a founding community fail from growing too slowly?

Extension EE tested only the upper bound on growth. A critique proposed the
lower bound was untested and asymmetric — that a community growing too
slowly might never reach safe scale before some other failure catches it.
This combines three established results directly: Extension EE's growth
dynamics, Extension DD's actual coverage-risk function (imported and
called directly, not re-derived), and Extension CC's real, anchored
allowance trajectory driving an attrition mechanism distinct from EE's
trust-bistability channel.

A real bug was caught before trusting anything: the first version checked
DD's coverage risk every month, compounding an already-substantial risk
into a 100% coverage-crisis rate at every join rate tested, from 3% to
50% annually — the same zero-differentiation signature this project has
repeatedly learned to distrust rather than report. DD's figure represents
a snapshot of a population's skill and interest composition, not something
that re-rolls independently every month; checking it annually instead
produced a real, monotonic pattern.

**A genuine floor exists, confirmed distinct from Extension EE's
ceiling.** Join rates at or below 10% annually failed completely — 30 of
30 trials ended in a coverage crisis, none reached safe scale. Success
began appearing at 15% and rose with rate: 4 of 30 at 20%, 11 of 30 at
30%, 16 of 30 (53%) at 50%. **Even healthy growth rates were not reliably
safe in this model** — worth stating plainly rather than rounding up to a
clean "problem solved" threshold, since several invented parameters (the
baseline attrition rate, the hardship multiplier linking thin founding
-era allowances to elevated attrition, and the probability that a coverage
gap actually converts into a crisis) all affect exactly how severe this
looks, and only the qualitative floor-exists finding should be treated as
solid.

**The safe corridor between this floor and Extension EE's ceiling may be
narrow or absent specifically at founding scale.** Rates fast enough to
meaningfully clear the coverage-crisis floor (30-50%+) sit close to or
above the 20-25% ceiling EE established — but EE validated that ceiling
starting from a large population (n=10,000), where a given percentage
represents a very different absolute number of new joiners than the same
percentage applied to a founding population of thirty. This is a real,
previously undrawn distinction: the two thresholds were tested in
different regimes, and whether they actually squeeze a founding effort at
small scale, or merely appear to because both were expressed in the same
percentage units, is not fully resolved by either model alone.

### What this means for the essay

The critique's proposed asymmetry is confirmed real rather than merely
plausible: growth can fail from being too slow, through a mechanism
genuinely distinct from Extension DD's static minimum size and Extension
EE's upper bound. The essay should name this as a third, separate boundary
condition alongside the other two rather than treating the growth question
as settled by the ceiling alone. The corridor question is the more
important and less certain finding — it points toward founding efforts
needing active cultivation of early growth (the diaspora-tie and funded
-welcome mechanisms Section XIX and Section V already establish) rather
than treating slow, cautious growth as costlessly safe, but the precise
width of any safe corridor at small founding scale specifically remains
open and should be stated as open rather than resolved.

### Extension GG — is the labour requirement's response to partial education delivery a slope or a step?

A critique proposed that the essay's labour arithmetic has no graceful
degradation: partial delivery of the ~30% education-driven requirement
reduction (429 hours toward roughly 290) fails as completely as no
delivery at all, because the underlying mechanism is the same trust
bistability Extension EE already validated for growth. This reuses that
identical mechanism rather than inventing a new one, calibrated exactly at
the real baseline (429 hours, ~50% participation) by solving for
equilibrium directly rather than asserting a plausible-looking supply
rate — the discipline Extension EE's own calibration bug taught this
project to apply from the start rather than after a null result.

**The step function is confirmed, and sharper than proposed.** Sweeping
requirement level and participation rate together across a six-by-six
grid, the result was almost perfectly binary — nearly every cell landed
clearly stable (trust above 0.7) or clearly collapsed (trust below 0.3),
with essentially no intermediate cases. A fine-resolution check at the
observed boundary found the transition complete within a single
percentage point of participation (45% collapsed, 46% stable, at the
429-hour baseline) — genuinely razor-sharp, not merely mostly-binary.

**But the danger zone is more precisely characterised than "partial
delivery fails," and the more useful finding is where it doesn't bite.**
Testing a realistic transition path — requirement falling from 429 toward
290 as education delivers, participation rising in step from 50% toward
55-60% as the same maturing institutions presumably also improve civic
engagement — stayed completely stable throughout, never approaching the
boundary at any point along the path. **The step function is real, but it
specifically threatens a transition where the requirement improves while
participation lags behind, not partial delivery as a category.** A
well-managed transition where both move together appears safe by this
modelling; an uneven one, where automation or education gains arrive
without a matching rise in willingness to contribute, does not.

**One discrepancy is reported rather than resolved.** The critique's
specific reported failure at 340 hours and 50% participation did not
replicate here — that combination was stable in every test, including
with the severity multiplier pushed to double the critique's own flagged
range. This was checked directly rather than assumed away, and the most
likely explanation is what the critique's own methodology note already
established for a different combination: a genuinely different codebase
with different specific calibration choices, not a fabricated number. The
qualitative shape (a sharp, near-binary threshold) is confirmed
independently. The precise location of that threshold is calibration
-sensitive and should not be read as validated to the exact hour.

### What this means for the essay

This is the third real-world manifestation this project has found of the
same underlying trust-bistability mechanism — growth rate (Extension EE),
now the labour requirement's response to partial delivery. The essay
should state the danger precisely rather than in the coarse terms the
critique proposed: the risk is not partial delivery itself, which a
well-managed, evenly-paced transition survives completely, but delivery
of the easier half of the bargain (automation, education) without the
harder half (sustained participation) keeping pace. That is a sharper and
more actionable claim than either "partial delivery is safe" or "partial
delivery fails," and it points toward a specific design implication: the
transition should be paced by the slower of the two variables, not the
faster one.

### Extension HH — what margin does staged rollout actually need?

The original s03_provisioning_01 script established that staged rollout
succeeds where immediate rollout fails even at double capacity, but its
own sweep never tested headroom below 1.15x or exactly 1.0x. A critique
proposed this was a real gap: the essay's prose states staging is required
without stating what margin the staged version itself needs, and a
founding community could reasonably read "staged rollout works" as license
to provision to exact calculated need. This extends the original script
directly — importing and calling its actual `run_staged` function
unchanged, with the real hoarding factor (1.5, not the 2.5 the critique
cited, which most likely referred to a different severity-multiplier
parameter in Extensions EE and GG rather than this script's own hoarding
mechanism) — rather than reconstructing an approximation of it.

**Staged rollout does not hold at bare parity, confirmed directly and
precisely.** At exactly 1.0x headroom, every stage duration tested — 36,
60, and 90 months — collapsed into the same spiral immediate rollout
produces, claims settling at 2.50x true need. **Gap 3's core concern is
correct: staging alone is not sufficient. A minimum margin is required
even with proper, gradual category-by-category opening.**

**The precise trade-off between stage duration and required margin is now
mapped, and it is sharper than a single number.** At 24-36 months of
staging, no headroom up to 1.35x achieved stability at all — staging too
quickly fails regardless of how much buffer is carried. From 48 months
onward, longer staging genuinely reduces the margin needed: 1.34x at 48
months, 1.26x at 60, 1.15x at 90, 1.11x at 120. **A founding community has
a real, actionable choice between two levers — stage faster and carry more
buffer, or stage slower and carry less — rather than a single fixed
requirement**, and the essay's current prose states neither the existence
of this trade-off nor either lever's actual cost.

### What this means for the essay

Section III's staged-rollout passage should state a concrete minimum
rather than leaving "staging is required" as an unquantified instruction.
The honest, actionable version is the trade-off itself: roughly a
quarter to a third above bare calculated need if opening categories over
four to five years, falling toward a tenth above need if the process is
stretched past eight to ten years. Provisioning to exact parity, however
carefully staged, is not a safe reading of the essay's current prose, and
the essay should say so plainly rather than let a founding effort discover
the margin the hard way.

---

## Extension II: the founder opinion results depend on when the run stops

**What prompted it.** Extensions F and R read opinion after a fixed 40
rounds, with one committed group and everyone else free to move. No script
checked whether 40 rounds was near equilibrium.

**It is not.** In that model every free agent ends at the committed group's
view. At n=1,000 the founder/random ratio falls from 2.07x at 40 rounds to
1.00x at 640. At n=20,000 it falls from 11.85x at 40 rounds to 1.23x at
2,560. The published ratios measure speed of spread. In R2, all three
conditions (no office, founders hold it, rotation) reach 0.9500 by 640
rounds.

**The underlying finding survives a test with no horizon.** Founders hold
0.95, 100 random later members hold 0.05, and the equilibrium is solved
exactly. Founders' share of the outcome (0.50 = no advantage): 0.801 at
n=1,000, 0.868 at 3,000, 0.895 at 6,000, 0.936 at 20,000.

**Remedies at n=3,000.** No office 0.868; founders hold office 0.940; office
rotates every 5 rounds 0.868; disagreement obligation 0.840 (strength 0.2)
and 0.779 (0.5). Rotation removes the office's effect entirely and does not
touch positional advantage.

**Controls.** Preferential attachment 0.868; newcomers befriend members at
random 0.649; small world with no arrival order 0.498.

**A bug caught in the first version.** The small-world control first read
0.118, because node IDs 0-99 form one contiguous block on the ring. Shuffling
the labels fixed it.

**Limits.** Synthetic networks, invented weights, opinions that only average.
Not rechecked: Extension Q's radicalisation result, which starts from a
40-round opinion state, and other fixed-horizon results such as Extension Z.

### What this means for the essay

Section XX and the Ledger should drop the reading of the 12x and 33x figures
as lasting influence, report the equilibrium shares instead, and stop saying
rotation closes the opinion gap.

### Two more results checked (II5, II6)

**Extension Z.** The hub/random ratio is 6.40x at 30 rounds, 1.90x at 300 and
1.00x at 3,000. With the disagreement obligation at 0.5, belief under hub
seeding is 0.331 at 30 rounds and 0.981 at 300: it delays and does not
contain. With free agents anchored on their initial doubt the hub advantage
is lasting (7.55x at a=0.5, 1.50x at a=0.99). Hub-pool counter-messaging
holds belief near 0.51 out to 3,000 rounds.

**Extension Q2.** The script prints 0.00% neutral and 0.02% founder-shifted,
which does not support "more than three times". It also had no random-group
control. Across severities 0.55-0.70 founder-shifted exceeds both neutral and
random-shifted, by 2.5x or more, so the direction holds. It still starts from
a 40-round opinion state: with enough rounds, any committed group produces the
same shift.

## Extension JJ: how large is a patron's advantage?

Extension I3 used one network, one comparison member and 40 rounds, and its
rounded printout hid a ratio of about 29x (revoked) and 63x (never revoked).
Across three networks and 40 comparison members:

| Test | Revoked | Never revoked |
|---|---|---|
| 40 rounds | 10-22x | 24-46x |
| 2,560 rounds | 9-18x | 20-33x |
| Opposed views, settled (median) | 16-27x | 40-64x |

The advantage fades slowly with a single source and persists when two opposed
views are run to equilibrium. The size depends heavily on the network.
