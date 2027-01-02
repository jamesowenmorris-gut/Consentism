"""
The Attractive Society - Mechanism Sandbox v1
=============================================
Agent-based stress test of the provisioning + governance architecture.

What is modeled (formal mechanisms only):
  - Communities with ecological budgets (Priority 2 caps)
  - Automated provisioning of needs (Priority 1 floor)
  - Personal projects with resource costs
  - De minimis rule: below threshold -> auto-provision, no assessment
  - Preliminary algorithmic assessment (cost-side only) vs community threshold
  - Appeal votes scoped to affected communities (subsidiarity)
  - Threshold learning: repeated democratic overrides teach the algorithm
  - Eccentric agents: projects that are unpopular but harmless (pluralism test)
  - Vote load per citizen (fatigue metric)

What is NOT modeled (and cannot be validated here):
  - Whether HWI measures real flourishing
  - Whether attraction outcompetes coercion
  - Culture, meaning, enclave interior life
"""

import random
import statistics
from dataclasses import dataclass, field

random.seed(42)

# ---------------- Parameters ----------------
N_COMMUNITIES = 12
AGENTS_PER_COMMUNITY = 250
MONTHS = 240  # 20 years
NEED_COST = 1.0                    # per agent per month (the floor)
ECO_BUDGET_PER_CAPITA = 1.6        # monthly ecological budget per person
DE_MINIMIS = 0.5                   # auto-approve below this cost
PROJECT_RATE = 0.08                # chance an agent proposes a project each month
ECCENTRIC_SHARE = 0.10             # share of agents with unusual projects
INIT_THRESHOLD = 3.0               # algorithm's initial "flag for vote" cost threshold
LEARNING_RATE = 0.05               # how fast overrides move the threshold
VOTE_PARTICIPATION = 0.35          # share of affected citizens who actually vote

@dataclass
class Agent:
    community: int
    eccentric: bool

@dataclass
class Community:
    idx: int
    agents: list = field(default_factory=list)
    threshold: float = INIT_THRESHOLD   # learned flag threshold
    budget: float = 0.0
    spent_needs: float = 0.0
    spent_projects: float = 0.0
    votes_held: int = 0

def project_cost(agent):
    # eccentric projects are somewhat larger and more variable
    base = random.lognormvariate(0, 0.8)
    return base * (1.8 if agent.eccentric else 1.0)

def popularity(agent):
    # probability an average voter supports the project, cost-adjusted later.
    # Eccentric projects are harmless but unpopular: the pluralism stress test.
    return 0.35 if agent.eccentric else 0.72

def run(months=MONTHS, de_minimis=DE_MINIMIS, learning=True,
        eco_budget=ECO_BUDGET_PER_CAPITA, label="baseline"):
    comms = []
    for c in range(N_COMMUNITIES):
        comm = Community(idx=c)
        for _ in range(AGENTS_PER_COMMUNITY):
            comm.agents.append(Agent(c, random.random() < ECCENTRIC_SHARE))
        comms.append(comm)

    stats = {
        "needs_unmet_months": 0,
        "auto_approved": 0, "algo_approved": 0,
        "votes": 0, "vote_pass": 0,
        "ecc_proposed": 0, "ecc_realized": 0,
        "norm_proposed": 0, "norm_realized": 0,
        "budget_overshoot_months": 0,
        "votes_per_citizen_year": 0.0,
        "final_thresholds": [],
        "threshold_path": [],
    }
    total_votes_events = 0

    for m in range(months):
        for comm in comms:
            n = len(comm.agents)
            comm.budget = n * eco_budget
            # --- Priority 1: provision needs first, inside the cap ---
            needs = n * NEED_COST
            if needs > comm.budget:
                stats["needs_unmet_months"] += 1
                needs = comm.budget
            remaining = comm.budget - needs

            # --- Projects ---
            proposers = [a for a in comm.agents if random.random() < PROJECT_RATE]
            random.shuffle(proposers)
            for a in proposers:
                cost = project_cost(a)
                key = "ecc" if a.eccentric else "norm"
                stats[key + "_proposed"] += 1

                if cost <= de_minimis:
                    # de minimis: unconditional, no assessment
                    if cost <= remaining:
                        remaining -= cost
                        stats["auto_approved"] += 1
                        stats[key + "_realized"] += 1
                    continue

                # preliminary algorithmic assessment: cost side only
                if cost <= comm.threshold and cost <= remaining:
                    stats["algo_approved"] += 1
                    stats[key + "_realized"] += 1
                    remaining -= cost
                    continue

                # flagged -> appeal vote among affected community
                comm.votes_held += 1
                total_votes_events += 1
                stats["votes"] += 1
                p = popularity(a) * max(0.25, 1 - cost / 25.0)
                voters = max(5, int(n * VOTE_PARTICIPATION))
                yes = sum(1 for _ in range(voters) if random.random() < p)
                passed = yes > voters / 2
                if passed and cost <= remaining:
                    stats["vote_pass"] += 1
                    stats[key + "_realized"] += 1
                    remaining -= cost
                    if learning:
                        # democratic override: raise threshold toward this cost
                        comm.threshold += LEARNING_RATE * (cost - comm.threshold)
                elif not passed and learning and cost < comm.threshold * 1.5:
                    # community affirmed rejection near threshold: lower slightly
                    comm.threshold -= LEARNING_RATE * 0.5 * comm.threshold * 0.1

            if remaining < 0:
                stats["budget_overshoot_months"] += 1
        stats["threshold_path"].append(statistics.mean(c.threshold for c in comms))

    n_citizens = N_COMMUNITIES * AGENTS_PER_COMMUNITY
    years = months / 12
    stats["votes_per_citizen_year"] = total_votes_events / years  # events per community-cluster/yr
    stats["final_thresholds"] = [round(c.threshold, 2) for c in comms]
    stats["label"] = label
    return stats

