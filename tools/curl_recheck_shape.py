#!/usr/bin/env python3
# ==============================================================================
# temporal-crucible
# Copyright (c) 2026 Joe Esquibel
# Licensed under the PolyForm Noncommercial License 1.0.0 (see LICENSE).
# ==============================================================================
"""Re-measure the curl part of the function-shape and keyword-mix studies with a newer engine. EXPLORATORY.

    export SFS_SRC=<popan>/structural-fingerprint-scanner/src
    python tools/curl_recheck_shape.py build --work W                     # one DB per arm from W/snap (see curl_recheck_calls.py)
    python tools/curl_recheck_shape.py run --work W --arm old|new|new-all --study life|sig|sfs|lat|stable|gr
    PYTHONPATH=<engine checkout> python tools/curl_recheck_shape.py run --work W --arm old|new --study fixk|latf --label raw|v3c

Arms: old = the studies' own scan DB; new = the new engine, only the C/C++ files the old engine also recorded;
new-all = the new engine, every file. The statistics come from nh_eval, evo_eval, sfs_eval and lat_eval.
"""
from __future__ import annotations

import argparse
import contextlib
import json
import os
import sqlite3
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / "exploratory"))
TABLES = ("file_data", "function_data", "repo_data", "edge_data")


def old_db() -> Path:
    import nh_eval
    return Path(nh_eval.DBS["curl"])


def build(a) -> int:
    con = sqlite3.connect(f"file:{OLD}?mode=ro", uri=True)
    shas = [s["sha"] for s in json.loads((ROOT / "walks/curl_quarterly.json").read_text())["revisions"]]
    old = {}
    for p, s in con.execute("SELECT file_path, commit_hash FROM file_data"):
        old.setdefault(s, set()).add(p)
    for arm in ("new", "new-all"):
        out = a.work / f"shape-{arm}.db"
        out.unlink(missing_ok=True)
        M, cols, offs = sqlite3.connect(out), None, dict.fromkeys(TABLES, 0)
        M.execute("PRAGMA synchronous=off")
        for sha in dict.fromkeys(shas):
            c = sqlite3.connect(f"file:{a.work / 'snap' / (sha + '.db')}?mode=ro", uri=True)
            if cols is None:
                cols = {t: [r[1] for r in c.execute(f"PRAGMA table_info({t})")] for t in TABLES}
                for t in TABLES:
                    M.execute(c.execute("SELECT sql FROM sqlite_master WHERE name=?", (t,)).fetchone()[0])
                # the studies' DB holds no resolved calls, so the table stays empty in both arms
                M.execute(c.execute("SELECT sql FROM sqlite_master WHERE name='fcall_data'").fetchone()[0])
            keep = {i for i, p, lang in c.execute("SELECT id, file_path, language FROM file_data")
                    if arm == "new-all" or lang not in ("c", "cpp") or p in old[sha]}
            new_off = dict(offs)
            for t in TABLES:
                ref = {"function_data": ("file_id",), "edge_data": ("src_file_id", "dst_file_id")}.get(t, ())
                ix, rid = [cols[t].index(x) for x in ref], cols[t].index("id")
                rows = []
                for r in c.execute(f"SELECT {','.join(cols[t])} FROM {t}"):
                    r = list(r)
                    if (t == "file_data" and r[rid] not in keep) or any(r[i] not in keep for i in ix):
                        continue
                    new_off[t] = max(new_off[t], r[rid] + offs[t])
                    r[rid] += offs[t]
                    for i in ix:
                        r[i] += offs["file_data"]
                    rows.append(r)
                M.executemany(f"INSERT INTO {t} ({','.join(cols[t])}) VALUES ({','.join('?' * len(cols[t]))})", rows)
            offs = new_off
        for s in ("CREATE INDEX i1 ON function_data(file_id)", "CREATE INDEX i2 ON file_data(commit_hash)",
                  "CREATE INDEX i3 ON edge_data(commit_hash)"):
            M.execute(s)
        M.commit()
        print(arm, {t: M.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in TABLES}, flush=True)
    return 0


def life(db, a):
    import nh_eval as N
    N.DBS = {"curl": db}
    d = N.life("curl")
    med, alive = N.km(*d["km"], [5, 10])
    c = N.life_counts(d["trans"])
    death, change, older, kept = N.rates(c.sum(axis=0))
    rng = np.random.default_rng(N.SEED)
    b = []
    for _ in range(N.ITERS):
        x, y, o, k = N.rates(c[rng.integers(0, len(c), len(c))].sum(axis=0))
        b.append((x[0] / x[2], o / y[0], k))
    q = np.nanquantile(np.array(b), [0.01, 0.99], axis=0)
    return {"functions": d["n_funcs"], "median_life_years": med, "alive_5y": alive[5], "alive_10y": alive[10],
            "LIFE-H1 young/old death": [death[0] / death[2], q[0][0], q[1][0]], "LIFE-H2 old/young change": [older / change[0], q[0][1], q[1][1]],
            "LIFE-H3 archetype kept": [kept, q[0][2], q[1][2]]}


