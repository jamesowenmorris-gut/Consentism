"""
v44: THE IMMUNE PROTOCOL — can the architecture defend itself without becoming a police
======================================================================================
Proposal: automated systems that monitor for activity threatening the architecture
and report it. The biological metaphor is apt and carries its own warnings:
immune systems produce autoimmune disease, and cytokine storms kill the host.

Three tests:
  1. BASE RATES — attacks are rare and unusual-but-legitimate behaviour is common.
     What does a good detector actually produce when it fires?
  2. AUTOIMMUNITY — does anomaly detection systematically flag eccentrics? The
     essay's own modelling showed majorities penalise unusual people; a detector
     trained on population norms does it automatically and at scale.
  3. PROVOCATION — can a hostile actor weaponise the immune system by inducing
     false positives, damaging legitimacy without touching infrastructure?

Design tested: detection on SYSTEM TELEMETRY only (provisioning flows, override
provenance, node consensus, ledger integrity) versus detection extended to
INDIVIDUAL BEHAVIOUR.
"""
import random, statistics

POP = 1_000_000

print("="*94)
print("1. THE BASE-RATE PROBLEM — what does an alert actually mean?")
print("="*94)
print(f"{'true attack rate':>20}{'detector sensitivity':>22}{'specificity':>14}{'alerts that are real':>24}")
for base in [0.00001, 0.0001, 0.001, 0.01]:
    for sens, spec in [(0.95, 0.99), (0.95, 0.999), (0.99, 0.9999)]:
        tp = POP*base*sens
        fp = POP*(1-base)*(1-spec)
        ppv = tp/(tp+fp) if tp+fp else 0
        print(f"{base:>20.5%}{sens:>22.2f}{spec:>14.4f}{ppv:>24.2%}")
    print()
print("""  With rare attacks, even excellent detectors produce alerts that are
  overwhelmingly false. This is why an immune protocol must never ACT on an
  alert -- it may only raise one, for humans to investigate. A system that
  restricted anyone on a 2% posterior would be persecuting the innocent
  ninety-eight times in a hundred.""")

print("\n"+"="*94)
print("2. AUTOIMMUNITY — who gets flagged when detection watches people?")
print("="*94)
def flagged(watch_individuals, seed=3, n=200000):
    rng=random.Random(seed)
    caught_attackers=0; flagged_eccentrics=0; flagged_normal=0
    for i in range(n):
        r=rng.random()
        if r < 0.00005:   kind="attacker"
        elif r < 0.12:    kind="eccentric"      # unusual but entirely legitimate
        else:             kind="ordinary"
        if watch_individuals:
            p = {"attacker":0.95, "eccentric":0.09, "ordinary":0.004}[kind]
        else:
            # telemetry-only: sees system anomalies, not personal oddity
            p = {"attacker":0.80, "eccentric":0.006, "ordinary":0.003}[kind]
        if rng.random()<p:
            if kind=="attacker": caught_attackers+=1
            elif kind=="eccentric": flagged_eccentrics+=1
            else: flagged_normal+=1
    tot=caught_attackers+flagged_eccentrics+flagged_normal
    return caught_attackers, flagged_eccentrics, flagged_normal, tot

for watch,lab in [(True,"detection extended to individual behaviour"),
                  (False,"detection on system telemetry only")]:
    a,e,o,tot = flagged(watch)
    print(f"\n  {lab}")
    print(f"    attackers caught          {a:>6}")
    print(f"    eccentrics flagged        {e:>6}   ({e/max(1,tot):.1%} of all alerts)")
    print(f"    ordinary people flagged   {o:>6}")
    print(f"    alerts that are real      {a/max(1,tot):>6.2%}")
print("""
  Watching individuals produces an alert stream composed almost entirely of
  people being unusual. Watching the system's own vital signs catches most
  attacks while barely touching eccentrics -- because an attack on provisioning
  integrity leaves traces in flows and consensus, not in anyone's oddity.""")

print("\n"+"="*94)
print("3. PROVOCATION — weaponising the immune system")
print("="*94)
def provoke(effort, auto_response=True, human_confirm=False, seed=5):
    """adversary induces false positives to make the system harm its own members"""
    rng=random.Random(seed)
    induced = int(effort*400)
    if not auto_response:
        return 0, induced          # alerts raised, nobody harmed
    harmed = induced
    if human_confirm:
        harmed = int(induced*0.04)  # panels reject nearly all fabricated cases
    return harmed, induced
print(f"{'adversary effort':>18}{'response design':<44}{'people harmed':>16}")
for eff in [0.25, 0.5, 1.0]:
    for lab,kw in [("automated response, no human check", dict(auto_response=True)),
                   ("automated response + sortition confirmation", dict(auto_response=True, human_confirm=True)),
                   ("alert only, never acts on persons", dict(auto_response=False))]:
        h,i = provoke(eff, **kw)
        print(f"{eff:>18.0%}{lab:<44}{h:>16}")
    print()
print("""  If the immune system can act on people, an adversary need not evade it. They
  can aim it. The only design immune to provocation is one that cannot act on
  persons at all -- it raises alerts, isolates machines, and calls humans.""")

print("\n"+"="*94)
print("4. WHAT THE PROTOCOL MAY AND MAY NOT DO")
print("="*94)
print("""  MAY:  flag anomalies in provisioning flows, override provenance, node
        consensus, ledger integrity, and model drift; quarantine a MACHINE;
        raise verification requirements on a SYSTEM; trigger an audit; convene
        a sortition panel; publish everything it does, including false alarms.

  MAY NOT: identify individuals, watch declarations, votes, movements, or
        associations; restrict any person's provision; act on a person in any
        way; take any irreversible action; operate secretly; be the sole
        auditor of itself.""")
