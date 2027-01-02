#!/usr/bin/env python3
# ==============================================================================
# temporal-crucible
# Copyright (c) 2026 Joe Esquibel
"""HUBSEC (docs/hubsec_hypotheses.md): scan the snapshots, build the call networks, check the gates, score HUBSEC-H1.

    PY=<venv with numpy>/bin/python; export SFS_SRC=<structural-fingerprint-scanner>/src; W=<work dir holding fixes.json from tools/hubsec_units.py>
    $PY tools/hubsec_eval.py scan  --work W --pool <clones> --python <engine venv>/bin/python --engine <gitgalaxy checkout> [--jobs 4]
    $PY tools/hubsec_eval.py build --work W --pool <clones>      # networks -> W/nets.json; prints gates 1 and 2
    $PY tools/hubsec_eval.py control --work W [--drop repo,..]   # gate 4; reads no real CVE label against a hub
    $PY tools/hubsec_eval.py score --work W --out result.json [--drop repo,..]   # only after every gate
"""
from __future__ import annotations

import argparse
import collections
import io
import json
import os
import queue
import shutil
import sqlite3
import subprocess
import sys
import tarfile
import threading
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import hubsec_power as P
import hubsec_units as U

GUESSED = ("tie", "proximate", "unseen")
HUB_Q = {"hub": 0.99, "hub_2pct": 0.98, "hub_05pct": 0.995}


def git(repo, *a, **k):
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, check=True, **k).stdout


def dropped(a):
    return set(filter(None, (a.drop or "").split(",")))


def jobs(a):
    fx = json.loads((a.work / "fixes.json").read_text())
    return {(r, h): U.snapshot(a.pool, r, d["head"], h) for r, d in fx.items() if r not in dropped(a) for h in d["halves"]}


