"""Review-2 simulation 2: the matched-non-caller control (null C) as the draft specifies it, in worlds with NO
transmission along calls. Synthetic data only.

Matcher (section 7): for each event and linked caller, up to 3 non-callers from the caller's directory, matched exactly
on prior-90-day change (0 vs >0), same log2 bin of prior-90 count, LOC and fan-out, and on event-author prior touch.
Gate: rate ratio linked / matched with a CI wholly > 1 (here: 95% cluster bootstrap over callees).

Worlds
  measured   outcome driven only by a stationary per-function rate + fan-out; calls placed at random  (the draft's
             "activity + fan-out only" as a simulator on measured covariates would have it)
  assort     same, but a callee's callers are drawn preferentially from functions with a similar latent rate
  bursty     functions belong to features whose activity switches on and off; a callee's callers are mostly in its
             feature; a callee changes mostly while its feature is active (hot-spot recurrence, no transmission)
"""
import os
import sys
import numpy as np
from multiprocessing import Pool

DAYS = 5 * 365


def lb(x):
    return np.floor(np.log2(np.maximum(x, 1))).astype(int)


def world(seed, scen):
    rng = np.random.default_rng(seed)
    n_dir, per_dir, feat_per_dir = 30, 40, 3
    n = n_dir * per_dir
    d = np.repeat(np.arange(n_dir), per_dir)
    feat = d * feat_per_dir + rng.integers(0, feat_per_dir, n)
    n_feat = n_dir * feat_per_dir
    loc = np.exp(rng.normal(3.2, 0.9, n))
    fanout = 1 + rng.poisson(np.exp(rng.normal(1.0, 0.8, n)))
    lograte = np.log(1 / 250) + rng.normal(0, 0.9, n) + 0.2 * (np.log(fanout) - np.log(fanout).mean()) / np.log(fanout).std()
    # feature activity phases
    phases = []
    for f in range(n_feat):
        t, on, seg = -365.0, rng.random() < 0.25, []
        while t < DAYS:
            dur = rng.exponential(120 if on else 400)
            if on:
                seg.append((t, min(t + dur, DAYS)))
            t += dur; on = not on
        phases.append(seg)
    boost = 6.0 if scen == "bursty" else 1.0
    team = [rng.choice(30, 3, replace=False) for _ in range(n_feat)]
    times, authors = [], []
    for i in range(n):
        base = np.exp(lograte[i])
        tt = list(rng.uniform(-365, DAYS, rng.poisson(base * (DAYS + 365))))
        if boost > 1:
            for a, b in phases[feat[i]]:
                tt += list(rng.uniform(a, b, rng.poisson(base * (boost - 1) * (b - a))))
        tt = np.sort(np.array(tt))
        au = np.where(rng.random(len(tt)) < 0.8, rng.choice(team[feat[i]], len(tt)), rng.integers(0, 30, len(tt)))
        times.append(tt); authors.append(au)
    callees = rng.choice(n, 150, replace=False)
    recs = []  # (callee, linked_y, n_matched, matched_y_sum)
    order_rate = np.argsort(lograte)
    rank = np.empty(n, int); rank[order_rate] = np.arange(n)
    for k in callees:
        deg = min(3 + rng.zipf(1.9), 20)
        others = np.setdiff1d(np.arange(n), [k])
        if scen == "assort":
            w = np.exp(-np.abs(rank[others] - rank[k]) / 120.0)
        elif scen == "bursty":
            w = np.where(feat[others] == feat[k], 25.0, 1.0)
        else:
            w = np.ones(len(others))
        callers = rng.choice(others, deg, replace=False, p=w / w.sum())
        cset = set(callers) | {k}
        ev = times[k][(times[k] > 0) & (times[k] < DAYS - 90)]
        evau = authors[k][(times[k] > 0) & (times[k] < DAYS - 90)]
        if len(ev) > 12:
            sel = np.sort(rng.choice(len(ev), 12, replace=False)); ev, evau = ev[sel], evau[sel]
        for t, a in zip(ev, evau):
            def feats(i):
                tt = times[i]
                w90 = (tt <= t) & (tt > t - 90)
                p90 = int(w90.sum())
                touch = bool(np.any(authors[i][w90] == a))
                y = bool(np.any((tt > t) & (tt <= t + 90)))
                return (p90 > 0, lb(p90), lb(loc[i]), lb(fanout[i]), touch), y
            for c in callers:
                key, y = feats(c)
                pool = [j for j in np.flatnonzero(d == d[c]) if j not in cset]
                rng.shuffle(pool)
                ms = []
                for j in pool:
                    kj, yj = feats(j)
                    if kj == key:
                        ms.append(yj)
                        if len(ms) == 3:
                            break
                recs.append((k, float(y), len(ms), float(sum(ms))))
    R = np.array(recs)
    return R


def rr(R):
    m = R[:, 2] > 0
    linked = R[m, 1].mean()
    matched = R[m, 3].sum() / R[m, 2].sum()
    return linked / matched


def one(args):
    seed, scen = args
    R = world(seed, scen)
    est = rr(R)
    rng = np.random.default_rng(seed + 7)
    ks = np.unique(R[:, 0]); idx = {k: np.flatnonzero(R[:, 0] == k) for k in ks}
    bs = []
    for _ in range(300):
        pick = rng.choice(ks, len(ks))
        bs.append(rr(R[np.concatenate([idx[k] for k in pick])]))
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return est, lo, hi, np.mean(R[:, 2] == 0)


def main():
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    for scen in ("measured", "assort", "bursty"):
        with Pool(10) as pool:
            out = np.array(pool.map(one, [(500 + i, scen) for i in range(reps)]))
        print(f"{scen:9s} reps={reps} mean RR linked/matched={out[:, 0].mean():.3f} (min {out[:, 0].min():.2f}, max {out[:, 0].max():.2f}); "
              f"gate 'CI wholly > 1' passes in {np.mean(out[:, 1] > 1):.3f}; CI wholly < 1 in {np.mean(out[:, 2] < 1):.3f}; "
              f"unmatched share {out[:, 3].mean():.3f}", flush=True)


if __name__ == "__main__":
    main()