def sig(db, a):
    import evo_eval as E
    E.DBS = {"curl": db}
    fam, ss = E.sig_data("curl")
    drift = np.array([E.jsd(ss[i - 1]["mix"], ss[i]["mix"]) for i in range(1, len(ss))])
    k = int(np.ceil(0.1 * len(drift)))
    cs = []
    for i, s in enumerate(ss):
        j = next((j for j in range(i + 1, len(ss)) if ss[j]["ct"] >= s["ct"] + E.YEAR), None)
        if j is None:
            break
        for p, v in s["files"].items():
            w = ss[j]["files"].get(p)
            if w is not None and v.sum() >= 20 and w.sum() >= 20:
                cs.append(float(v @ w / (np.linalg.norm(v) * np.linalg.norm(w))))
    far = [E.jsd(x["mix"], y["mix"]) for i, x in enumerate(ss) for y in ss[i + 1:] if y["ct"] - x["ct"] >= 5 * E.YEAR]
    return {"SIG-H2 top-10% share of drift": float(np.sort(drift)[::-1][:k].sum() / drift.sum()), "total_drift": float(drift.sum()),
            "SIG-H3 median 1y cosine": float(np.median(cs)), "files_below_0.9": float(np.mean(np.array(cs) < 0.9)),
            "median_jsd_5y_apart": float(np.median(far)), "families": len(fam),
            "mix_last": dict(zip(fam, np.round(ss[-1]["mix"], 4).tolist()))}


def sfs(db, a):
    import sfs_eval as S
    from scipy.stats import spearmanr
    S.DBS = {"curl": db}
    ref, params = S.load_reference("structure"), S.TwinParams()
    rows, prev = [], None
    ys = S.yearly("curl")
    for k, s in enumerate(ys):
        d = S.export("curl", s["sha"], a.work / "sfs" / a.arm / f"{s['year']}_{s['sha'][:12]}")
        fp = S.build(S.load_scan(d, ref.signal_columns, name=f"curl@{s['year']}"), ref, min_loc=3)
        if prev:
            p, q = prev[0].functions, fp.functions
            ret = S._kept(p, S.find_twins(p, q, params), S.find_twins(q, p, params), params.min_loc)
            row = {"year": ys[k - 1]["year"], "retention": ret, "name_survival": S.name_survival(prev[1], d)}
            for label, root in (("raw", "curl_xc.json"), ("v3c", "curl_xc2.json")):
                ev = [e for e in json.loads((ROOT / "events" / root).read_text())["events"] if ys[k - 1]["ct"] < e["ct"] <= s["ct"]]
                row[label] = [len(ev)] + [sum(e["class"] == c for e in ev) / len(ev) if ev else None for c in ("regression", "latent", "extrinsic")]
            rows.append(row)
        prev = (fp, d)
    out = {"years": len(rows), "median_retention": float(np.median([r["retention"] for r in rows])),
           "median_name_survival": float(np.median([r["name_survival"] for r in rows])),
           "SFS-H2 rho(retention, name survival)": float(spearmanr([r["retention"] for r in rows], [r["name_survival"] for r in rows]).statistic),
           "lowest": [[r["year"], round(r["retention"], 3)] for r in sorted(rows, key=lambda r: r["retention"])[:3]], "rows": rows}
    for label in ("raw", "v3c"):
        g = [r for r in rows if r[label][0] >= 5]
        for i, c in enumerate(("regression", "latent", "extrinsic"), 1):
            out[f"rho(turnover, {c} share) {label}"] = float(spearmanr([1 - r["retention"] for r in g], [r[label][i] for r in g]).statistic)
    return out


def lat(db, a):
    import chg2_eval as C2
    import lat_eval as T
    import nh_eval as N
    N.DBS = C2.DBS = {"curl": db}
    N.snapshots.__globals__["DBS"] = C2.DBS
    T.REPOS = ("curl",)
    real = C2.train_predict
    # leave-one-repo-out has nothing to train on with one repo: return a constant score, and drop that half below
    C2.train_predict = lambda X, y, tr, te, *r: real(X, y, tr, te, *r) if np.asarray(tr).any() else (np.zeros(int(np.asarray(te).sum())), None)
    out = []
    T.run_M(T.Lattice(), np.random.default_rng(T.SEED), out)
    return {"text": out}