def report(s):
    ecc_rate = s["ecc_realized"] / max(1, s["ecc_proposed"])
    norm_rate = s["norm_realized"] / max(1, s["norm_proposed"])
    print(f"\n=== Scenario: {s['label']} ===")
    print(f"Needs unmet (community-months):      {s['needs_unmet_months']}")
    print(f"Projects auto-approved (de minimis): {s['auto_approved']}")
    print(f"Projects approved by algorithm:      {s['algo_approved']}")
    print(f"Appeal votes held:                   {s['votes']}  (passed: {s['vote_pass']})")
    print(f"Vote events per year (all comms):    {s['votes_per_citizen_year']:.1f}")
    print(f"Mainstream project success rate:     {norm_rate:.1%}")
    print(f"Eccentric  project success rate:     {ecc_rate:.1%}")
    print(f"Pluralism gap (norm - ecc):          {(norm_rate-ecc_rate):.1%}")
    print(f"Mean learned threshold (start {INIT_THRESHOLD}): {statistics.mean(s['final_thresholds']):.2f}")
    print(f"Threshold spread across communities: {min(s['final_thresholds'])} .. {max(s['final_thresholds'])}")

if __name__ == "__main__":
    report(run(label="baseline"))
    report(run(de_minimis=0.0, label="no de-minimis rule (every project assessed)"))
    report(run(learning=False, label="no threshold learning (static algorithm)"))
    report(run(eco_budget=1.15, label="scarcity (eco budget barely above needs)"))

# ---------------- v2 experiments ----------------
def run_v2(months=MONTHS, mitigation=False, symmetric=False, label="v2"):
    comms = []
    for c in range(N_COMMUNITIES):
        comm = Community(idx=c)
        for _ in range(AGENTS_PER_COMMUNITY):
            comm.agents.append(Agent(c, random.random() < ECCENTRIC_SHARE))
        comms.append(comm)
    stats = {"votes":0,"vote_pass":0,"ecc_proposed":0,"ecc_realized":0,
             "norm_proposed":0,"norm_realized":0,"label":label,"threshold_path":[]}
    for m in range(months):
        for comm in comms:
            n = len(comm.agents)
            remaining = n*ECO_BUDGET_PER_CAPITA - n*NEED_COST
            for a in [x for x in comm.agents if random.random() < PROJECT_RATE]:
                cost = project_cost(a)
                key = "ecc" if a.eccentric else "norm"
                stats[key+"_proposed"] += 1
                if cost <= DE_MINIMIS and cost <= remaining:
                    remaining -= cost; stats[key+"_realized"] += 1; continue
                if cost <= comm.threshold and cost <= remaining:
                    remaining -= cost; stats[key+"_realized"] += 1; continue
                stats["votes"] += 1
                if mitigation:
                    # Question: "under what conditions can this proceed?"
                    # Mitigation shaves impact; framing shifts vote from taste to terms.
                    eff_cost = cost * 0.7
                    p = (popularity(a) + 0.22) * max(0.25, 1 - eff_cost/25.0)
                else:
                    eff_cost = cost
                    p = popularity(a) * max(0.25, 1 - cost/25.0)
                voters = max(5, int(n*VOTE_PARTICIPATION))
                yes = sum(1 for _ in range(voters) if random.random() < min(p,0.98))
                passed = yes > voters/2
                if passed and eff_cost <= remaining:
                    stats["vote_pass"] += 1; stats[key+"_realized"] += 1
                    remaining -= eff_cost
                    comm.threshold += LEARNING_RATE*(eff_cost-comm.threshold)
                elif not passed:
                    if symmetric:
                        comm.threshold += LEARNING_RATE*( (eff_cost*0.0) - 0 )  # placeholder
                        comm.threshold -= LEARNING_RATE*(comm.threshold - min(eff_cost, comm.threshold))*0.5
                    elif cost < comm.threshold*1.5:
                        comm.threshold -= LEARNING_RATE*0.5*comm.threshold*0.1
        stats["threshold_path"].append(statistics.mean(c.threshold for c in comms))
    stats["final_threshold"] = statistics.mean(c.threshold for c in comms)
    return stats

def report_v2(s):
    ecc = s["ecc_realized"]/max(1,s["ecc_proposed"])
    norm = s["norm_realized"]/max(1,s["norm_proposed"])
    drift = s["final_threshold"] - INIT_THRESHOLD
    print(f"\n=== {s['label']} ===")
    print(f"Votes held: {s['votes']}  passed: {s['vote_pass']} ({s['vote_pass']/max(1,s['votes']):.0%})")
    print(f"Mainstream success: {norm:.1%} | Eccentric success: {ecc:.1%} | Gap: {(norm-ecc):.1%}")
    print(f"Threshold: {INIT_THRESHOLD} -> {s['final_threshold']:.2f} (drift {drift:+.2f})")

if __name__ == "__main__":
    for label, kw in [("v2 baseline (asymmetric learning)", {}),
                      ("v2 mitigation framing", {"mitigation": True}),
                      ("v2 symmetric learning", {"symmetric": True})]:
        random.seed(1)
        report_v2(run_v2(label=label, **kw))
