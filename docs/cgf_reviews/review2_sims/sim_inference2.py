"""Review-2 simulation 1: type I error of the CGF primary (conditional logit by callee event, multiway cluster
variance over callee, caller, event commit) and of negative control 1 (caller-level permutation), under nulls with
NO kind effect. Synthetic data only.

Scenarios
  indep     outcomes independent Bernoulli (sanity check of the code)
  shared    the draft's null (a): each caller has its own change process; one change counts for every overlapping
            callee-event window of that caller
  sweep     shared + later commits that touch most functions of one directory (below any 50-file event filter:
            they are OUTCOME commits, which the draft does not filter); kind propensity varies by directory
  latent    shared + kind correlated with the caller's latent change rate; prior-90/365 counts (indicator + log1p)
            are the only activity covariates, as in the draft
"""
import os
import sys
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clogit as C

DAYS = 5 * 365
CENTRED = True


def world(rng, scen, n_callee=250, n_caller=1200, n_dir=40):
    cdir = rng.integers(0, n_dir, n_caller)
    dir_prop = rng.beta(0.6, 0.6, n_dir) if scen == "sweep" else rng.beta(0.3, 0.3, n_dir) if scen == "dirburst" else np.full(n_dir, 0.5)
    lograte = rng.normal(np.log(1 / 200), 1.0, n_caller)  # changes per day
    if scen == "latent":
        z = (lograte - lograte.mean()) / lograte.std()
        caller_prop = 1 / (1 + np.exp(-(0.8 * z + rng.normal(0, 1.0, n_caller))))
    else:
        caller_prop = np.clip(0.5 * dir_prop[cdir] / 0.5 * rng.beta(2, 2, n_caller) * 2, 0.02, 0.98) if scen == "sweep" \
            else np.clip(dir_prop[cdir], 0.03, 0.97) if scen == "dirburst" else np.full(n_caller, 0.5) if scen == "hash" else rng.beta(0.05, 0.05, n_caller) if scen == "callerkind" else rng.beta(0.7, 0.7, n_caller)
    # caller change times
    times = []
    for c in range(n_caller):
        k = rng.poisson(np.exp(lograte[c]) * (DAYS + 365))
        times.append(np.sort(rng.uniform(-365, DAYS, k)))
    if scen == "dirburst":
        for dd in range(n_dir):
            t, on = -365.0, rng.random() < 0.25
            while t < DAYS:
                dur = rng.exponential(120 if on else 400)
                if on:
                    for c in np.flatnonzero(cdir == dd):
                        k = rng.poisson(np.exp(lograte[c]) * 5 * (min(t + dur, DAYS) - t))
                        if k:
                            times[c] = np.sort(np.r_[times[c], rng.uniform(t, min(t + dur, DAYS), k)])
                t += dur; on = not on
    if scen == "sweep":
        n_sw = 60
        for _ in range(n_sw):
            d = rng.integers(0, n_dir); t = rng.uniform(0, DAYS)
            for c in np.flatnonzero(cdir == d):
                if rng.random() < 0.7:
                    times[c] = np.sort(np.r_[times[c], t])
    # graph: heavy-tailed callee in-degree
    deg = np.minimum(2 + rng.zipf(1.8, n_callee), 35)
    rows = []
    ev_id = 0
    commit_id = 0
    for k in range(n_callee):
        if scen == "dirburst":
            dsel = rng.choice(n_dir, 3, replace=False)
            poolc = np.flatnonzero(np.isin(cdir, dsel))
            callers = rng.choice(poolc, min(deg[k], len(poolc)), replace=False)
        else:
            callers = rng.choice(n_caller, deg[k], replace=False)
        deg[k] = len(callers)
        kind = (rng.random(deg[k]) < caller_prop[callers]).astype(float)
        n_ev = min(1 + rng.zipf(1.7), 25)
        for t in np.sort(rng.uniform(0, DAYS - 90, n_ev)):
            commit_id += 1
            for c, kd in zip(callers, kind):
                tt = times[c]
                if scen == "indep":
                    y = float(rng.random() < 0.25)
                else:
                    y = float(np.any((tt > t) & (tt <= t + 90)))
                p90 = np.sum((tt <= t) & (tt > t - 90)); p365 = np.sum((tt <= t) & (tt > t - 365))
                rows.append((ev_id, k, c, commit_id, kd, y, p90, p365))
            ev_id += 1
    A = np.array(rows)
    return A


def design(A):
    p90, p365 = A[:, 6], A[:, 7]
    X = np.column_stack([A[:, 4], p90 > 0, np.log1p(p90), p365 > 0, np.log1p(p365)]).astype(float)
    return X


