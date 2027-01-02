#!/usr/bin/env python3
# ==============================================================================
# temporal-crucible
# Copyright (c) 2026 Joe Esquibel
# Licensed under the PolyForm Noncommercial License 1.0.0 (see LICENSE).
# ==============================================================================
"""Curl re-check (calls) (docs/curl_recheck_calls.md): re-measure the curl part of CGT, CGN and CGK with a newer engine. EXPLORATORY.

    PY=<venv with numpy, scipy, networkx>/bin/python; export SFS_SRC=<popan>/structural-fingerprint-scanner/src
    $PY tools/curl_recheck_calls.py scan  --work W --python <engine venv>/bin/python --engine <gitgalaxy checkout> [--jobs 4]
    $PY tools/curl_recheck_calls.py build --work W --old-scratch <cgt-study>/scratch
    $PY tools/curl_recheck_calls.py score --work W --arm A --label raw      # arms A B C D x labels raw v3c; run them in parallel
    $PY tools/curl_recheck_calls.py cgt3  --work W --old-scratch <cgt-study>/scratch --new-db <scan of scratch/cgt3/curl/src>
    $PY tools/curl_recheck_calls.py table --work W --out docs/curl_recheck_calls.json

Arms: A = the studies' cached networks (old engine). B = new engine, the studies' own name matching, the same files as A.
C = new engine, the engine's resolved calls, the same files. D = as C, plus the files the old engine skipped.
The statistics are the studies' own functions (cgt_eval, cgn_eval, cgk_eval), restricted to curl.
"""
from __future__ import annotations

import argparse
import collections
import contextlib
import io
import json
import os
import pickle
import queue
import sqlite3
import subprocess
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).parent))
LABELS = {"raw": "curl_xc.json", "v3c": "curl_xc2.json"}
GUESSED = ("tie", "proximate", "unseen")  # resolver steps that did not settle on one target


