"""
extension_JJ.py -- is extension_I's patron advantage robust to more networks,
more comparison members and longer runs?
==============================================================================
Extension I3 compared one patron with ONE random member, on ONE network, at a
fixed 40 rounds. Extension II showed that ratios of that kind can fade with
longer runs. This repeats I3 on three networks, against 40 random members, at
four horizons, and adds a horizon-free contest: the patron holds one view, an
ordinary member the opposite, and opinions are solved to equilibrium.

Needs numpy, scipy and networkx. Takes a few minutes.
"""
import numpy as np
import networkx as nx
import scipy.sparse as sp
import scipy.sparse.linalg as sl
from extension_I import grow_with_late_patron

N = 20000
HORIZONS = [40, 160, 640, 2560]


def matrices(g):
    A = nx.to_scipy_sparse_array(g, nodelist=range(N), format="csr", dtype=float)
    return A, np.asarray(A.sum(1)).ravel()


def shift(A, d, source):
    """Mean opinion shift among everyone else, at each horizon."""
    x = np.full(N, .5)
    x[source] = .95
    out = []
    for t in range(1, max(HORIZONS) + 1):
        x += .15 * (A.dot(x) / d - x)
        x[source] = .95
        if t in HORIZONS:
            out.append((x.sum() - .95) / (N - 1) - .5)
    return np.array(out)


def contest(A, d, a, b):
    """a holds 1, b holds 0; return a's settled influence relative to b's."""
    L = (sp.diags(d) - A).tocsr()
    free = np.ones(N, bool)
    free[[a, b]] = False
    rhs = -L[free][:, [a, b]] @ np.array([1., 0.])
    x, info = sl.cg(L[free][:, free], rhs, M=sp.diags(1 / d[free]),
                    rtol=1e-9, maxiter=20000)
    assert info == 0
    return x.mean() / (1 - x.mean())


if __name__ == "__main__":
    print(f"patron influence / ordinary member's, at rounds {HORIZONS}")
    for seed in (11, 12, 13):
        rng = np.random.default_rng(seed)
        others = None
        for name, kw in (("revoked", dict(revoke_at=1000)), ("never revoked", {})):
            g, patron = grow_with_late_patron(N, 500, 40, seed=seed, **kw)
            A, d = matrices(g)
            if others is None:
                others = rng.choice([i for i in range(N) if i != patron], 40,
                                    replace=False)
            ratio = shift(A, d, patron) / np.mean(
                [shift(A, d, o) for o in others], axis=0)
            c = np.array([contest(A, d, patron, o) for o in others])
            print(f"  seed {seed} {name:<14} {np.round(ratio, 1)} | opposed, settled: "
                  f"median {np.median(c):.1f} (quartiles {np.percentile(c, 25):.1f}-"
                  f"{np.percentile(c, 75):.1f})", flush=True)