def one(args):
    seed, scen, nperm = args
    rng = np.random.default_rng(seed)
    A = world(rng, scen)
    X = design(A); y = A[:, 5]
    ev, callee, caller, commit = (A[:, i].astype(int) for i in range(4))
    Xp, yp, mask, rows = C.pack(ev, X, y)
    if Xp.shape[0] < 30:
        return None
    beta, U, bread, _ = C.fit(Xp, yp, mask, centred=CENTRED)
    se = C.se_all(beta, U, bread, mask, rows, ev, {"callee": callee, "caller": caller, "event": commit})
    res = {"b": beta[0], **{k: v[0] for k, v in se.items()}, "strata": Xp.shape[0]}
    if nperm:
        # negative control 1: permute kind across callers (edge kind = caller's kind here: use caller majority kind)
        ncal = caller.max() + 1
        maj = np.zeros(ncal); cnt = np.zeros(ncal)
        np.add.at(maj, caller, A[:, 4]); np.add.at(cnt, caller, 1)
        ck = (maj / np.maximum(cnt, 1) > 0.5).astype(float)
        present = np.flatnonzero(cnt > 0)
        Xc = X.copy(); Xc[:, 0] = ck[caller]
        Xp0, yp0, mask0, rows0 = C.pack(ev, Xc, y)
        b0, U0, br0, _ = C.fit(Xp0, yp0, mask0)
        se0 = C.se_all(b0, U0, br0, mask0, rows0, ev, {"callee": callee, "caller": caller, "event": commit})
        zs = []
        for _ in range(nperm):
            perm = ck.copy(); perm[present] = rng.permutation(ck[present])
            Xq = X.copy(); Xq[:, 0] = perm[caller]
            Xpp, ypp, mk, rw = C.pack(ev, Xq, y)
            bq, Uq, brq, _ = C.fit(Xpp, ypp, mk)
            zs.append(bq[0])
        zs = np.array(zs)
        res.update({"real_caller_kind_b": b0[0], "real_caller_kind_z": b0[0] / se0["cgm"][0],
                    "perm_mean": zs.mean(), "perm_sd": zs.std(),
                    "perm_p": (np.sum(np.abs(zs - zs.mean()) >= abs(b0[0] - zs.mean())) + 1) / (nperm + 1)})
    return res


def main():
    global CENTRED
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    for scen, nperm, CENTRED in (("indep", 0, True), ("indep", 0, False), ("shared", 0, True), ("shared", 0, False),
                                 ("dirburst", 0, True), ("dirburst", 0, False), ("hash", 0, True), ("callerkind", 0, True)):
        print("score residuals centred within stratum:" if CENTRED else "raw observation scores (y - pi) x:", end=" ")
        n = reps if not nperm else max(40, reps // 5)
        with Pool(6) as pool:
            out = [r for r in pool.map(one, [(1000 + i, scen, nperm) for i in range(n)]) if r]
        b = np.array([r["b"] for r in out])
        line = f"{scen:7s} perm={nperm:3d} reps={len(out)} strata~{int(np.median([r['strata'] for r in out]))} mean logOR(kind)={b.mean():+.3f} sd={b.std():.3f} | reject@5% "
        for k in ("naive", "callee", "caller", "event", "cgm"):
            s = np.array([r[k] for r in out])
            ok = np.isfinite(s) & (s > 0)
            line += f"{k}={np.mean(np.abs(b[ok] / s[ok]) > 1.96):.3f}(meanSE {np.nanmean(s):.3f}) "
        line += f"cgm_nonPSD={np.mean([not np.isfinite(r['cgm']) for r in out]):.3f}"
        print(line, flush=True)
        if nperm:
            pp = np.array([r["perm_p"] for r in out]); rz = np.array([r["real_caller_kind_z"] for r in out])
            pm = np.array([r["perm_mean"] for r in out]); rb = np.array([r["real_caller_kind_b"] for r in out])
            psd = np.array([r["perm_sd"] for r in out])
            print(f"   caller-level kind: real mean logOR={rb.mean():+.3f}; |z_cgm|>1.96 in {np.mean(np.abs(rz) > 1.96):.3f}; "
                  f"permuted-kind estimates centre on {pm.mean():+.3f} (mean sd {psd.mean():.3f}; sd of real estimate across reps {rb.std():.3f}); "
                  f"permutation p<0.05 for the real estimate in {np.mean(pp < 0.05):.3f}", flush=True)


if __name__ == "__main__":
    main()
