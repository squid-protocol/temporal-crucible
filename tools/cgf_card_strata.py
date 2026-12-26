#!/usr/bin/env python3
# ==============================================================================
# temporal-crucible
# Copyright (c) 2026 Joe Esquibel
# Licensed under the PolyForm Noncommercial License 1.0.0 (see LICENSE).
# ==============================================================================
"""CGF stage-1 card, part B: structure-only tables at one snapshot (HEAD) per repository. OUTCOME-FREE: no commit after
the snapshot is read (only merge authorship before it, for the bot-merge share), and nothing is split by any change.

    python tools/cgf_card_strata.py --repos NAME=PATH:LANG,... --engine GG_CHECKOUT --engine-py PY --miner-py PY \
        --out docs/cgf_card [--jobs 2]

The call-kind classifier here is a PROVISIONAL PROTOTYPE (gitgalaxy#11136 is the real instrument): the miner's AST shape
head plus the call node's text, plus regex import tables per file. Known error classes are listed in the card. It is
good enough to count how often the contrasts are identifiable, not to measure anything.

Per repository it writes `cgf_card/strata/<name>.json` (tables) and `<name>_samples.json` (up to 30 callee functions per
contrast whose callers hold both kinds, with the call texts, for a hand read).
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).parent))
import cgf_card as CARD  # noqa: E402

CONFIDENT = {"class", "qualified", "typed", "file", "import", "unique", "proximate"}  # tools/laws_net.py:34
MINER_LANG = {"java": "java", "python": "python", "typescript": "typescript", "csharp": "csharp", "rust": "rust",
              "php": "php", "go": "go", "kotlin": "kotlin", "cpp": "cpp"}
CONTRASTS = (("object", "static"), ("chained", "object"), ("inherited", "object"))

# ----------------------------------------------------------------------------------------- miner side (runs in the
# miner interpreter, as a child process: `python cgf_card_strata.py --mine LANG ROOT FILELIST GGROOT`)
SELF_WORDS = {"self", "this", "super", "base", "parent", "static", "Self", "cls", "$this"}


def _strip_tail(t: str, o: str, c: str) -> str:
    """Remove a trailing balanced o...c group (e.g. the argument list) from t."""
    depth = 0
    for i in range(len(t) - 1, -1, -1):
        if t[i] == c:
            depth += 1
        elif t[i] == o:
            depth -= 1
            if depth == 0:
                return t[:i]
    return t


def split_call(text: str) -> tuple[str, str, str]:
    """(callee, access operator, qualifier text) from a call node's source text."""
    t = text.rstrip()
    for _ in range(3):
        if not t:
            break
        if t.endswith("}"):
            t = _strip_tail(t, "{", "}").rstrip()
        if t.endswith(")"):
            t = _strip_tail(t, "(", ")").rstrip()
        if t.endswith("!"):  # Rust macro bang
            t = t[:-1]
        while t.endswith(">"):
            t2 = _strip_tail(t, "<", ">").rstrip().removesuffix("::")
            if t2 == t or len(t2) >= len(t):  # an unmatched `>` (PHP `->`, TS `=>`): stop, never loop
                t = t[:-1]
                break
            t = t2
        if not t.endswith((")", "}")):
            break
    m = re.search(r"(\$?[A-Za-z_][\w$]*)\s*$", t)
    if not m:
        return "", "", t
    callee, rest = m.group(1), t[: m.start()].rstrip()
    op = ""
    for o in ("?->", "->", "?.", "::", "."):
        if rest.endswith(o):
            op, rest = o, rest[: -len(o)].rstrip()
            break
    return callee.lstrip("$"), op, re.sub(r"\s+", "", rest)


