"""
v21: CONTAINMENT ARCHITECTURE — distributed local wards vs centralized facilities
================================================================================
Tests the proposal that contagious disease wards should be local and numerous
rather than few and centralized.

Mechanisms modeled:
  - time-to-isolation: local capacity isolates faster (hours vs days). Because
    transmission is exponential, delay is the dominant variable.
  - transport transmission: moving infectious people to distant facilities
    seeds new chains along the way.
  - voluntary presentation: THIS SYSTEM CANNOT COMPEL ISOLATION. People come
    forward only if isolation is acceptable -- near family, provisioned, brief.
    Distant facilities reduce willingness to present.
  - containment breach: many small facilities with rarely-used skills risk
    more breaches than a few high-volume expert units (volume-outcome effect).
  - capacity: centralized units are large but finite; local wards are small but
    numerous and expandable.

Outbreak: SEIR-like, stochastic, R0 configurable.
"""
import random, statistics

POP = 200_000

def outbreak(architecture, R0=6.0, days=240, seed=1,
             local_wards=40, ward_beds=12, central_beds=350):
    rng = random.Random(seed)
    if architecture == "distributed":
        delay_days      = 0.5     # isolation available in-neighbourhood
        transport_risk  = 0.02    # walk or short trip
        presentation    = 0.85    # people accept local, provisioned isolation
        breach_rate     = 0.010   # per occupied bed-day, rarely-used skills
        capacity        = local_wards*ward_beds
        surge_factor    = 3.0     # convertible community space
    elif architecture == "centralized":
        delay_days      = 2.5     # detection, transfer, admission
        transport_risk  = 0.14    # long transfers seed chains
        presentation    = 0.55    # fewer come forward: distant, frightening
        breach_rate     = 0.004   # expert high-volume units
        capacity        = central_beds
        surge_factor    = 1.3
    else:  # tiered: local wards + regional high-consequence units
        delay_days      = 0.6
        transport_risk  = 0.03
        presentation    = 0.85
        breach_rate     = 0.006   # local for routine, experts for dangerous
        capacity        = local_wards*ward_beds
        surge_factor    = 3.0

    S, E, I, Q, R = POP-20, 0, 20, 0, 0
    beds = capacity
    infectious_period = 7.0
    incubation = 4.0
    peak_Q=0; breaches=0; total_infected=20
    for d in range(days):
        beta = R0/infectious_period
        new_exposed = min(S, rng.gauss(beta*I*S/POP, max(0.5, 0.1*beta*I*S/POP)))
        new_exposed = max(0, new_exposed)
        # transport-seeded chains
        new_exposed += Q*transport_risk*0.05
        new_infectious = E/incubation
        # isolation: only those who present, after delay, if beds exist
        eligible = I/max(0.5, delay_days)
        want_iso = eligible*presentation
        can_iso = min(want_iso, max(0, beds - Q))
        # surge capacity engages when pressure is high
        if Q > 0.8*beds:
            beds = capacity*surge_factor
        recover_I = I/infectious_period
        recover_Q = Q/infectious_period
        # containment breaches seed community chains
        b = Q*breach_rate
        if b > 0:
            breaches += b
            new_exposed += b*2.5
        new_exposed = min(S, new_exposed)   # cannot infect more than remain susceptible

        S -= new_exposed
        E += new_exposed - new_infectious
        I += new_infectious - can_iso - recover_I
        Q += can_iso - recover_Q
        R += recover_I + recover_Q
        I = max(0,I); E=max(0,E); Q=max(0,Q); S=max(0,S)
        total_infected += new_exposed
        peak_Q = max(peak_Q, Q)
        if I+E+Q < 1: break
    return dict(total=total_infected, attack_rate=total_infected/POP,
                peak_iso=peak_Q, breaches=breaches, days=d)

print("="*88)
print("TEST 1 — OUTBREAK OUTCOMES BY ARCHITECTURE (R0 = 6, measles-like spread)")
print("="*88)
print(f"{'architecture':<16}{'attack rate':>14}{'total infected':>17}{'peak isolated':>16}{'breach chains':>16}")
for arch in ["centralized","distributed","tiered"]:
    rs=[outbreak(arch, seed=s) for s in range(12)]
    print(f"{arch:<16}{statistics.mean(r['attack_rate'] for r in rs):>14.1%}"
          f"{statistics.mean(r['total'] for r in rs):>17,.0f}"
          f"{statistics.mean(r['peak_iso'] for r in rs):>16,.0f}"
          f"{statistics.mean(r['breaches'] for r in rs):>16,.0f}")

print("\n"+"="*88)
print("TEST 2 — WHICH MECHANISM DOES THE WORK? (from centralized baseline)")
print("="*88)
base = statistics.mean(outbreak("centralized", seed=s)['attack_rate'] for s in range(12))
print(f"  centralized baseline attack rate: {base:.1%}")
variants = [
 ("only fix delay (fast local isolation)", dict(delay=0.5)),
 ("only fix presentation (people come forward)", dict(pres=0.85)),
 ("only fix transport risk", dict(trans=0.02)),
]
def custom(delay=2.5, pres=0.55, trans=0.14, breach=0.004, cap=350, surge=1.3, seed=1):
    rng=random.Random(seed)
    S,E,I,Q,R = POP-20,0,20,0,0; beds=cap; tot=20
    for d in range(240):
        beta=6.0/7.0
        ne=max(0,rng.gauss(beta*I*S/POP, max(0.5,0.1*beta*I*S/POP))) + Q*trans*0.05
        ni=E/4.0; el=I/max(0.5,delay); ci=min(el*pres, max(0,beds-Q))
        if Q>0.8*beds: beds=cap*surge
        b=Q*breach; ne=min(S, ne+b*2.5)
        S-=ne; E+=ne-ni; I+=ni-ci-I/7.0; Q+=ci-Q/7.0; R+=I/7.0+Q/7.0
        S=max(0,S);I=max(0,I);E=max(0,E);Q=max(0,Q); tot+=ne
        if I+E+Q<1: break
    return tot/POP
for lab,kw in variants:
    v=statistics.mean(custom(**{**kw, 'seed':s}) if False else
                      custom(delay=kw.get('delay',2.5), pres=kw.get('pres',0.55),
                             trans=kw.get('trans',0.14), seed=s) for s in range(12))
    print(f"  {lab:<44}{v:>8.1%}  ({v-base:+.1%})")

print("\n"+"="*88)
print("TEST 3 — WHEN DOES CENTRALIZATION WIN? (breach risk at distributed sites)")
print("="*88)
print(f"{'distributed breach rate':>25}{'distributed attack':>21}{'centralized attack':>21}")
for br in [0.005, 0.010, 0.025, 0.05, 0.10]:
    d=statistics.mean(custom(delay=0.5,pres=0.85,trans=0.02,breach=br,cap=480,surge=3.0,seed=s) for s in range(12))
    print(f"{br:>25.3f}{d:>21.1%}{base:>21.1%}")
print("\n(centralized breach rate held at 0.004 — expert high-volume units)")
