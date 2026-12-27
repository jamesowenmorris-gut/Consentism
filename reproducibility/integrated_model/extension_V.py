"""
extension_V.py -- do pre-positioned buffers or diversified regional impact
raise the threshold at which war-plus-ordinary-shock becomes fatal?
==============================================================================
Extension L confirmed sustained war behaves as one more instance of the
general compound-stress vulnerability: a war severity of 0.10 was
survivable alone (0/10 collapsed), an 8% automation shortfall was
survivable alone (0/10 collapsed), and the two together collapsed 9 of 10
seeds. It never tested a mitigation specific to this finding. Two natural
candidates, both already load-bearing elsewhere in the essay: pre
-positioned buffer stock (Section III's graceful-degradation mechanism,
here tested BEFORE a conflict begins rather than accumulated passively)
and diversified regional impact (Section III's local/global portfolio
finding, here tested as whether spreading a war's damage across more
regions less severely, holding total impact constant, changes survivability
compared to concentrating the same total damage in fewer regions).

V1: does boosting buffer stock above the default BEFORE the compound
    stressors hit raise the threshold at which the confirmed-fatal
    combination becomes survivable?
V2: holding total war impact constant, does spreading it across more
    regions less severely change compound-collapse probability compared to
    concentrating it in fewer regions more severely?
"""
import numpy as np
from extension_L import WarIntegratedModel
from abm_core import calibrate_infra
import time

INFRA, _ = calibrate_infra(target_coverage=1.2)


def run_batch(n_seeds=10, months=120, **kw):
    results = []
    for s in range(n_seeds):
        m = WarIntegratedModel(n=10000, n_regions=12, seed=600 + s,
                               trust_context="high-trust (Nordic-like)", **kw)
        m.run(months)
        results.append(m.hist["mean_trust"][-1])
    return results


if __name__ == "__main__":
    print("="*94)
    print("VALIDATION — reproducing Extension L's confirmed-fatal combination")
    print("="*94)
    t0 = time.time()
    r_war = run_batch(war_severity=0.10, infra_per_agent=INFRA, war_regions_frac=0.3)
    r_short = run_batch(war_severity=0.0, infra_per_agent=INFRA * 0.92, war_regions_frac=0.3)
    r_both = run_batch(war_severity=0.10, infra_per_agent=INFRA * 0.92, war_regions_frac=0.3)
    print(f"  war alone (0.10):            collapsed {sum(1 for t in r_war if t<0.3)}/10, mean trust {np.mean(r_war):.3f}")
    print(f"  shortfall alone (-8%):        collapsed {sum(1 for t in r_short if t<0.3)}/10, mean trust {np.mean(r_short):.3f}")
    print(f"  BOTH (the confirmed-fatal combination): collapsed {sum(1 for t in r_both if t<0.3)}/10, mean trust {np.mean(r_both):.3f}")
    print(f"  ({time.time()-t0:.0f}s)")

    print("\n"+"="*94)
    print("V1 — DOES PRE-POSITIONED BUFFER STOCK RAISE THE COMPOUND-STRESS THRESHOLD?")
    print("="*94)
    print("""
  Testing the SAME confirmed-fatal combination (war 0.10 + shortfall -8%)
  with buffer stock deliberately boosted above the default 12 months
  BEFORE the stressors begin, representing a policy of pre-positioning
  reserves ahead of anticipated conflict rather than the ordinary passive
  accumulation the ambient system already does.
""")
    t0 = time.time()
    print(f"  {'buffer (months)':>18}{'collapsed':>12}{'mean final trust':>18}")
    for buf in [12, 18, 24, 36, 48]:
        r = run_batch(war_severity=0.10, infra_per_agent=INFRA * 0.92, war_regions_frac=0.3,
                     buffer_months=buf)
        collapsed = sum(1 for t in r if t < 0.3)
        print(f"  {buf:>18}{collapsed:>10}/10{np.mean(r):>18.3f}")
    print(f"\n  ({time.time()-t0:.0f}s)")
    print("""
  Reading: if the collapse rate falls substantially as pre-positioned
  buffer stock rises, that is a genuine, adoptable mitigation the essay can
  specify as policy -- and the buffer level at which the combination
  becomes reliably survivable again is the actionable number.""")

    print("\n"+"="*94)
    print("V2 — DOES DIVERSIFYING WHICH REGIONS BEAR THE IMPACT MATTER, HOLDING TOTAL IMPACT FIXED?")
    print("="*94)
    print("""
  Holding total impact (severity x fraction of regions affected) roughly
  constant, comparing concentrated damage (few regions, high severity)
  against diversified damage (many regions, low severity), combined with
  the same -8% automation shortfall.
""")
    print(f"  {'configuration':<42}{'total impact':>14}{'collapsed':>12}{'mean trust':>13}")
    configs = [
        ("concentrated: 15% of regions @ 0.20 severity", 0.15, 0.20),
        ("moderate: 30% of regions @ 0.10 severity", 0.30, 0.10),
        ("diversified: 50% of regions @ 0.06 severity", 0.50, 0.06),
        ("very diversified: 80% of regions @ 0.0375 severity", 0.80, 0.0375),
    ]
    for lab, frac, sev in configs:
        r = run_batch(war_severity=sev, infra_per_agent=INFRA * 0.92, war_regions_frac=frac)
        collapsed = sum(1 for t in r if t < 0.3)
        total_impact = frac * sev
        print(f"  {lab:<42}{total_impact:>14.3f}{collapsed:>10}/10{np.mean(r):>13.3f}")
    print("""
  Reading: if collapse probability falls as the same total impact is
  spread across more regions less severely, diversification is a genuine
  mitigation independent of buffer stock -- matching Section III's
  portfolio finding for ordinary shocks, now confirmed for war
  specifically rather than assumed to transfer by analogy.""")

    print("\n"+"="*94)
    print("V3 — COMBINED: DO BOTH MITIGATIONS TOGETHER DO BETTER THAN EITHER ALONE?")
    print("="*94)
    print(f"  {'condition':<48}{'collapsed':>12}{'mean trust':>13}")
    baseline_r = run_batch(war_severity=0.10, infra_per_agent=INFRA * 0.92, war_regions_frac=0.3)
    print(f"  {'baseline (confirmed fatal)':<48}{sum(1 for t in baseline_r if t<0.3):>10}/10{np.mean(baseline_r):>13.3f}")
    buffer_only = run_batch(war_severity=0.10, infra_per_agent=INFRA * 0.92, war_regions_frac=0.3, buffer_months=24)
    print(f"  {'buffer pre-positioned (24mo) only':<48}{sum(1 for t in buffer_only if t<0.3):>10}/10{np.mean(buffer_only):>13.3f}")
    diversify_only = run_batch(war_severity=0.06, infra_per_agent=INFRA * 0.92, war_regions_frac=0.5)
    print(f"  {'diversified impact only':<48}{sum(1 for t in diversify_only if t<0.3):>10}/10{np.mean(diversify_only):>13.3f}")
    both = run_batch(war_severity=0.06, infra_per_agent=INFRA * 0.92, war_regions_frac=0.5, buffer_months=24)
    print(f"  {'both together':<48}{sum(1 for t in both if t<0.3):>10}/10{np.mean(both):>13.3f}")
    print("""
  Reading: this is the practical design question -- given that either
  mitigation alone may only partially help, does combining pre-positioned
  buffers with diversified exposure close the gap fully, matching the
  essay's general finding elsewhere that layered, independent defences
  outperform any single one.""")