IMPORT_RX = {
    "python": [r"^\s*import\s+([\w.]+)(?:\s+as\s+(\w+))?", r"^\s*from\s+[\w.]+\s+import\s+\(?([^#\n]+)"],
    "go": [r'^\s*(?:import\s+)?(\w+)?\s*"([^"]+)"'],
    "typescript": [r"import\s+(\w+)\s*(?:,|from)", r"import\s+\*\s+as\s+(\w+)", r"import\s*(?:\w+\s*,\s*)?\{([^}]*)\}",
                   r"(?:const|let|var)\s+(\w+)\s*=\s*require\("],
    "java": [r"^\s*import\s+(?:static\s+)?[\w.]*\.(\w+)\s*;"], "kotlin": [r"^\s*import\s+[\w.]*\.(\w+)(?:\s+as\s+(\w+))?"],
    "csharp": [r"^\s*using\s+(\w+)\s*="], "rust": [r"^\s*(?:pub\s+)?use\s+([^;]+);"],
    "php": [r"^\s*use\s+([\w\\]+)(?:\s+as\s+(\w+))?\s*;"], "cpp": [r"^\s*namespace\s+(\w+)\s*="],
}


def imported_names(lang: str, text: str) -> set[str]:
    names: set[str] = set()
    for rx in IMPORT_RX.get(lang, []):
        for m in re.finditer(rx, text, re.M):
            g = [x for x in m.groups() if x]
            if not g:
                continue
            if lang == "python" and "from" in rx:
                for part in g[0].split(","):
                    bits = part.strip(" ()").split()
                    if bits:
                        names.add(bits[-1])
            elif lang == "python":
                names.add(m.group(2) or m.group(1).split(".")[0])
            elif lang == "go":
                names.add(m.group(1) or m.group(2).rsplit("/", 1)[-1])
            elif lang == "typescript" and "{" in rx:
                for part in g[0].split(","):
                    bits = part.strip().split()
                    if bits:
                        names.add(bits[-1])
            elif lang == "rust":
                for leaf in re.findall(r"(\w+)\s*(?:[,}]|$)", g[0].replace(" as ", " ")):
                    names.add(leaf)
            elif lang in ("php",):
                names.add(m.group(2) or m.group(1).rsplit("\\", 1)[-1])
            else:
                names.add(g[-1])
    return names - {"self", "super", "crate"}


def _is_type(name: str) -> bool:
    return bool(name) and name[0].isupper() and not re.fullmatch(r"[A-Z0-9_]{2,}", name)  # ALL_CAPS = a constant


def syntax_kind(head: str, op: str, qual: str, imports: set[str]) -> str:
    """Provisional syntactic kind: constructor / chained / self / bare / static / object / other."""
    if head in ("new", "constructor", "struct"):
        return "constructor"
    if head in ("self", "this", "super", "base", "parent", "static"):
        return "self"
    if head == "chained" or re.search(r"[\w$>\]!]\s*\(", qual):  # a call inside the receiver, not a cast or group
        return "chained"
    if not op:
        return "bare" if head in ("name", "function", "bare", "builtin", "local", "call", "method", "command") else "other"
    q = qual.lstrip("$")
    while "<" in q and ">" in q:  # generic arguments: Vec::<u8>, List<String>
        q2 = re.sub(r"(::)?<[^<>]*>", "", q)
        if q2 == q:
            break
        q = q2
    segs = re.split(r"\?->|->|\?\.|::|\.", q)
    if not all(re.fullmatch(r"\$?[A-Za-z_][\w$]*", s) for s in segs):
        return "object"  # subscripts, casts, literals as receivers
    if segs[0] in SELF_WORDS:
        return "self" if len(segs) == 1 else "object"  # this.field.m() binds by the field's object
    if op == "::":
        return "static"
    if len(segs) == 1:
        return "static" if (q in imports or _is_type(q)) else "object"
    if segs[0] in imports and not _is_type(segs[0]) or _is_type(segs[-1]):
        return "static"
    return "object"


def mine_main(lang: str, root: str, filelist: str, ggroot: str) -> None:
    sys.path.insert(0, str(Path(ggroot) / "tests" / "tools"))
    import graph_shape_miner as M
    extract = M.EXTRACTORS[MINER_LANG[lang]][1]
    out = []
    for rel in Path(filelist).read_text().splitlines():
        try:
            src = (Path(root) / rel).read_bytes()
            shapes = extract(src)
        except Exception as e:  # noqa: BLE001 - count, never stop
            out.append({"f": rel, "err": type(e).__name__})
            continue
        imports = imported_names(lang, src.decode("utf-8", "replace"))
        for s in shapes:
            if not s.key.startswith("call:") or not s.span:
                continue
            head = s.key[5:].split("+", 1)[0]
            text = src[s.span[0]: s.span[1]].decode("utf-8", "replace")
            callee, op, qual = split_call(text)
            out.append({"f": rel, "l": s.line, "h": head, "c": callee, "k": syntax_kind(head, op, qual, imports),
                        "t": text[:120].replace("\n", " ")})
    json.dump(out, sys.stdout)


