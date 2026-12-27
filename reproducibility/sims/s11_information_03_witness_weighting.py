"""
v30: WITNESS ATTESTATION — what makes distributed verification robust?
=====================================================================
Proposal: witnesses attest to events, their testimony weighs toward an agreed
truth, and unresolved cases escalate to an investigation group.

The mechanism's viability turns on how attestations are aggregated. Three
schemes compared under three conditions.

SCHEMES
  count        — majority of attestations decides
  independence — attestations weighted by whether the witness observed
                 independently (before seeing others' accounts)
  bayesian     — independence weighting plus explicit modelling of correlated
                 error (witnesses sharing a vantage point, a source, or a motive)

CONDITIONS
  honest       — independent witnesses, ordinary observational error
  cascade      — later witnesses are influenced by earlier public attestations
  coordinated  — a bloc attests in unison to a falsehood (a community closing
                 ranks, or an interested group organising)

Real anchor: eyewitness misidentification is the largest single contributor to
wrongful convictions later overturned by DNA evidence. Confident consensus and
accuracy are different things.
"""
import random, statistics

TRIALS = 3000

def event(scheme, condition, n_witnesses=25, base_accuracy=0.72,
          cascade_strength=0.75, bloc_share=0.4, seed=1):
    rng = random.Random(seed)
    correct = 0
    for t in range(TRIALS):
        truth = 1
        attestations = []   # (claim, independent?)
        public = []
        for i in range(n_witnesses):
            if condition == "coordinated" and i < int(n_witnesses*bloc_share):
                claim = 0                      # bloc attests falsely, in unison
                independent = False
            elif condition == "cascade" and public and rng.random() < cascade_strength:
                claim = public[-1]             # copies the prevailing account
                independent = False
            else:
                claim = truth if rng.random() < base_accuracy else 1-truth
                independent = True
            attestations.append((claim, independent))
            public.append(claim)
        # aggregate
        if scheme == "count":
            score = sum(1 if c else -1 for c,_ in attestations)
        elif scheme == "independence":
            score = sum((1 if c else -1)*(1.0 if ind else 0.15)
                        for c,ind in attestations)
        else:  # bayesian: independence weight + saturating returns on agreement
            pos = sum(1 for c,ind in attestations if c and ind)
            neg = sum(1 for c,ind in attestations if not c and ind)
            dep_pos = sum(1 for c,ind in attestations if c and not ind)
            dep_neg = sum(1 for c,ind in attestations if not c and not ind)
            # dependent attestations contribute logarithmically, not linearly
            import math
            score = (pos + math.log1p(dep_pos)) - (neg + math.log1p(dep_neg))
        if score > 0: correct += 1
    return correct/TRIALS

print("="*88)
print("AGGREGATION SCHEME vs CONDITION (accuracy of derived account)")
print("="*88)
print(f"{'scheme':<20}{'honest':>14}{'cascade':>14}{'coordinated bloc':>20}")
for scheme in ["count","independence","bayesian"]:
    row=f"{scheme:<20}"
    for cond in ["honest","cascade","coordinated"]:
        row += f"{event(scheme,cond):>14.1%}" if cond!="coordinated" else f"{event(scheme,cond):>20.1%}"
    print(row)

print("\n"+"="*88)
print("HOW LARGE A BLOC IS NEEDED TO MANUFACTURE A FALSE CONSENSUS?")
print("="*88)
print(f"{'bloc share of witnesses':>26}{'count':>12}{'independence':>16}{'bayesian':>12}")
for bs in [0.2, 0.35, 0.5, 0.65]:
    row=f"{bs:>26.0%}"
    for s in ["count","independence","bayesian"]:
        row += f"{event(s,'coordinated',bloc_share=bs):>{12 if s=='count' else (16 if s=='independence' else 12)}.1%}"
    print(row)

print("\n"+"="*88)
print("DOES ADDING MORE WITNESSES HELP UNDER CASCADE CONDITIONS?")
print("="*88)
print(f"{'witnesses':>12}{'count':>12}{'independence':>16}")
for n in [5, 15, 40, 100]:
    print(f"{n:>12}{event('count','cascade',n_witnesses=n):>12.1%}"
          f"{event('independence','cascade',n_witnesses=n):>16.1%}")
print("""
  Under cascade conditions, adding witnesses adds confidence without adding
  information: the hundredth attestation is mostly an echo of the first.
  Independence, not quantity, is what carries evidential weight.""")
