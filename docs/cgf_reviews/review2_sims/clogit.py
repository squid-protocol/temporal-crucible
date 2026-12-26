"""Exact conditional logit (any number of cases per stratum) with observation-level scores, for review simulations.
Synthetic data only. Strata are padded to a common width; prefix/suffix elementary-symmetric DP gives the conditional
inclusion probabilities pi_i = P(y_i = 1 | sum y = m)."""
import numpy as np
from scipy.optimize import minimize


def pack(strata_ids, X, y, max_n=40):
    """Group rows by stratum; keep strata with 0 < cases < n and n <= max_n. Returns padded arrays + row index map."""
    order = np.argsort(strata_ids, kind="stable")
    sid = strata_ids[order]
    bounds = np.flatnonzero(np.r_[True, sid[1:] != sid[:-1], True])
    keep = []
    for a, b in zip(bounds[:-1], bounds[1:]):
        m = y[order[a:b]].sum()
        if 0 < m < (b - a) and (b - a) <= max_n:
            keep.append((a, b))
    S = len(keep)
    N = max((b - a) for a, b in keep) if keep else 0
    p = X.shape[1]
    Xp = np.zeros((S, N, p)); yp = np.zeros((S, N)); mask = np.zeros((S, N), bool); rows = -np.ones((S, N), int)
    for s, (a, b) in enumerate(keep):
        idx = order[a:b]; n = b - a
        Xp[s, :n] = X[idx]; yp[s, :n] = y[idx]; mask[s, :n] = True; rows[s, :n] = idx
    return Xp, yp, mask, rows


def _incl(w, m, mask):
    """pi[s,i] for weights w (0 where masked), case counts m (int array)."""
    S, N = w.shape
    K = int(m.max())
    # prefix[j] = polynomial of items < j ; suffix[j] = polynomial of items >= j ; coefficients up to K
    pre = np.zeros((N + 1, S, K + 1)); pre[0, :, 0] = 1.0
    for j in range(N):
        pre[j + 1] = pre[j]
        pre[j + 1][:, 1:] += w[:, j, None] * pre[j][:, :-1]
    suf = np.zeros((N + 1, S, K + 1)); suf[N, :, 0] = 1.0
    for j in range(N - 1, -1, -1):
        suf[j] = suf[j + 1]
        suf[j][:, 1:] += w[:, j, None] * suf[j + 1][:, :-1]
    ar = np.arange(S)
    em = pre[N][ar, m]
    pi = np.zeros((S, N))
    for i in range(N):
        # e_{m-1}(w without i) = sum_k pre[i][k] * suf[i+1][m-1-k]
        tot = np.zeros(S)
        for k in range(K):
            kk = m - 1 - k
            ok = kk >= 0
            tot[ok] += pre[i][ok, k] * suf[i + 1][ar[ok], kk[ok]]
        pi[:, i] = w[:, i] * tot / em
    pi[~mask] = 0.0
    return pi, em


def fit(Xp, yp, mask, centred=True):
    S, N, p = Xp.shape
    m = yp.sum(1).astype(int)

    def parts(beta):
        eta = Xp @ beta
        eta = eta - (eta * mask).sum(1, keepdims=True) / mask.sum(1, keepdims=True)
        w = np.exp(eta) * mask
        pi, em = _incl(w, m, mask)
        return eta, pi, em

    def nll(beta):
        eta, pi, em = parts(beta)
        ll = (eta * yp).sum() - np.log(em).sum()
        g = ((yp - pi)[:, :, None] * Xp).sum((0, 1))
        return -ll, -g

    r = minimize(nll, np.zeros(p), jac=True, method="BFGS", options={"gtol": 1e-6, "maxiter": 200})
    beta = r.x
    _, pi, _ = parts(beta)
    if centred:  # score residuals: x centred on the conditional-probability-weighted stratum mean (coxph-style)
        xbar = (pi[:, :, None] * Xp).sum(1, keepdims=True) / np.maximum(pi.sum(1), 1e-12)[:, None, None]
        U = (yp - pi)[:, :, None] * (Xp - xbar) * mask[:, :, None]
    else:
        U = (yp - pi)[:, :, None] * Xp  # raw observation-level scores [S,N,p]

    def grad(b):
        return -nll(b)[1]

    H = np.zeros((p, p))
    for k in range(p):
        h = 1e-4
        e = np.zeros(p); e[k] = h
        H[:, k] = (grad(beta + e) - grad(beta - e)) / (2 * h)
    bread = np.linalg.inv(-(H + H.T) / 2)
    return beta, U, bread, pi


def _meat(U2, ids):
    """sum over clusters of (sum of scores)(sum of scores)'"""
    _, inv = np.unique(ids, return_inverse=True, axis=0 if ids.ndim > 1 else None)
    G = inv.max() + 1
    Sg = np.zeros((G, U2.shape[1]))
    np.add.at(Sg, inv, U2)
    return Sg.T @ Sg, G


def se_all(beta, U, bread, mask, rows, stratum_of_row, clusters):
    """clusters: dict name -> per-original-row id array. Returns dict of SE vectors:
    naive (model), stratum-clustered, one-way per dimension, and CGM multiway over all given dimensions."""
    U2 = U[mask]; r = rows[mask]
    out = {"naive": np.sqrt(np.diag(bread))}
    names = list(clusters)
    ids = {n: clusters[n][r] for n in names}
    for n in names:
        M, G = _meat(U2, ids[n])
        out[n] = np.sqrt(np.maximum(np.diag(bread @ M @ bread), 0))
    # CGM inclusion-exclusion over all non-empty subsets
    from itertools import combinations
    Mtot = np.zeros_like(bread)
    for k in range(1, len(names) + 1):
        for sub in combinations(names, k):
            idm = np.stack([ids[n] for n in sub], 1)
            M, _ = _meat(U2, idm)
            Mtot += ((-1) ** (k + 1)) * M
    V = bread @ Mtot @ bread
    d = np.diag(V)
    out["cgm"] = np.sqrt(np.where(d > 0, d, np.nan))
    return out