def stable(db, a):
    """How often a function's set of present keyword columns changes, for functions whose source text is the same."""
    import chg2_eval as C2
    import nh_eval as N
    N.DBS = C2.DBS = {"curl": db}
    snaps, per, n = C2.load("curl")
    moved = units = 0
    never = {}
    for x, y in zip(per, per[1:]):
        for key in x.keys() & y.keys():
            ch = tuple(v > 0 for v in x[key][4]) != tuple(v > 0 for v in y[key][4])
            units += 1
            moved += ch
            never[key] = never.get(key, False) or ch
    shapes = {}
    for v in per[-1].values():
        s = tuple(z > 0 for z in v[4])
        shapes[s] = shapes.get(s, 0) + 1
    top = sorted(shapes.values(), reverse=True)
    return {"signals": n, "units": units, "units_moved": moved / units, "functions": len(never),
            "never_moved": 1 - sum(never.values()) / len(never), "distinct_shapes_last": len(shapes),
            "shapes_covering_half": int(np.searchsorted(np.cumsum(top), sum(top) / 2) + 1), "functions_last": sum(top)}


def _fixes(label):
    """chg_eval.fix_events for curl on the chosen label; v3c only filters the other-fix class."""
    import chg_eval as C
    real, strict = C.fix_events, {e["sha"] for e in json.loads((ROOT / "events/curl_xc2.json").read_text())["events"]}

    def events(r):
        ev, last = real(r)
        return [e for e in ev if label == "raw" or e[3] != "other-fix" or e[1] in strict], last
    return events


def _tables(path):
    return [x for x in path.read_text().splitlines() if x.startswith(("| **", "- ", "| F", "| k"))]


def gr(db, a):
    import chg_eval as C
    import gr_eval as R
    import nh_eval as N
    N.DBS = R.DBS = C.DBS = {"curl": db}
    N.snapshots.__globals__["DBS"] = N.DBS
    R.REPOS, R.DOCS_DIR = ("curl",), a.work / f"out-{a.arm}-gr"
    R.DOCS_DIR.mkdir(exist_ok=True)
    # Same columns in both arms: drop whatever the old scan did not have (the newer engine also adds text columns).
    names = lambda p: {c[1] for c in sqlite3.connect(f"file:{p}?mode=ro", uri=True).execute("PRAGMA table_info(function_data)")}  # noqa: E731
    R.K.NON_SIGNAL |= names(a.crucible) - names(OLD)
    sys.argv = ["x", "--crucible", str(a.crucible)]
    R.main()
    return {"text": _tables(R.DOCS_DIR / "gr.md")}


def fixk(db, a):
    import fortv_fixk_eval as F
    F.REPOS, F.fix_events, F.DOCS_DIR = ("curl",), _fixes(a.label), a.work / f"out-{a.arm}-fixk-{a.label}"
    F.DOCS_DIR.mkdir(exist_ok=True)
    F.main()
    return {"text": _tables(F.DOCS_DIR / "fortv_fixk.md")}


def latf(db, a):
    import lat_eval as T
    T.REPOS, T.fix_events = ("curl",), _fixes(a.label)
    lattice, out = T.Lattice(), []
    cols = set(T._worker()["col"](k) for k in T._worker()["rules"]["c"])
    T.run_F(lattice, np.random.default_rng(T.SEED), out)
    return {"lattice_signals_missing": sorted(set(lattice.U) - cols), "text": out}


def main() -> int:
    global OLD
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=("build", "run"))
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--arm", choices=("old", "new", "new-all"))
    ap.add_argument("--study", choices=("life", "sig", "sfs", "lat", "stable", "gr", "fixk", "latf"))
    ap.add_argument("--label", choices=("raw", "v3c"), default="raw")
    ap.add_argument("--crucible", type=Path, help="gr: a language-crucible scan by the same engine as the arm")
    a = ap.parse_args()
    a.work = a.work.resolve()
    OLD = old_db()
    if a.step == "build":
        return build(a)
    db = OLD if a.arm == "old" else a.work / f"shape-{a.arm}.db"
    with contextlib.redirect_stdout(sys.stderr):
        res = globals()[a.study](db, a)
    (a.work / f"shape-{a.arm}-{a.study}-{a.label}.json").write_text(json.dumps(res, indent=1, default=float))
    print(a.arm, a.study, json.dumps({k: v for k, v in res.items() if k not in ("rows", "mix_last")}, default=float)[:2500])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
