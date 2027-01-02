#!/usr/bin/env python3
# ==============================================================================
# temporal-crucible
# Copyright (c) 2026 Joe Esquibel
"""HUBSEC (docs/hubsec_hypotheses.md): the registered statistic, and its false-alarm and power simulation.

The simulation uses each repository's REAL fix history (which commits touched which files, CVE fix or other fix) with
SYNTHETIC hub flags drawn from file size and component only. It never reads a call network, so it is blind to the answer.

    PY=<venv with numpy>/bin/python
    $PY tools/hubsec_power.py --units units.json --reps 200 --logor 0 --seed 1
units.json: {repo: {"files": [[path, size, component], ...], "commits": [[is_security, cluster, period, [file index, ...]], ...]}}
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

NQ, BOOT = 5, 200
THIRD = "breadth"  # S7 sets "recent": tercile of commits to the file in the previous year
COMPONENTS = ("core", "plugin", "frontend", "header")
# Share of files hosting a hub by size quintile (curl, docs/curl_recheck_calls.md) and an assumed component multiplier.
HUB_BY_SIZE = np.array([0.010, 0.045, 0.071, 0.064, 0.051])
HUB_BY_COMPONENT = {"core": 1.0, "plugin": 0.5, "frontend": 0.3, "header": 0.1}


def quintile(x, ref):
    """Cut points come from the repository's own fix units; ties go to the upper bin."""
    return np.searchsorted(np.quantile(ref, np.arange(1, NQ) / NQ), x, side="right")


def breadth(n):
    return 0 if n == 1 else 1 if n <= 3 else 2


def units(repo):
    """One row per fix x file; each commit carries total weight 1."""
    f, c, sec, per, br, w, rec = [], [], [], [], [], [], []
    for i, (s, _, p, fs, *more) in enumerate(repo["commits"]):  # more: [recent commits per file, files in the fix]
        rec += more[0] if more else []
        n = more[1] if more else len(fs)
        for x in fs:
            f.append(x), c.append(i), sec.append(bool(s)), per.append(p), w.append(1 / len(fs))
            br.append(breadth(n))
    f = np.array(f)
    size = np.array([r[1] for r in repo["files"]], float)[f]
    comp = np.array([COMPONENTS.index(r[2]) for r in repo["files"]])[f]
    if THIRD == "recent":
        br = np.searchsorted(np.quantile(rec, [1 / 3, 2 / 3]), rec, side="right")
    key = ((comp * NQ + quintile(size, size)) * 3 + np.array(br)) * 2 + np.array(per)
    _, key = np.unique(key, return_inverse=True)
    _, clu = np.unique([repo["commits"][i][1] for i in c], return_inverse=True)
    return {"f": f, "c": np.array(c), "sec": np.array(sec), "w": np.array(w), "key": key, "clu": clu}


def table(u, hub, by=None):
    """Weighted 2x2 cells per stratum; with `by`, one row per resampling group."""
    k = int(u["key"].max()) + 1
    col = u["key"] * 4 + np.where(hub[u["f"]], 0, 2) + np.where(u["sec"], 0, 1)
    if by is None:
        return np.bincount(col, u["w"], k * 4).reshape(k, 4)
    _, g = np.unique(by, return_inverse=True)
    return np.bincount(g * k * 4 + col, u["w"], (g.max() + 1) * k * 4).reshape(-1, k * 4)


