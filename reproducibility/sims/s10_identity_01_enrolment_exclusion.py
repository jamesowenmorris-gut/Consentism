"""
v22: PROOF OF PERSONHOOD — the exclusion/Sybil tradeoff
=======================================================
One person, one vote requires proving personhood without a surveillance
registry. Every known method trades Sybil resistance against exclusion.

This matters acutely HERE because Section V promises unconditional welcome to
people arriving from sealed enclaves, who by construction have:
  - no documents
  - no social graph inside the network
  - no transaction or attestation history
  - sometimes no literacy

Methods modeled (with real-world analogues):
  state_id     : government identity documents           (excludes undocumented)
  biometric    : iris/face uniqueness registry           (excludes some, and
                                                          builds the database
                                                          the architecture
                                                          exists to avoid)
  social_graph : vouching networks (BrightID-style)      (excludes the isolated)
  ceremony     : in-person verification events           (excludes the immobile,
                                                          remote, and fearful)
  layered      : any-of-several routes, plus a slow path (this proposal)

Outputs: Sybil accounts admitted per 10,000 real people, and — the number that
matters for this architecture — the share of credential-less arrivals excluded.
"""
import random, statistics

REAL = 10_000
ATTACKER_BUDGET = 500        # fake identities attempted
POP_SEGMENTS = {
    # segment: (share of population, doc'd, in social graph, mobile, biometric-willing)
    "settled majority":        (0.72, 0.98, 0.95, 0.95, 0.75),
    "remote / rural":          (0.12, 0.85, 0.70, 0.45, 0.60),
    "isolated / no network":   (0.06, 0.70, 0.15, 0.60, 0.55),
    "enclave arrivals":        (0.04, 0.05, 0.02, 0.55, 0.30),
    "displaced / stateless":   (0.06, 0.10, 0.30, 0.50, 0.45),
}

def verify(method, seg_attrs, rng):
    doc, graph, mobile, bio = seg_attrs
    if method == "state_id":     return rng.random() < doc
    if method == "biometric":    return rng.random() < bio
    if method == "social_graph": return rng.random() < graph
    if method == "ceremony":     return rng.random() < mobile
    if method == "layered":
        # any route suffices; plus a slow path for those with none
        if rng.random() < doc:    return True
        if rng.random() < graph:  return True
        if rng.random() < mobile: return True
        if rng.random() < bio:    return True
        return rng.random() < 0.90     # slow path: sustained presence over time
    return False

SYBIL_RESISTANCE = {   # share of attacker attempts blocked
    "state_id": 0.90, "biometric": 0.985, "social_graph": 0.70,
    "ceremony": 0.95, "layered": 0.93,
}

print("="*92)
print("PERSONHOOD VERIFICATION: who gets in, who gets excluded, who cheats")
print("="*92)
hdr = f"{'method':<15}{'verified':>10}{'sybils/10k':>12}"
for s in POP_SEGMENTS: hdr += f"{s.split(' /')[0][:11]:>13}"
print(hdr)
print(f"{'':<15}{'':>10}{'':>12}" + "".join(f"{'excluded':>13}" for _ in POP_SEGMENTS))
for method in ["state_id","biometric","social_graph","ceremony","layered"]:
    rng = random.Random(7)
    verified = 0; per_seg = {}
    for seg,(share,*attrs) in POP_SEGMENTS.items():
        n = int(REAL*share); ok = sum(1 for _ in range(n) if verify(method, attrs, rng))
        verified += ok; per_seg[seg] = 1 - ok/n
    sybils = ATTACKER_BUDGET*(1-SYBIL_RESISTANCE[method])/REAL*10_000
    row = f"{method:<15}{verified/REAL:>10.1%}{sybils:>12.0f}"
    for seg in POP_SEGMENTS: row += f"{per_seg[seg]:>13.1%}"
    print(row)

print("\n"+"="*92)
print("THE DECISIVE COLUMN: exclusion of enclave arrivals")
print("(Section V promises these people an unconditional welcome)")
print("="*92)
for method in ["state_id","biometric","social_graph","ceremony","layered"]:
    rng=random.Random(11)
    share, *attrs = POP_SEGMENTS["enclave arrivals"]
    n=int(REAL*share); ok=sum(1 for _ in range(n) if verify(method,attrs,rng))
    print(f"  {method:<14} excludes {1-ok/n:>6.1%} of people arriving without documents or contacts")

print("\n"+"="*92)
print("THE RESOLUTION: decouple PROVISIONING from VERIFICATION")
print("="*92)
print("""  Verification is required only for VOTING (one person, one vote).
  Provisioning must never require it: the floor is unconditional, which means
  unconditional on possessing credentials, keys, documents, or a social graph.

  Consequence: an unverified person is fully provisioned, educated, housed,
  and cared for while their personhood proof proceeds by the slow path --
  sustained presence over time, which requires nothing of them but existing.
  They lack only the vote, and only temporarily.""")

print("\n"+"="*92)
print("KEY LOSS — the other exclusion risk")
print("="*92)
for loss_rate in [0.01, 0.03, 0.08]:
    print(f"  annual key-loss rate {loss_rate:>5.0%}: over 40 years, "
          f"{1-(1-loss_rate)**40:>5.0%} of people lose their credentials at least once")
print("""
  If identity gates provisioning, this is catastrophic. If it gates only voting,
  it is an inconvenience with a social-recovery path. Same design rule.""")