def scan(a) -> int:
    from _engine import POOL_DIR, SCAN_ENV
    work = a.work.resolve()
    (work / "snap").mkdir(parents=True, exist_ok=True)
    revs = [r["sha"] for r in json.loads((ROOT / "walks/curl_quarterly.json").read_text())["revisions"]
            if r.get("status", "ok") == "ok"]
    todo, failed = queue.Queue(), []
    for s in dict.fromkeys(reversed(revs)):  # newest (slowest) first
        if not (work / "snap" / f"{s}.db").exists():
            todo.put(s)
    env = {**SCAN_ENV, "PYTHONPATH": str(a.engine.resolve()), "COMMUNITY_FREE_TIER": "1"}

    def worker(i):
        d = work / f"worker{i}"
        d.mkdir(exist_ok=True)
        clone = d / "curl"
        if not clone.exists():
            subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", str(POOL_DIR / "curl"), str(clone)], check=True)
        while True:
            try:
                sha = todo.get_nowait()
            except queue.Empty:
                return
            subprocess.run(["git", "-C", str(clone), "checkout", "-qf", sha], check=True)
            subprocess.run(["git", "-C", str(clone), "clean", "-qfdx"], check=True)
            for f in d.glob("curl_galaxy*"):
                f.unlink()
            r = subprocess.run(["nice", str(a.python.absolute()), "-m", "gitgalaxy.galaxyscope", "--db-only", "curl"],
                               cwd=d, env=env, capture_output=True, text=True)
            out = d / "curl_galaxy_master.db"
            if r.returncode == 0 and out.exists():
                out.rename(work / "snap" / f"{sha}.db")
                print(sha[:9], "left", todo.qsize(), flush=True)
            else:
                failed.append(sha)
                print("FAIL", sha, (r.stderr or r.stdout)[-300:], flush=True)
    threads = [threading.Thread(target=worker, args=(i,)) for i in range(a.jobs)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    return 1 if failed else 0


def build(a) -> int:
    import cgt_eval as G
    import sfs_eval as S
    con = sqlite3.connect(f"file:{S.DBS['curl']}?mode=ro", uri=True)
    old_files = collections.defaultdict(set)
    for p, s in con.execute("SELECT file_path, commit_hash FROM file_data"):
        old_files[s].add(p)
    A = pickle.loads((a.old_scratch / "net_curl.pkl").read_bytes())
    merged = a.work / "merged.db"
    merged.unlink(missing_ok=True)
    M = sqlite3.connect(merged)
    M.execute("PRAGMA synchronous=off")
    nets, off, cols = {k: [] for k in "BCD"}, 0, None
    for sn in A:
        c = sqlite3.connect(f"file:{a.work / 'snap' / (sn['sha'] + '.db')}?mode=ro", uri=True)
        assert {x[0] for x in c.execute("SELECT DISTINCT commit_hash FROM file_data")} == {sn["sha"]}
        if cols is None:
            cols = [r[1] for r in c.execute("PRAGMA table_info(function_data)")]
            M.execute("CREATE TABLE file_data(id INTEGER PRIMARY KEY, file_path, commit_hash, language)")
            M.execute("CREATE TABLE repo_data(commit_hash)")
            M.execute(f"CREATE TABLE function_data({','.join(cols)})")
            pos = cols.index("file_id")
            key = cols.index("id")
        files = dict(c.execute("SELECT id, file_path FROM file_data"))
        M.executemany("INSERT INTO file_data VALUES(?,?,?,?)",
                      [(i + off, p, sn["sha"], lang) for i, p, lang in c.execute("SELECT id, file_path, language FROM file_data")])
        M.execute("INSERT INTO repo_data VALUES(?)", (sn["sha"],))
        rows = [list(r) for r in c.execute(f"SELECT {','.join(cols)} FROM function_data")]
        fn, calls = {}, {}
        for r in rows:
            d = dict(zip(cols, r))
            path = files[d["file_id"]]
            if d["func_name"] and (d["loc"] or 0) >= 3 and G.is_c(path):
                fn[r[key]] = (path, str(d["func_name"]).split("::")[-1])
                calls[r[key]] = d["calls_out_to"]
            r[pos] += off
        M.executemany(f"INSERT INTO function_data VALUES({','.join('?' * len(cols))})", rows)
        off += max(files) + 1
        ok = old_files[sn["sha"]]
        nb, eb = G.network([(*v, G.parse_calls(calls[i])) for i, v in fn.items() if v[0] in ok])
        q = ("SELECT src_func_id, dst_func_id FROM fcall_data WHERE kind='call' AND src_func_id IS NOT NULL AND "
             f"dst_func_id IS NOT NULL AND step NOT IN ({','.join('?' * len(GUESSED))})")
        res = {(fn[x], fn[y]) for x, y in c.execute(q, GUESSED) if x in fn and y in fn and fn[x][1] != fn[y][1]}
        same = {e for e in res if e[0][0] in ok and e[1][0] in ok}
        for k, n, e in (("B", nb, eb), ("C", nb, same), ("D", set(fn.values()), res)):
            nets[k].append({"sha": sn["sha"], "ct": sn["ct"], "nodes": n, "edges": e, "names": {x for _, x in n}})
    M.execute("CREATE INDEX i1 ON function_data(file_id)")
    M.commit()
    for k, v in {"A": A, **nets}.items():
        (a.work / "arms" / k).mkdir(parents=True, exist_ok=True)
        (a.work / "arms" / k / "net_curl.pkl").write_bytes(pickle.dumps(v))
    return 0


def _shadow_root(work: Path, label: str) -> Path:
    """The scorers read <root>/events/curl_xc.json, so the label is chosen by what that path points at."""
    d = work / f"label-{label}" / "events"
    d.mkdir(parents=True, exist_ok=True)
    link = d / "curl_xc.json"
    if not link.exists():
        with contextlib.suppress(FileExistsError):
            link.symlink_to(ROOT / "events" / LABELS[label])
    return d.parent


def score(a) -> int:
    import numpy as np
    from scipy.stats import spearmanr

    import cgk_eval as K
    import cgn_eval as N
    import cgt_eval as G
    import sfs_eval as S
    G.REPOS = ("curl",)
    N.REPO_ROOT = K.REPO_ROOT = _shadow_root(a.work, a.label)
    sc = a.work / "arms" / a.arm
    if a.arm != "A":
        S.DBS["curl"] = a.work / "merged.db"
    nets = pickle.loads((sc / "net_curl.pkl").read_bytes())
    P = G.pairs("curl", nets)
    rng = np.random.default_rng(G.SEED)
    R, C = [p["R"] for p in P], [p["C"] for p in P]
    out = {"snapshots": len(nets), "last": {"functions": len(nets[-1]["nodes"]), "calls": len(nets[-1]["edges"])}}
    out["CGT-1"] = {"median_r": float(np.median([p["r"] for p in P])), "top_decile_share": G.top_decile_share(R),
                    "gini_diff": G.gini(R) - G.gini(C), "gini_diff_lo": float(np.quantile(G.block_boot(R, C, rng), 0.01 / 3))}
    E = G.residuals(R, C)
    rel = G.releases("curl")
    has = np.array([any(p["t0"] < t <= p["t1"] for t in rel) for p in P])
    diff = lambda m: float(E[m].mean() - E[~m].mean())  # noqa: E731
    sp = spearmanr([p["new_files"] for p in P], E, alternative="greater")
    out["CGT-2"] = {"a_diff": diff(has), "a_p": float(np.mean([diff(rng.permutation(has)) >= diff(has) for _ in range(5000)])),
                    "b_rho": float(sp.statistic), "b_p": float(sp.pvalue)}
    xc = json.loads((ROOT / "events" / LABELS[a.label]).read_text())["events"]
    fix = collections.defaultdict(list)
    for e in xc:
        for f in e.get("c_files", []):
            fix[f].append(e["ct"])
    lo, hi, rows = min(e["ct"] for e in xc), max(e["ct"] for e in xc), []
    for i, p in enumerate(P):
        if p["t1"] < lo or p["t1"] + G.YEAR > hi:
            continue
        size = collections.Counter(f for f, _ in nets[i + 1]["nodes"])
        for f, ch in p["file_churn"].items():
            if ch > 0:
                rows.append((f in p["rewired_files"], ch, any(p["t1"] < t <= p["t1"] + G.YEAR for t in fix.get(f, ())),
                             size.get(f, 0), any(p["t1"] - G.YEAR < t <= p["t1"] for t in fix.get(f, ()))))
    qc, qs = N.quint([r[1] for r in rows]), N.quint([r[3] for r in rows])
    keys = {"CGT-4": lambda r: (N.qof(qc, r[1]),), "CGT-4+size": lambda r: (N.qof(qc, r[1]), N.qof(qs, r[3])),
            "CGT-4+size+history": lambda r: (N.qof(qc, r[1]), N.qof(qs, r[3]), r[4])}
    for name, key in keys.items():
        st = collections.defaultdict(lambda: [0, 0, 0, 0])
        for r in rows:
            st[key(r)][(0 if r[2] else 1) + (0 if r[0] else 2)] += 1
        out[name] = G.cmh([tuple(x) for x in st.values()])
    for name, mod in (("CGN", N), ("CGK", K)):
        (sc / "pairs_curl.pkl").write_bytes(pickle.dumps(P)) if not (sc / "pairs_curl.pkl").exists() else None
        sys.argv, buf = ["x", "--scratch", str(sc)], io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.main()
        out[name] = json.loads(buf.getvalue())
    (a.work / f"score-{a.arm}-{a.label}.json").write_text(json.dumps(out, default=str))
    return 0


def cgt3(a) -> int:
    import numpy as np

    import cgt_eval as G
    root = a.old_scratch / "cgt3" / "curl"
    meta = json.loads((root / "meta.json").read_text())
    strict = {e["sha"][:12] for e in json.loads((ROOT / "events" / LABELS["v3c"]).read_text())["events"]}
    res = {}
    for arm, db in (("A", next((root / "out").glob("*_galaxy_master.db"))), ("B", a.new_db)):
        rw = G.cgt3_rewire(db, meta, pickle.loads((a.work / "arms" / arm / "net_curl.pkl").read_bytes()))
        qs = np.quantile([x["size"] for x in rw.values()], [.2, .4, .6, .8])
        for label in LABELS:
            v = [x for s, x in rw.items() if label == "raw" or x["class"] != "other-fix" or s in strict]

            def cmh(one, two, greater):
                st = collections.defaultdict(lambda: [0, 0, 0, 0])
                for x in v:
                    if x["class"] in (one, two):
                        st[int(np.searchsorted(qs, x["size"], side="right"))][(0 if x["rewire"] else 1) + (0 if x["class"] == one else 2)] += 1
                return G.cmh([tuple(s) for s in st.values()], greater)
            res[f"{arm}-{label}"] = {
                "rate": {c: [round(float(np.mean([x["rewire"] for x in v if x["class"] == c])), 3), sum(x["class"] == c for x in v)]
                         for c in G.CLASSES},
                "3a regression > latent": cmh("regression", "latent", True), "3b latent < other": cmh("latent", "other-fix", False),
                "extrinsic < other": cmh("extrinsic", "other-fix", False)}
    (a.work / "cgt3.json").write_text(json.dumps(res))
    return 0


def table(a) -> int:
    res = {}
    for arm in "ABCD":
        for label in LABELS:
            o = json.loads((a.work / f"score-{arm}-{label}.json").read_text())
            n, k, c = o["CGN"], o["CGK"], "curl"
            cell = lambda d: {x: d[x] for x in ("or", "z", "exposed", "verdict", "call") if x in d}  # noqa: E731
            row = {x: o[x] for x in ("snapshots", "last", "CGT-1", "CGT-2", "CGT-4", "CGT-4+size", "CGT-4+size+history")}
            row["A1"] = n["A"]["A1"]["per_repo"][c]
            row["A2"] = {"share": n["A"]["A2"]["share_within_8q"], "n": n["A"]["A2"]["hubs_born_in_window"]}
            row["A3"] = n["A"]["A3"]["per_repo"][c]
            row["B"] = n["B"]["per_repo"][c]
            row.update({x: cell(n[x[0]][x]) for x in ("C1", "C2", "C3", "C4", "D1", "D2", "E1")})
            row.update({x: cell(k[x]) for x in ("K1", "K2", "K3", "H1")})
            row.update({x: cell(v) for x, v in k["F"].items()})
            row["KS"] = k["KS_summary"]
            res[f"{arm}-{label}"] = row
    if (a.work / "cgt3.json").exists():
        res["CGT-3"] = json.loads((a.work / "cgt3.json").read_text())
    a.out.write_text(json.dumps(res, indent=1, default=str) + "\n")
    f = lambda x: "-" if x is None else f"{float(x):.2f}"  # noqa: E731
    for x in ("CGT-4", "CGT-4+size", "CGT-4+size+history", "C1", "C2", "C3", "C4", "D1", "D2", "E1", "K1", "K2", "K3", "H1",
              *(f"F{i}" for i in range(1, 12))):
        print(f"{x:20}", *(f"{k}: {f(v[x]['or'])} z{f(v[x]['z'])} {str(v[x].get('call', v[x].get('verdict', '')))[:8]:9}"
                           for k, v in res.items() if k != "CGT-3"))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=("scan", "build", "score", "cgt3", "table"))
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--python", type=Path)
    ap.add_argument("--engine", type=Path)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--old-scratch", type=Path)
    ap.add_argument("--new-db", type=Path)
    ap.add_argument("--arm", choices=tuple("ABCD"))
    ap.add_argument("--label", choices=tuple(LABELS), default="raw")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    a.work = a.work.resolve()
    return globals()[a.step](a)


if __name__ == "__main__":
    raise SystemExit(main())
