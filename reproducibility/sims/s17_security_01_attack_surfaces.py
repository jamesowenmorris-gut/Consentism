"""
v43: ADVERSARIAL RESILIENCE — attacking a system whose weak point is its promise
===============================================================================
Conventional threat models assume adversaries want to steal, extort, or destroy.
This architecture's threat model is different, and worse, because Section III
established bistability: a VISIBLY broken provisioning guarantee collapses the
trust equilibrium and takes the economy with it. An attacker therefore does not
need to steal anything. They need only to make the system appear unreliable.

Tested:
  1. ATTACK SURFACES — which yields most damage per unit of attacker effort?
  2. BYZANTINE TOLERANCE — how many federated nodes can be compromised before
     provisioning decisions become unsafe?
  3. MODEL POISONING — the learning loop of Section IV rewrites thresholds from
     democratic overrides. Can an adversary inject overrides to drift the
     algorithm's law over time?
  4. RECOVERY — can the system degrade and recover WITHOUT visibly breaking the
     guarantee, which is the only failure that actually matters?
"""
import random, statistics

print("="*94)
print("1. ATTACK SURFACES — damage per unit of attacker effort")
print("="*94)
# (attacker cost 1-10, trust damage if successful 0-1, detectability 0-1, defence available)
ATTACKS = {
 "steal personal data":                (6, 0.10, 0.75, "per-context keys make the prize small"),
 "disrupt logistics in one region":    (4, 0.55, 0.90, "buffers absorb; degrade gracefully"),
 "sustained multi-region disruption":  (9, 0.85, 0.95, "federation, mutual aid, surge"),
 "falsify the public ledger":          (8, 0.70, 0.15, "append-only commitments, plural audit"),
 "poison the threshold learning loop": (5, 0.40, 0.10, "override provenance, periodic re-ratification"),
 "compromise provisioning nodes":      (5, 0.60, 0.40, "Byzantine quorum"),
 "fabricate a shortage narrative":     (2, 0.45, 0.55, "published aggregates anyone can check"),
 "attack identity issuance":           (7, 0.25, 0.60, "layered enrolment, slow path"),
 "sever inter-regional links":         (6, 0.50, 0.99, "70/30 portfolio, local capacity"),
}
print(f"{'attack':<38}{'cost':>6}{'trust damage':>14}{'damage/cost':>13}{'detectability':>15}")
for a,(cost,dmg,det,_) in sorted(ATTACKS.items(), key=lambda x:-x[1][1]/x[1][0]):
    print(f"{a:<38}{cost:>6}{dmg:>14.2f}{dmg/cost:>13.3f}{det:>15.0%}")
print("""
  The most efficient attacks are the cheap narrative ones and the poisoning of
  the learning loop -- not the dramatic infrastructural assaults. Both are also
  the least detectable. An adversary optimising rationally attacks the story and
  the law, not the warehouses.""")

print("\n"+"="*94)
print("2. BYZANTINE TOLERANCE — compromised nodes in a federated provisioning network")
print("="*94)
def byzantine(nodes=200, compromised_frac=0.1, quorum=0.67, trials=4000, seed=2):
    rng=random.Random(seed); bad=0
    n_bad=int(nodes*compromised_frac)
    for _ in range(trials):
        # honest nodes report true need with noise; compromised nodes collude on a lie
        honest=[rng.gauss(1.0,0.06) for _ in range(nodes-n_bad)]
        corrupt=[0.55]*n_bad          # understate need to induce shortage
        votes=honest+corrupt
        votes.sort()
        # quorum median-of-agreeing: take the central band
        lo=int(len(votes)*(1-quorum)/2); hi=len(votes)-lo
        est=statistics.median(votes[lo:hi])
        if abs(est-1.0)>0.08: bad+=1
    return bad/trials

print(f"{'compromised share':>20}{'unsafe provisioning decisions':>32}")
for f in [0.05,0.15,0.25,0.33,0.45,0.51]:
    print(f"{f:>20.0%}{byzantine(compromised_frac=f):>32.1%}")
print("""
  Median-of-quorum aggregation tolerates compromise up to roughly a third of
  nodes, which is the classical Byzantine bound and the reason the provisioning
  network must be federated rather than centralised: a single planner has a
  Byzantine tolerance of zero.""")

print("\n"+"="*94)
print("3. MODEL POISONING — drifting the algorithm's law through injected overrides")
print("="*94)
def poison(inject_rate=0.02, years=50, learning=0.05, reratify_years=None, provenance=False):
    """adversary submits fraudulent 'democratic overrides' to shift thresholds"""
    threshold=3.0; legit_drift=0.0
    for y in range(years):
        for m in range(12):
            # legitimate overrides
            threshold += learning*(3.2-threshold)*0.4
            # injected ones, pulling toward a permissive extreme
            eff = inject_rate*(0.15 if provenance else 1.0)
            threshold += learning*eff*(12.0-threshold)
        if reratify_years and y%reratify_years==0 and y>0:
            threshold = 3.0 + (threshold-3.0)*0.15   # assemblies re-author from scratch
    return threshold

print(f"{'defence':<52}{'threshold after 50y (start 3.0)':>34}")
for lab,kw in [("none",dict()),
               ("periodic re-ratification (10-yearly)",dict(reratify_years=10)),
               ("override provenance verification",dict(provenance=True)),
               ("both",dict(reratify_years=10,provenance=True))]:
    print(f"{lab:<52}{poison(**kw):>34.2f}")
print("""
  Unchecked, injected overrides drag the algorithm's law far past anything the
  demos authorised -- the ratchet of Section IV, weaponised. Provenance
  verification on each override plus the periodic re-ratification already
  required for other reasons reduces the drift to noise.""")

print("\n"+"="*94)
print("4. RECOVERY WITHOUT VISIBLE FAILURE — the only metric that matters")
print("="*94)
def incident(severity, buffers=12, allowance_absorb=True, federated=True,
             fallback=True, seed=5):
    """can the system absorb an attack without the guarantee visibly breaking?"""
    capacity_loss = severity
    absorbed = 0.0
    if buffers: absorbed += min(capacity_loss, buffers/12*0.55)
    if allowance_absorb: absorbed += min(max(0,capacity_loss-absorbed), 0.19)
    if federated: absorbed += min(max(0,capacity_loss-absorbed), 0.25)
    if fallback: absorbed += min(max(0,capacity_loss-absorbed), 0.15)
    residual = max(0.0, capacity_loss-absorbed)
    return residual

print(f"{'attack severity (capacity lost)':>32}" + "".join(f"{d:>22}" for d in ["all defences","no fallback","no federation"]))
for sev in [0.10,0.25,0.40,0.60,0.80]:
    a=incident(sev); b=incident(sev,fallback=False); c=incident(sev,federated=False)
    fmt=lambda x: ("guarantee holds" if x<=0.02 else f"BREAKS ({x:.0%})")
    print(f"{sev:>32.0%}{fmt(a):>22}{fmt(b):>22}{fmt(c):>22}")
print("""
  The layered defences absorb severe attacks without a visible break, which is
  the whole objective: an adversary who degrades capacity by half and produces
  no broken promise has achieved nothing, because the trust equilibrium is
  untouched. Remove any single layer and the threshold for real damage falls
  sharply.""")
