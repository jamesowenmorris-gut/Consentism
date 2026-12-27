#!/usr/bin/env python3
"""
run_all.py — reproduce every simulation behind *Consentism*.

Usage:
    python3 run_all.py              # run everything, report pass/fail
    python3 run_all.py --section 12 # run one section's scripts
    python3 run_all.py --list       # list scripts without running

All scripts are deterministic: every random process is seeded. Re-running
should reproduce identical output. If it does not, that is a bug worth
reporting.
"""
import subprocess, sys, os, time, glob

SIMS = sorted(glob.glob(os.path.join(os.path.dirname(__file__), "sims", "s*.py")))

def listing():
    cur=None
    for p in SIMS:
        n=os.path.basename(p); sec=n.split('_')[0]
        if sec!=cur: print(f"\n[{sec}]"); cur=sec
        print(f"   {n}")

def run(filter_section=None):
    ok=fail=skip=0; t0=time.time()
    for p in SIMS:
        n=os.path.basename(p)
        if filter_section and not n.startswith(f"s{int(filter_section):02d}"):
            continue
        if "SUPERSEDED" in n:
            print(f"  SKIP  {n}  (superseded; retained for the record)"); skip+=1; continue
        try:
            r=subprocess.run([sys.executable,p],capture_output=True,timeout=900,
                             cwd=os.path.dirname(p))
            if r.returncode==0: print(f"  OK    {n}"); ok+=1
            else:
                print(f"  FAIL  {n}"); print("        "+r.stderr.decode()[:200]); fail+=1
        except subprocess.TimeoutExpired:
            print(f"  TIME  {n}  (exceeded 900s)"); fail+=1
    print(f"\n{ok} ok, {fail} failed, {skip} skipped, {time.time()-t0:.0f}s")
    return fail

if __name__=="__main__":
    if "--list" in sys.argv: listing()
    else:
        sec=None
        if "--section" in sys.argv: sec=sys.argv[sys.argv.index("--section")+1]
        sys.exit(1 if run(sec) else 0)