# ----------------------------------------------------------------------------------------- card side
def engine_scan(src: Path, res: Path, engine: Path, py: str) -> Path | None:
    env = {**os.environ, "PYTHONPATH": str(engine), "GITGALAXY_LICENSE_KEY": "COMMUNITY_FREE_TIER",
           "GITGALAXY_DISABLE_GIT_HISTORY": "1"}
    p = subprocess.run([py, "-m", "gitgalaxy.galaxyscope", str(src), "--output", str(res) + "/"], env=env,
                       capture_output=True, text=True, errors="replace", timeout=6 * 3600)
    dbs = sorted(res.glob("*_galaxy_master.db"))
    if p.returncode != 0 or not dbs:
        (res.parent / "engine.err").write_text((p.stdout + p.stderr)[-6000:])
        return None
    return dbs[0]


def bot_merge_share(repo: Path) -> dict:
    fmt = subprocess.run(["git", "-C", str(repo), "-c", "gc.auto=0", "log", "--first-parent", "--merges",
                          "--since=5 years ago", "--format=%an|%ae"], capture_output=True, text=True, timeout=600,
                         env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0"}).stdout.splitlines()
    fp = subprocess.run(["git", "-C", str(repo), "-c", "gc.auto=0", "rev-list", "--first-parent", "--count",
                         "--since=5 years ago", "HEAD"], capture_output=True, text=True, timeout=600).stdout.strip()
    bots = [x for x in fmt if re.search(r"\[bot\]|bors|mergify|merge-queue|github-actions|kodiakhq", x, re.I)]
    return {"first_parent_commits_5y": int(fp or 0), "merges_5y": len(fmt), "bot_merges_5y": len(bots),
            "merge_share": round(len(fmt) / int(fp), 3) if fp and int(fp) else None}


def card_repo(name: str, path: Path, lang: str, engine: Path, py: str, miner_py: str, out: Path) -> str:
    target = out / "strata" / f"{name}.json"
    if target.exists():
        return f"{name}: done before"
    work = Path(tempfile.mkdtemp(prefix=f"cgf-{name}-", dir=os.environ.get("CGF_WORK", "/srv/storage_16tb/projects/tmp")))
    src, res = work / "src", work / "out"
    src.mkdir()
    res.mkdir()
    head = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    arch = subprocess.run(["git", "-C", str(path), "archive", head], capture_output=True)
    subprocess.run(["tar", "-x", "-C", str(src)], input=arch.stdout, capture_output=True)
    db = engine_scan(src, res, engine, py)
    if db is None:
        return f"{name}: engine scan failed (see {work}/engine.err)"
    # files of the language: units, and tests (for the test-share table)
    ls = [str(p.relative_to(src)) for p in src.rglob("*") if p.is_file()]
    raw = collections.Counter(CARD.cgf_language(p, False) for p in ls)
    repo_cpp = raw["cpp"] > raw["c"]
    ex = CARD.U.Excluder({a: (src / a).read_text(errors="replace") for a in ls if a.endswith(".gitattributes")},
                         include_tutorials=True)
    files, role = [], {}
    for p in ls:
        if CARD.cgf_language(p, repo_cpp) != lang:
            continue
        why = ex.why(p) or ("test" if CARD.cgf_test(p) else None)
        if why in (None, "test"):
            files.append(p)
            role[p] = "unit" if why is None else "test"
    fl = work / "files.txt"
    fl.write_text("\n".join(files))
    mp = subprocess.run([miner_py, "-I", __file__, "--mine", lang, str(src), str(fl), str(engine)], capture_output=True,
                        text=True, timeout=6 * 3600)
    if mp.returncode != 0:
        (work / "miner.err").write_text(mp.stderr[-6000:])
        return f"{name}: miner failed (see {work}/miner.err)"
    sites = json.loads(mp.stdout)
    tables = join_and_count(db, sites, role, str(src))
    tables.update(repo=name, path=str(path), language=lang, head=head, engine=subprocess.run(
        ["git", "-C", str(engine), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
        bot=bot_merge_share(path), files_unit=sum(1 for v in role.values() if v == "unit"),
        files_test=sum(1 for v in role.values() if v == "test"))
    samples = tables.pop("_samples")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(tables, indent=1))
    (out / "strata" / f"{name}_samples.json").write_text(json.dumps(samples, indent=1))
    subprocess.run(["rm", "-rf", str(work)])
    return f"{name}: ok"


def join_and_count(db: Path, sites: list[dict], role: dict[str, str], src_root: str) -> dict:
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    prefix = src_root.rstrip("/") + "/"
    fpath = {i: (p or "").removeprefix(prefix).removeprefix("./") for i, p in con.execute("SELECT id, file_path FROM file_data")}
    funcs = collections.defaultdict(list)
    fmeta = {}
    for fid, file_id, cls, name, start, loc in con.execute(
            "SELECT id, file_id, parent_class_id, func_name, start_line, loc FROM function_data"):
        funcs[fpath.get(file_id, "")].append((start or 0, fid))
        fmeta[fid] = (file_id, cls, name)
    for v in funcs.values():
        v.sort()
    classes = {cid: (name, parents) for cid, name, parents in con.execute(
        "SELECT id, class_name, inheritance_parents FROM class_data")}
    parents_of = collections.defaultdict(set)
    for cid, (cname, parents) in classes.items():
        for p in re.split(r"[,\s;]+", str(parents or "")):
            p = p.strip("[]\"' ").rsplit(".", 1)[-1].rsplit("::", 1)[-1].split("<", 1)[0]
            if p:
                parents_of[cname].add(p)

    def descends(child_cls, anc_cls) -> bool:
        if child_cls is None or anc_cls is None or child_cls not in classes or anc_cls not in classes:
            return False
        target, seen, frontier = classes[anc_cls][0], set(), {classes[child_cls][0]}
        for _ in range(8):
            nxt = set()
            for c in frontier:
                for p in parents_of.get(c, ()):
                    if p == target:
                        return True
                    if p not in seen:
                        seen.add(p)
                        nxt.add(p)
            frontier = nxt
        return False

    edges = collections.defaultdict(list)  # (src_func, callee name) -> rows
    steps_all = collections.Counter()
    for sf, callee, step, dfile, dfunc, dcls, sfile in con.execute(
            "SELECT src_func_id, callee, step, dst_file_id, dst_func_id, dst_class_id, src_file_id FROM fcall_data "
            "WHERE kind='call'"):
        steps_all[step] += 1
        edges[(sf, callee)].append((step, dfile, dfunc, dcls, sfile))

    def caller_of(path: str, line: int):
        lst = funcs.get(path)
        if not lst:
            return None
        lo, hi, best = 0, len(lst) - 1, None
        while lo <= hi:
            mid = (lo + hi) // 2
            if lst[mid][0] <= line:
                best, lo = lst[mid][1], mid + 1
            else:
                hi = mid - 1
        return best

    T = collections.Counter
    t_kind_all, t_kind_conf, t_kind_test = T(), T(), T()
    pair_kinds = collections.defaultdict(set)  # (caller func, callee func) -> kinds
    pair_meta = {}
    pair_text = collections.defaultdict(list)
    joined_edges = set()
    mine_err = sum(1 for s in sites if "err" in s)
    for s in sites:
        if "err" in s or not s.get("c"):
            continue
        r = role.get(s["f"])
        k = s["k"]
        if r == "unit":
            t_kind_all[k] += 1
        caller = caller_of(s["f"], s["l"])
        if caller is None:
            continue
        rows = edges.get((caller, s["c"]))
        if not rows:
            continue
        for step, dfile, dfunc, dcls, sfile in rows:
            if dfunc is None or dfile == sfile or step not in CONFIDENT:
                continue
            joined_edges.add((caller, s["c"]))
            c_cls = fmeta.get(caller, (None, None, None))[1]
            desc = descends(c_cls, dcls if dcls is not None else fmeta.get(dfunc, (None, None, None))[1])
            kind = {"self": "inherited", "bare": "inherited" if desc else "static"}.get(k, k)
            if r == "test":
                t_kind_test[kind] += 1
                continue
            t_kind_conf[kind] += 1
            key = (caller, dfunc)
            pair_kinds[key].add(kind)
            same_dir = str(PurePosixPath(fpath.get(sfile, "")).parent) == str(PurePosixPath(fpath.get(dfile, "")).parent)
            pair_meta[key] = (step, same_dir, desc)
            if len(pair_text[key]) < 3:
                pair_text[key].append(s["t"])

    conf_edge_keys = {(sf, callee) for (sf, callee), rows in edges.items()
                      if any(st in CONFIDENT and dfn is not None and dfi != sfi for st, dfi, dfn, _, sfi in rows)}
    callers_by_callee = collections.defaultdict(dict)
    multi = 0
    for (caller, callee), ks in pair_kinds.items():
        if len(ks) == 1:
            callers_by_callee[callee][caller] = next(iter(ks))
        else:
            multi += 1
    strata, samples = {}, {}
    for a, b in CONTRASTS:
        n_callees, informative, sample = 0, 0, []
        for callee, cs in callers_by_callee.items():
            if len(cs) < 2:
                continue
            n_callees += 1
            kinds = set(cs.values())
            if a in kinds and b in kinds:
                informative += 1
                if len(sample) < 30:
                    sample.append({"callee": fmeta.get(callee, (None, None, "?"))[2],
                                   "callers": [{"kind": k, "text": pair_text[(c, callee)]}
                                               for c, k in list(cs.items())[:8] if k in (a, b)]})
        strata[f"{a}_vs_{b}"] = {"callees_with_2plus_single_kind_callers": n_callees, "informative": informative}
        samples[f"{a}_vs_{b}"] = sample
    desc_object = sum(1 for key, ks in pair_kinds.items() if ks == {"object"} and pair_meta[key][2])
    step_kind, dir_kind, desc_kind = T(), T(), T()
    for key, ks in pair_kinds.items():
        if len(ks) != 1:
            continue
        k = next(iter(ks))
        step, same_dir, desc = pair_meta[key]
        step_kind[f"{step}|{k}"] += 1
        dir_kind[f"{'same_dir' if same_dir else 'other_dir'}|{k}"] += 1
        desc_kind[f"{'descendant' if desc else 'not_descendant'}|{k}"] += 1
    return {
        "fcall_rows_by_step": dict(steps_all),
        "confident_cross_file_edges_name_level": len(conf_edge_keys),
        "joined_edges_name_level": len(joined_edges & conf_edge_keys),
        "join_rate_on_edges": round(len(joined_edges & conf_edge_keys) / len(conf_edge_keys), 3) if conf_edge_keys else None,
        "sites_unit_by_kind": dict(t_kind_all),
        "sites_in_confident_cross_file_edges_by_kind": dict(t_kind_conf),
        "sites_from_test_files_in_confident_edges_by_kind": dict(t_kind_test),
        "function_pairs": len(pair_kinds), "function_pairs_mixed_kind": multi,
        "strata": strata, "object_callers_in_descendant_class": desc_object,
        "step_by_kind": dict(step_kind), "dir_by_kind": dict(dir_kind), "descent_by_kind": dict(desc_kind),
        "miner_file_errors": mine_err, "_samples": samples,
    }


def main() -> None:
    if sys.argv[1:2] == ["--mine"]:
        mine_main(*sys.argv[2:6])
        return
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repos", required=True, help="NAME=PATH:LANG,...")
    ap.add_argument("--engine", type=Path, required=True)
    ap.add_argument("--engine-py", required=True)
    ap.add_argument("--miner-py", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--jobs", type=int, default=2)
    a = ap.parse_args()
    specs = []
    for item in a.repos.split(","):
        name, rest = item.split("=", 1)
        path, lang = rest.rsplit(":", 1)
        specs.append((name, Path(path), lang))
    with cf.ProcessPoolExecutor(a.jobs) as ex:
        futs = [ex.submit(card_repo, n, p, lang, a.engine, a.engine_py, a.miner_py, a.out) for n, p, lang in specs]
        for f in cf.as_completed(futs):
            print(f.result(), flush=True)


if __name__ == "__main__":
    main()
