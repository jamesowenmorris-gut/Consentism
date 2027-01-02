"""
v26: THE SAFEGUARD ARCHITECTURE — does it actually hold?
========================================================
Two tests of the proposed safeguards.

TEST A — COMPARTMENTALIZATION vs CORRELATION
  Claim: separating AI systems (logistics / verification / personal agent /
  audit) prevents reconstruction of individual profiles. But content separation
  does not by itself defeat TIMING correlation: if the same person triggers
  events in two compartments minutes apart, the compartments can be linked
  without either revealing identity. Tests whether mixing/batching is required.

TEST B — DRIFT DETECTION AND CONTAINMENT
  Claim: legibility requirements + sortition gates + degradation-to-simpler
  contain a system that begins optimizing slightly off-specification before
  significant harm accumulates. Tests detection latency against harm accrual,
  and whether the fallback preserves the provisioning guarantee (which
  Section III showed cannot break without collapsing trust).
"""
import random, statistics

# ----------------------------------------------------------------- TEST A
def correlation_attack(n=3000, compartments=4, events_per_person=12,
                       batching_window=0, noise_events=0.0, seed=3):
    """
    Each person generates events in several compartments. An adversary holding
    two compartments tries to link records by timing.
    batching_window: events released in batches of this many time units
                     (0 = real time). Larger = better mixing.
    noise_events: dummy traffic as a fraction of real events.
    """
    rng = random.Random(seed)
    TIME = 20000
    # generate events: (person, compartment, time)
    a_events = {}   # compartment A: time -> person
    b_events = {}
    for p in range(n):
        for _ in range(events_per_person):
            t = rng.randrange(TIME)
            if batching_window:
                t = (t // batching_window) * batching_window
            a_events.setdefault(t, []).append(p)
            # correlated event in compartment B shortly after
            t2 = t + rng.randint(0, 3)
            if batching_window:
                t2 = (t2 // batching_window) * batching_window
            b_events.setdefault(t2, []).append(p)
    # dummy traffic
    for _ in range(int(n*events_per_person*noise_events)):
        t = rng.randrange(TIME)
        if batching_window: t = (t//batching_window)*batching_window
        b_events.setdefault(t, []).append(-1)
    # attack: for each A event, look for B events in the window; if unique, link
    linked = 0; attempts = 0
    for t, people in list(a_events.items())[:800]:
        for p in people:
            attempts += 1
            candidates = []
            for dt in range(0, 4 + (batching_window or 0)):
                candidates += b_events.get(t + dt, [])
            if len(set(candidates)) == 1 and candidates[0] == p:
                linked += 1
    return linked / max(1, attempts)

print("="*88)
print("TEST A — COMPARTMENT SEPARATION vs TIMING CORRELATION")
print("="*88)
print(f"{'design':<52}{'re-identification rate':>24}")
for label, kw in [
    ("separate compartments, real-time events",      dict(batching_window=0,   noise_events=0.0)),
    ("+ batching every 60 time units",               dict(batching_window=60,  noise_events=0.0)),
    ("+ batching every 300 units",                   dict(batching_window=300, noise_events=0.0)),
    ("+ batching 300 + 50% dummy traffic",           dict(batching_window=300, noise_events=0.5)),
    ("+ batching 900 + 100% dummy traffic",          dict(batching_window=900, noise_events=1.0)),
]:
    r = correlation_attack(**kw)
    print(f"{label:<52}{r:>24.2%}")
print("""
  NOTE: this test is uninformative. It counts a link only when exactly one
  candidate exists, which almost never happens at this traffic density, so it
  reads zero with or without protection. It says nothing about mixing.
  Use s09_machine_02_compartment_correlation.py for that question.""")

# ----------------------------------------------------------------- TEST B
def drift_run(audit_interval=12, audit_power=0.35, gate_coverage=0.6,
              fallback_ready=True, legibility=1.0, drift_rate=0.004,
              months=600, seed=5):
    """
    A system slowly drifts from specification. Harm accrues with drift, but only
    for actions not blocked by sortition gates. Audits detect drift with
    probability rising with legibility. On detection: fall back to the simpler
    system (guarantee preserved if fallback maintained) and re-specify.
    """
    rng = random.Random(seed)
    drift = 0.0; harm = 0.0; detections = 0; guarantee_breaks = 0
    for m in range(months):
        drift += drift_rate*(1 + drift*2)          # compounding divergence
        # gates block a share of consequential actions regardless of drift
        exposed = 1 - gate_coverage
        harm += drift*exposed
        # audit
        if m % audit_interval == 0 and m > 0:
            p_detect = audit_power*legibility*min(1.0, drift*12)
            if rng.random() < p_detect:
                detections += 1
                if fallback_ready:
                    drift = 0.0                     # re-specified from clean state
                else:
                    guarantee_breaks += 1           # halt with no fallback
                    drift = 0.0
    return dict(harm=harm, detections=detections, breaks=guarantee_breaks)

print("\n"+"="*88)
print("TEST B — DRIFT DETECTION AND CONTAINMENT (50 years)")
print("="*88)
print(f"{'safeguard configuration':<50}{'accumulated harm':>18}{'guarantee breaks':>18}")
configs = [
    ("no safeguards",                       dict(audit_interval=999, gate_coverage=0.0, legibility=0.2)),
    ("audits only, opaque system",          dict(audit_interval=12,  gate_coverage=0.0, legibility=0.2)),
    ("audits + legibility requirement",     dict(audit_interval=12,  gate_coverage=0.0, legibility=1.0)),
    ("+ sortition gates (60% coverage)",    dict(audit_interval=12,  gate_coverage=0.6, legibility=1.0)),
    ("+ quarterly audits",                  dict(audit_interval=3,   gate_coverage=0.6, legibility=1.0)),
    ("full stack, but NO fallback ready",   dict(audit_interval=3,   gate_coverage=0.6, legibility=1.0, fallback_ready=False)),
]
for label, kw in configs:
    rs = [drift_run(seed=s, **kw) for s in range(20)]
    h = statistics.mean(r['harm'] for r in rs)
    b = statistics.mean(r['breaks'] for r in rs)
    print(f"{label:<50}{h:>18.1f}{b:>18.1f}")

print("\n"+"="*88)
print("TEST B2 — WHICH SAFEGUARD CARRIES THE WEIGHT?")
print("="*88)
base = statistics.mean(drift_run(seed=s, audit_interval=3, gate_coverage=0.6,
                                 legibility=1.0)['harm'] for s in range(20))
print(f"  full stack baseline harm: {base:.2f}")
for label, kw in [("remove legibility (opaque models)", dict(legibility=0.2)),
                  ("remove sortition gates",            dict(gate_coverage=0.0)),
                  ("audits yearly instead of quarterly",dict(audit_interval=12))]:
    kw2 = dict(audit_interval=3, gate_coverage=0.6, legibility=1.0)
    kw2.update(kw)
    h = statistics.mean(drift_run(seed=s, **kw2)['harm'] for s in range(20))
    print(f"  {label:<40}{h:>10.2f}  ({h/base:>5.1f}x baseline)")
