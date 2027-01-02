"""
extension_II.py -- is founder opinion capture a lasting effect, or an artefact
of stopping the simulation after 40 rounds?
==============================================================================
Extensions F and R measure opinion after a fixed 40 rounds, with ONE committed
group and everyone else free to move. In that model every free agent ends at the
committed group's view, whoever the group is, so a 40-round "excess" measures
how FAST a view spreads, not who ends up holding sway.

II1: rerun F at longer horizons.
II2: a horizon-free test. Founders and a random 100 later members hold opposite
     views permanently; solve for the equilibrium exactly. (Standard
     stubborn-agent DeGroot model.)
II3: do rotation and the disagreement obligation change that equilibrium?
II4: controls. Is it early arrival on a preferential-attachment network, or
     something any network would show?

II5: Extension Z (seeded falsehood) by horizon, and with free agents anchored
     to their own initial disbelief.
II6: Extension Q2 (radicalisation) with the control it lacked: opinion shifted
     by a random 100 as well as by the founders.

INVENTED (inherited from F/R/Z/Q): BA m=4, diffusion 0.15, source views 0.95/0.05,
office of 100 seats at 3x weight. Nothing here is calibrated to real data.
"""
import numpy as np
import networkx as nx
import scipy.sparse as sp
from scipy.sparse.linalg import bicgstab

from extension_F import build_founder_network, opinion_diffusion
import extension_Q as Q
import extension_Z as Z

FOUNDERS = np.arange(100)
HI, LO = 0.95, 0.05


def weights(g, amp=None):
    a = nx.to_scipy_sparse_array(g, nodelist=range(g.number_of_nodes()),
                                 format="csr", dtype=np.float64)
    if amp is not None:
        a = a @ sp.diags(amp)
    return (sp.diags(1 / np.asarray(a.sum(axis=1)).ravel()) @ a).tocsr()


def rivals(n, seed):
    return np.random.default_rng(seed).choice(np.arange(100, n), 100, replace=False)


def share(opinion, fixed):
    """Founders' share of the outcome among free agents. 0.5 = no advantage."""
    free = np.ones(len(opinion), bool)
    free[fixed] = False
    return (opinion[free].mean() - LO) / (HI - LO)


def equilibrium(p, fixed, values):
    n = p.shape[0]
    free = np.setdiff1d(np.arange(n), fixed)
    x = np.zeros(n)
    x[fixed] = values
    lhs = (sp.identity(len(free)) - p[free][:, free]).tocsr()
    x[free], info = bicgstab(lhs, p[free][:, fixed] @ values, rtol=1e-10, maxiter=20000)
    assert info == 0, f"solver did not converge ({info})"
    return x


def rotating_office(g, fixed, values, seed, every=5, rounds=4000, burn=2000):
    """Time-averaged share with a 100-seat office redrawn from everyone."""
    n = g.number_of_nodes()
    rng = np.random.default_rng(seed)
    x = np.full(n, 0.5)
    x[fixed] = values
    total = 0.0
    for r in range(rounds):
        if r % every == 0:
            amp = np.ones(n)
            amp[rng.choice(n, 100, replace=False)] = 3.0
            p = weights(g, amp)
        x += 0.15 * (p @ x - x)
        x[fixed] = values
        if r >= burn:
            total += share(x, fixed)
    return total / (rounds - burn)


def disagreement(p, fixed, values, d, rounds=4000):
    x = np.full(p.shape[0], 0.5)
    x[fixed] = values
    for _ in range(rounds):
        x += 0.15 * ((1 - d) * (p @ x) + d * x.mean() - x)
        x[fixed] = values
    return share(x, fixed)


def uniform_growth(n, m, seed):
    """Newcomers befriend m existing members chosen uniformly, not by popularity."""
    rng = np.random.default_rng(seed)
    g = nx.complete_graph(m + 1)
    for new in range(m + 1, n):
        g.add_edges_from((new, int(old)) for old in rng.choice(new, m, replace=False))
    return g


def shuffled(g, seed):
    """Random node labels. In a ring-based network, IDs 0-99 are otherwise one
    contiguous block, which measures clustering rather than arrival order."""
    order = np.random.default_rng(seed).permutation(g.number_of_nodes())
    return nx.relabel_nodes(g, dict(enumerate(order.tolist())))


def summary(vals):
    return f"{np.mean(vals):.3f}  (sd {np.std(vals):.3f})"