def scan(a) -> int:
    todo, failed = queue.Queue(), []
    (a.work / "snap").mkdir(exist_ok=True)
    for r, sha in sorted({(r, s) for (r, _), s in jobs(a).items()}):
        if sha and not (a.work / "snap" / f"{r}-{sha}.db").exists():
            todo.put((r, sha))
    env = {**os.environ, "PYTHONPATH": str(a.engine.resolve()), "COMMUNITY_FREE_TIER": "1", "GITGALAXY_DISABLE_GIT_HISTORY": "1"}

    def worker(i):
        while True:
            try:
                r, sha = todo.get_nowait()
            except queue.Empty:
                return
            d = a.work / f"worker{i}"
            shutil.rmtree(d, ignore_errors=True)
            (d / r).mkdir(parents=True)
            with tarfile.open(fileobj=io.BytesIO(git(a.pool / r, "archive", sha))) as t:
                for m in t:  # C and C++ sources only: nothing else can define or call these functions
                    if m.isfile() and m.name.endswith(U.SRC):
                        t.extract(m, d / r, filter="data")
            p = subprocess.run(["nice", str(a.python.absolute()), "-m", "gitgalaxy.galaxyscope", r, "--db-only"],
                               cwd=d, env=env, capture_output=True, text=True, check=False)
            db = list(d.glob("*_galaxy_master.db"))
            if p.returncode == 0 and len(db) == 1:
                shutil.move(db[0], a.work / "snap" / f"{r}-{sha}.db")
                print(r, sha[:9], "left", todo.qsize(), flush=True)
            else:
                failed.append((r, sha))
                print("FAIL", r, sha, (p.stderr or p.stdout)[-300:], flush=True)
            shutil.rmtree(d, ignore_errors=True)
    ts = [threading.Thread(target=worker, args=(i,)) for i in range(a.jobs)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    return 1 if failed else 0


def hub_files(edges, q):
    """Files hosting a function whose in-degree is at or above the q quantile of the called functions (cgk_eval.top_set)."""
    deg = collections.Counter(y for _, y in edges)
    if not deg:
        return []
    thr = np.quantile(np.array(list(deg.values()), float), q)
    return sorted({n[0] for n, v in deg.items() if v >= thr})


def network(db):
    import cgt_eval as G
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    files = {i: p for i, p in c.execute("SELECT id, file_path FROM file_data")}
    unit = {i for i, p in files.items() if p.endswith(U.SRC) and not U.OUT.search(p)}
    fn, loc, calls = {}, collections.Counter(), []
    for i, f, name, n, out in c.execute("SELECT id, file_id, func_name, loc, calls_out_to FROM function_data"):
        if f in unit and name and (n or 0) >= 3:
            fn[i] = (files[f], str(name).split("::")[-1])
            loc[files[f]] += n
            calls.append((*fn[i], G.parse_calls(out)))
    q = ("SELECT src_func_id, dst_func_id FROM fcall_data WHERE kind='call' AND src_func_id IS NOT NULL AND "
         f"dst_func_id IS NOT NULL AND step NOT IN ({','.join('?' * len(GUESSED))})")
    edges = {(fn[x], fn[y]) for x, y in c.execute(q, GUESSED) if x in fn and y in fn and fn[x][1] != fn[y][1]}
    size = collections.Counter(p for p, _ in set(fn.values()))
    inbound = {y[0] for x, y in edges if x[0] != y[0]}
    return {"scanned": sorted(files[i] for i in unit), "size": dict(size), "loc": dict(loc),
            "inbound": len(inbound) / max(1, len(size)), "functions": len(set(fn.values())), "calls": len(edges),
            **{k: hub_files(edges, v) for k, v in HUB_Q.items()}, "hub_name": hub_files(G.network(calls)[1], 0.99)}


def build(a) -> int:
    nets, seen = collections.defaultdict(dict), {}
    for (r, h), sha in jobs(a).items():
        if not sha:
            continue
        if sha not in seen:
            n = network(a.work / "snap" / f"{r}-{sha}.db")
            tree = {p for p in git(a.pool / r, "ls-tree", "-r", "--name-only", "-z", sha, text=True).split("\0")
                    if p.endswith(U.SRC) and not U.OUT.search(p)}
            n["complete"] = len(tree & set(n.pop("scanned"))) / max(1, len(tree))
            seen[sha] = n | {"sha": sha}
        nets[r][h] = seen[sha]
    (a.work / "nets.json").write_text(json.dumps(nets))
    for r, x in nets.items():
        v = list(x.values())
        print(f"{r}: snapshots {len(v)}, completeness min {min(n['complete'] for n in v):.3f} (gate 0.90), files with an "
              f"inbound call median {np.median([n['inbound'] for n in v]):.2f} (gate 0.30), functions {v[0]['functions']}-{v[-1]['functions']}")
    return 0


def load(a, hub="hub", size="size", more=False):
    """Fixes joined to their snapshot: {repo: {"files": [...], "commits": [...]}} plus a hub flag per (snapshot, file)."""
    fx, nets = json.loads((a.work / "fixes.json").read_text()), json.loads((a.work / "nets.json").read_text())
    drop = dropped(a)
    data, flags, lost = {}, {}, {}
    for r, d in fx.items():
        if r in drop:
            continue
        idx, files, flag, commits = {}, [], [], []
        n = {0: [0, 0], 1: [0, 0]}
        for e in d["fixes"] + (d["more"] if more else []):
            net = nets.get(r, {}).get(e["half"])
            hubs = net and net.setdefault("_" + hub, set(net[hub]))
            k, rec = [], []
            for p, recent in zip(e["files"], e["recent"]):
                n[e["sec"]][1] += 1
                if not net or p not in net["size"]:
                    n[e["sec"]][0] += 1
                    continue
                key = (net["sha"], p)
                if key not in idx:
                    idx[key] = len(files)
                    files.append([p, net[size][p], U.component(r, p)])
                    flag.append(p in hubs)
                k.append(idx[key])
                rec.append(recent)
            if k:
                commits.append([e["sec"], e["cluster"], e["period"], k, rec, len(e["files"])])
        data[r], flags[r] = {"files": files, "commits": commits}, np.array(flag, bool)
        lost[r] = {"cve": n[1][0] / max(1, n[1][1]), "other": n[0][0] / max(1, n[0][1])}
    return data, flags, lost


def rows(d):
    """Strata and weights from hubsec_power.units; the file bootstrap resamples paths, not (snapshot, path) pairs."""
    u = P.units(d)
    _, u["f_boot"] = np.unique(np.array([x[0] for x in d["files"]])[u["f"]], return_inverse=True)
    return u


def run(data, flags, rng, change=None):
    ps = {}
    for r, d in data.items():
        u = rows(d)
        if change:
            change(u)
        ps[r] = P.parts(u, flags[r], rng)
    return P.decide(ps), ps


def control(a) -> int:
    """Gate 4: real CVE fixes are removed; a fake class of the same make-up is drawn from the comparison fixes."""
    data, flags, _ = load(a)
    rng, res = np.random.default_rng(2982), collections.Counter()
    plan = {}
    for r, d in data.items():
        size = np.array([f[1] for f in d["files"]], float)
        q = P.quintile(size, size[P.units(d)["f"]])
        def kind(c, d=d, q=q):
            big = max(c[3], key=lambda j: d["files"][j][1])
            return d["files"][big][2], int(q[big]), P.breadth(c[5])
        oth = [c for c in d["commits"] if not c[0]]
        cells = collections.defaultdict(list)
        for i, c in enumerate(oth):
            cells[kind(c)].append(i)
        plan[r] = (d["files"], oth, cells, collections.Counter(kind(c) for c in d["commits"] if c[0]))
    for _ in range(a.reps):
        fake = {}
        for r, (files, oth, cells, want) in plan.items():
            pick = set()
            for k, n in want.items():  # never more than half a cell, so a comparison remains
                pick |= set(rng.choice(cells[k], min(n, len(cells[k]) // 2), replace=False).tolist()) if len(cells[k]) > 1 else set()
            fake[r] = {"files": files, "commits": [[int(i in pick), *c[1:]] for i, c in enumerate(oth)]}
        res[run(fake, flags, rng)[0]["verdict"]] += 1
        sizes = {r: [sum(c[0] for c in d["commits"]), sum(plan[r][3].values())] for r, d in fake.items()}
    out = {k: n / a.reps for k, n in res.items()}
    ok = out.get("supported", 0) <= 0.05 and out.get("not evaluable", 0) <= 0.10
    print(json.dumps({"reps": a.reps, **out, "fake_vs_real_class_size": sizes, "gate": "pass" if ok else "FAIL"}))
    return 0


def score(a) -> int:
    def unweighted(u):
        u["w"] = np.ones(len(u["w"]))

    def show(res, ps):
        per = {}
        for r, p in ps.items():
            with np.errstate(all="ignore"):
                est = np.log(p["nd"][0] / p["nd"][1])
                b = np.log(p["boot"][..., 0] / p["boot"][..., 1])
            ok = [x[np.isfinite(x)] for x in b]
            se = max((float(x.std()) for x in ok if len(x) > 10), default=float("nan"))
            per[r] = {"or": float(np.exp(est)), "ci": [float(np.exp(est - 1.96 * se)), float(np.exp(est + 1.96 * se))],
                      "expected_exposed": p["expected"], "hub_files": p["hub_files"]}
        o = {k: v for k, v in res.items() if k not in ("log_or", "ci", "leave_one_out")}
        if "log_or" in res:
            o |= {"or": float(np.exp(res["log_or"])), "ci": [float(np.exp(x)) for x in res["ci"]],
                  "leave_one_out": {r: float(np.exp(x)) for r, x in res["leave_one_out"].items()}}
        return o | {"per_repo": per}

    if a.out is None or not a.out.parent.is_dir():
        raise SystemExit("--out must name a file in an existing directory")
    new = lambda: np.random.default_rng(2982)
    data, flags, lost = load(a)
    out = {"dropped_repos": a.drop or "", "units_without_functions": lost, "H1": show(*run(data, flags, new()))}
    for r, d in data.items():
        out.setdefault("counts", {})[r] = {"cve": sum(c[0] for c in d["commits"]), "other": sum(1 - c[0] for c in d["commits"])}
    out["S1 unweighted"] = show(*run(data, flags, new(), unweighted))
    for lab, kw in (("S2 name-matched calls", {"hub": "hub_name"}), ("S3 top 2%", {"hub": "hub_2pct"}),
                    ("S3 top 0.5%", {"hub": "hub_05pct"}), ("S5 size in lines", {"size": "loc"}), ("S6 all fix classes", {"more": True})):
        x, f, _ = load(a, **kw)
        out[lab] = show(*run(x, f, new()))
    P.NQ = 10
    out["S4 size deciles"] = show(*run(data, flags, new()))
    P.NQ, P.THIRD = 5, "recent"
    out["S7 recent activity"] = show(*run(data, flags, new()))
    P.THIRD = "breadth"
    a.out.write_text(json.dumps(out, indent=1))
    print(json.dumps(out["H1"], indent=1))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=("scan", "build", "control", "score"))
    for x in ("work", "pool", "python", "engine", "out"):
        ap.add_argument("--" + x, type=Path)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--drop", default="")
    a = ap.parse_args()
    a.work = a.work.resolve()
    return {"scan": scan, "build": build, "control": control, "score": score}[a.step](a)


if __name__ == "__main__":
    raise SystemExit(main())