def parts(u, hub, rng, boot=BOOT):
    """Mantel-Haenszel numerator and denominator of one repository: the estimate, and its two bootstraps."""
    def nd(c):
        n = c.sum(-1)
        n = np.where(n > 0, n, 1)
        return np.stack([(c[..., 0] * c[..., 3] / n).sum(-1), (c[..., 1] * c[..., 2] / n).sum(-1)], -1)
    t = table(u, hub)
    n = t.sum(1)
    both = (t[:, 0] + t[:, 2] > 0) & (t[:, 1] + t[:, 3] > 0) & (t[:, 0] + t[:, 1] > 0) & (t[:, 2] + t[:, 3] > 0)
    expected = ((t[:, 0] + t[:, 1]) * (t[:, 0] + t[:, 2]) / np.where(n > 0, n, 1))[both].sum()
    res = []
    for by in (u.get("f_boot", u["f"]), u["clu"]):
        m = table(u, hub, by)
        m = m[:, np.tile(both, (4, 1)).T.ravel()]
        draws = rng.multinomial(len(m), np.full(len(m), 1 / len(m)), boot) @ m
        res.append(nd(draws.reshape(boot, -1, 4)))
    return {"nd": nd(t), "boot": np.stack(res), "expected": float(expected),
            "hub_files": len(np.unique(u["f"][hub[u["f"]]]))}


def decide(ps):
    """ps: {repo: parts}. One Mantel-Haenszel estimate over every stratum of every repository."""
    used = {r: p for r, p in ps.items() if p["expected"] >= 1}
    exp = sum(p["expected"] for p in ps.values())
    if len(used) < 5 or exp < 15:
        return {"verdict": "not evaluable", "expected": exp, "repos": len(used)}
    lo = lambda nd: np.log(nd[..., 0] / nd[..., 1])
    with np.errstate(all="ignore"):
        est = float(lo(sum(p["nd"] for p in ps.values())))
        b = lo(sum(p["boot"] for p in ps.values()))
        loo = {r: float(lo(sum(p["nd"] for q, p in ps.items() if q != r))) for r in ps}
    se = max(float(x[np.isfinite(x)].std()) for x in b)
    ci = (est - 1.96 * se, est + 1.96 * se)
    v = "not detected"
    if ci[0] > 0:
        v = "supported" if min(loo.values()) > 0 else "not robust"
    elif ci[1] < 0:
        v = "contradicted"
    return {"verdict": v, "log_or": est, "ci": ci, "expected": exp, "repos": len(used), "leave_one_out": loo,
            "undefined": float(1 - np.isfinite(b).mean())}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--units", required=True)
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--logor", type=float, default=0.0)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    data = json.loads(Path(a.units).read_text())
    rng = np.random.default_rng(a.seed)
    base = {r: units(d) for r, d in data.items()}
    res = []
    for _ in range(a.reps):
        ps = {}
        for r, d in data.items():
            size = np.array([x[1] for x in d["files"]], float)
            p = HUB_BY_SIZE[quintile(size, size[base[r]["f"]])] * np.array([HUB_BY_COMPONENT[x[2]] for x in d["files"]])
            hub = rng.random(len(p)) < p
            u = base[r]
            if a.logor:  # redraw the security commits, favouring those that touch a hub file
                sec = [i for i, c in enumerate(d["commits"]) if c[0]]
                w = np.exp([a.logor * hub[d["commits"][i][3]].mean() for i in sec])
                pick = rng.choice(len(sec), len(sec), p=w / w.sum())
                u = units({"files": d["files"], "commits": [c for c in d["commits"] if not c[0]]
                           + [[*d["commits"][sec[i]][:1], f"{j}", *d["commits"][sec[i]][2:]] for j, i in enumerate(pick)]})
            ps[r] = parts(u, hub, rng)
        res.append(decide(ps))
    vs = [x["verdict"] for x in res]
    est = [x["log_or"] for x in res if "log_or" in x]
    print(json.dumps({"true_or": round(float(np.exp(a.logor)), 2), "reps": a.reps, "seed": a.seed,
                      "median_or": round(float(np.exp(np.median(est))), 2) if est else None,
                      **{k: round(vs.count(k) / a.reps, 3)
                         for k in ("supported", "not robust", "contradicted", "not detected", "not evaluable")},
                      "expected_exposed_5_50_95": [round(float(x), 1) for x in np.quantile([x["expected"] for x in res], [.05, .5, .95])],
                      "median_repos": float(np.median([x["repos"] for x in res]))}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