if __name__ == "__main__":
    values = np.r_[np.full(100, HI), np.full(100, LO)]

    print("II1 -- Extension F's ratio (founder excess / random excess) by horizon")
    for n in [1000, 3000, 20000]:
        g = build_founder_network(n, seed=10)
        rnd = np.random.default_rng(20).choice(n, size=100, replace=False)
        for t in [10, 40, 160, 640, 2560]:
            a, ma = opinion_diffusion(g, list(FOUNDERS), rounds=t)
            b, mb = opinion_diffusion(g, rnd, rounds=t)
            ea, eb = a[~ma].mean() - 0.5, b[~mb].mean() - 0.5
            print(f"  n={n:>6} rounds={t:>5}  founders={a[~ma].mean():.4f}"
                  f"  random={b[~mb].mean():.4f}  ratio={ea / eb:.2f}")

    print("\nII2 -- exact equilibrium, founders v. 100 random later members")
    for n in [1000, 3000, 6000, 20000]:
        out = []
        for s in range(5):
            fixed = np.r_[FOUNDERS, rivals(n, 20 + s)]
            p = weights(build_founder_network(n, seed=10 + s))
            out.append(share(equilibrium(p, fixed, values), fixed))
        print(f"  n={n:>6}  founders' share = {summary(out)}")

    print("\nII3 -- remedies, n=3000")
    res = {}
    for s in range(5):
        g = build_founder_network(3000, seed=10 + s)
        fixed = np.r_[FOUNDERS, rivals(3000, 20 + s)]
        amp = np.ones(3000)
        amp[FOUNDERS] = 3.0
        p = weights(g)
        for k, v in [
            ("no office", share(equilibrium(p, fixed, values), fixed)),
            ("founders hold office", share(equilibrium(weights(g, amp), fixed, values), fixed)),
            ("office rotates every 5", rotating_office(g, fixed, values, s)),
            ("disagreement 0.2", disagreement(p, fixed, values, 0.2)),
            ("disagreement 0.5", disagreement(p, fixed, values, 0.5)),
        ]:
            res.setdefault(k, []).append(v)
    for k, v in res.items():
        print(f"  {k:<26} {summary(v)}")

    print("\nII4 -- controls, n=3000 (same two groups, different networks)")
    nets = {
        "preferential attachment": lambda s: build_founder_network(3000, seed=10 + s),
        "join and befriend at random": lambda s: uniform_growth(3000, 4, 10 + s),
        "no arrival order (small world)": lambda s: shuffled(
            nx.connected_watts_strogatz_graph(3000, 8, 0.1, seed=10 + s), 30 + s),
    }
    for name, make in nets.items():
        out = []
        for s in range(5):
            fixed = np.r_[FOUNDERS, rivals(3000, 20 + s)]
            out.append(share(equilibrium(weights(make(s)), fixed, values), fixed))
        print(f"  {name:<32} {summary(out)}")

    print("\nII5 -- Extension Z by horizon (n=10000, 200 seeds)")
    g = Z.build_network(10000, seed=51)
    a = nx.to_scipy_sparse_array(g, format="csr", dtype=np.float32)
    deg = np.asarray(a.sum(axis=1)).ravel()

    def belief(t, **kw):
        b, m = Z.run_falsehood_spread(a, deg, 10000, seed=1, seed_size=200, rounds=t, **kw)
        return b[~m].mean()

    for t in [30, 100, 300, 1000, 3000]:
        h, r = belief(t, targeting="hub"), belief(t, targeting="random")
        d = belief(t, targeting="hub", disagreement_strength=0.5)
        c = belief(t, targeting="hub", counter_mode="hub_pool")
        print(f"  rounds={t:>5}  hub={h:.3f} random={r:.3f} ratio={h / r:.2f}"
              f"  hub+disagreement={d:.3f}  hub+counter={c:.3f}")

    print("  anchored: free agents keep weight (1-a) on disbelief (exact equilibrium)")
    p = weights(g)
    hubs = np.argsort(-deg)[:200]
    rand = np.random.default_rng(1).choice(10000, 200, replace=False)

    def anchored(fixed, a_):
        free = np.setdiff1d(np.arange(10000), fixed)
        lhs = (sp.identity(len(free)) - a_ * p[free][:, free]).tocsr()
        rhs = a_ * np.asarray(p[free][:, fixed].sum(axis=1)).ravel()
        x, info = bicgstab(lhs, rhs, rtol=1e-10, maxiter=20000)
        assert info == 0
        return x.mean()

    for a_ in [0.5, 0.8, 0.95, 0.99]:
        h, r = anchored(hubs, a_), anchored(rand, a_)
        print(f"  a={a_:<5} hub={h:.3f} random={r:.3f} ratio={h / r:.2f}")

    print("\nII6 -- Extension Q2 with a random-group control")
    print("  people acting out of 6000 after 20 years, mean of 30 seeds")
    g = Q.build_founder_network(6000, seed=21)
    a = nx.to_scipy_sparse_array(g, format="csr", dtype=np.float32)
    deg = np.asarray(a.sum(axis=1)).ravel()
    founder_op = Q.opinion_diffusion(a, deg, list(FOUNDERS))
    random_ops = [Q.opinion_diffusion(
        a, deg, list(np.random.default_rng(s).choice(6000, 100, replace=False)))
        for s in range(22, 27)]

    def acting(op, severity):
        return 6000 * np.mean([Q.run_radicalisation_on_network(
            a, deg, 6000, years=20, seed=100 + s, persecution_severity=severity,
            internal_diffusion=0.12, initial_opinion=op)[1] for s in range(30)])

    for sev in [0.5, 0.55, 0.6, 0.65, 0.7]:
        print(f"  severity={sev:<5} neutral={acting(None, sev):7.2f}"
              f"  founder-shifted={acting(founder_op, sev):7.2f}"
              f"  random-shifted={np.mean([acting(o, sev) for o in random_ops]):7.2f}")
