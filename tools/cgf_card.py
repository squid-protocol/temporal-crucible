#!/usr/bin/env python3
# ==============================================================================
# temporal-crucible
# Copyright (c) 2026 Joe Esquibel
# Licensed under the PolyForm Noncommercial License 1.0.0 (see LICENSE).
# ==============================================================================
"""CGF stage-1 feasibility card (docs/cgf_registration.md section 10; reconciliation 2026-12-15). OUTCOME-FREE:
nothing here reads whether any function changed after another changed, and no count is split by an outcome.

    python tools/cgf_card.py draw  --census docs/cgf_reviews/review2_sims/pool_feasibility.tsv --out DIR
    python tools/cgf_card.py strata --repos a,b --engine ENGINE_CHECKOUT --engine-py PY --out DIR   (cgf_card_strata.py)

`draw` (part A): which pool repositories qualify per language under the draft's filters and the opt-in unit rules
the reconciliation asked for (TypeScript apart from JavaScript; `.h` is C++ when the repository's unit files are
mostly C++; test patterns for C#, Kotlin, PHP, C++, `.test.tsx`/`.spec.tsx`, `conftest.py`, `*.Tests/`). The
opt-ins live here, not in tools/laws_units.py, so no earlier study's unit set moves (checklist item 18).
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import fnmatch
import json
import os
import subprocess
import sys
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).parent))
import laws_units as U  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
POOL = Path(os.environ.get("POOL", "/nvme-data/gitgalaxy-data"))
TODAY = dt.date(2026, 12, 15)  # the card's reference date: the window is the five full years before it
PANEL_ORDER = ["java", "python", "typescript", "go", "csharp", "rust", "kotlin", "cpp", "php"]  # section 6 order

# --------------------------------------------------------------------------------------------- opt-in unit rules
CGF_EXTS = {"java": (".java",), "python": (".py",), "typescript": (".ts", ".tsx"), "go": (".go",), "csharp": (".cs",),
            "rust": (".rs",), "kotlin": (".kt", ".kts"), "cpp": (".cc", ".cpp", ".cxx", ".hh", ".hpp"),
            "php": (".php",), "c": (".c",), "javascript": (".js", ".jsx", ".mjs", ".cjs"),
            # not panel languages: counted only so a repository's MAIN language is called right (flutter is Dart)
            "dart": (".dart",), "swift": (".swift",), "ruby": (".rb",), "scala": (".scala",), "zig": (".zig",),
            "elixir": (".ex", ".exs"), "objective-c++": (".mm",)}
CGF_TEST_NAMES = ("*Tests.cs", "*Test.cs", "*Test.kt", "*Tests.kt", "*Test.php", "*_test.cc", "*_unittest.cc",
                  "*_test.cpp", "*_unittest.cpp", "*.test.tsx", "*.spec.tsx", "conftest.py")
SKIP_SUFFIX = (".d.ts",)  # TypeScript declaration files declare, they do not call


def cgf_language(path: str, repo_cpp: bool) -> str | None:
    p = path.lower()
    if p.endswith(SKIP_SUFFIX):
        return None
    if p.endswith(".h"):
        return "cpp" if repo_cpp else "c"
    ext = PurePosixPath(p).suffix
    return next((lang for lang, exts in CGF_EXTS.items() if ext in exts), None)


def cgf_test(path: str) -> bool:
    if U.is_test(path):
        return True
    pp = PurePosixPath(path)
    if any(part.endswith((".Tests", ".Test", ".UnitTests", ".IntegrationTests")) for part in pp.parts[:-1]):
        return True
    return any(fnmatch.fnmatchcase(pp.name, pat) for pat in CGF_TEST_NAMES)


def unit_files(repo: Path) -> tuple[dict[str, int], collections.Counter]:
    """{language: unit files} at HEAD under the opt-in rules, and the exclusion reasons."""
    ls = subprocess.run(["git", "-C", str(repo), "-c", "gc.auto=0", "ls-files"], capture_output=True, text=True,
                        timeout=300, env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0"}).stdout
    paths = [x for x in ls.splitlines() if x]
    attrs = {}
    for a in (x for x in paths if PurePosixPath(x).name == ".gitattributes"):
        try:
            attrs[a] = (repo / a).read_text(errors="replace")
        except OSError:
            pass
    ex = U.Excluder(attrs, include_tutorials=True)
    raw = collections.Counter(cgf_language(p, False) for p in paths)
    repo_cpp = raw["cpp"] > raw["c"]
    units: collections.Counter = collections.Counter()
    why: collections.Counter = collections.Counter()
    for p in paths:
        lang = cgf_language(p, repo_cpp)
        if lang is None:
            continue
        reason = ex.why(p) or ("test" if cgf_test(p) else None)
        if reason:
            why[reason] += 1
        else:
            units[lang] += 1
    return dict(units), why


# --------------------------------------------------------------------------------------------- seen lists
FIX_RADIUS = ("curl redis nginx openssl libuv libgit2 git haproxy memcached tmux lua libssh2 mbedtls zstd caddy hugo "
              "fzf cli traefik grpc-go gin commons-io jsoup jackson-databind guava mockito maven postgres postgresql "
              "libxml2 prometheus commons-lang sphinx ripgrep").split()
CGT = "curl openssl libarchive harfbuzz ndpi".split()
CGR = "libgit2 postgres postgresql libxml2 redis prometheus commons-lang sphinx ripgrep".split()
TURN = "curl redis libgit2 impacket sqlmap ripgrep tigerbeetle expat libxml2 scapy sphinx commons-io prometheus".split()
OTHER = ["gitgalaxy", "commons-io"]


def seen_names() -> dict[str, str]:
    """{lower-case repository name: the first list that names it}."""
    seen: dict[str, str] = {}

    def add(names, src):
        for n in names:
            seen.setdefault(n.lower().rsplit("/", 1)[-1], src)
    d = json.loads((REPO_ROOT / "docs" / "draw40.json").read_text())
    add([r["repo"] for r in d["draw"]], "MOD-1 draw40")
    add([r["repo"] for r in json.loads((REPO_ROOT / "docs" / "sa3_outcome_marginals.json").read_text())], "SA3 46")
    for f in sorted((REPO_ROOT / "docs" / "laws_seating").glob("*.json")):
        s = json.loads(f.read_text()).get("seated") or []
        add([x["repo"] if isinstance(x, dict) else x for x in s], "LAWS seated")
    add(FIX_RADIUS, "fix radius 30")
    add(CGT, "CGT five")
    add(CGR, "CGR eight")
    add(TURN, "TURN 13")
    add(OTHER, "ACC / GitGalaxy")
    return seen


# --------------------------------------------------------------------------------------------- part A
def draw(census: Path, out: Path) -> None:
    seen = seen_names()
    cutoff = dt.datetime(TODAY.year - 5, TODAY.month, TODAY.day).timestamp()
    rows, by_lang = [], collections.defaultdict(list)
    for line in census.read_text().splitlines():
        f = line.split("\t")
        if len(f) < 6:
            continue
        rel, shallow, first, last, auth, exts = f[0], f[1], f[2], f[3], f[4], f[5]
        name = rel.rstrip("/").rsplit("/", 1)[-1]
        rec = {"repo": rel.removeprefix("./"), "name": name}
        ext = {k: int(v) for k, v in (x.split("=") for x in exts.split())}
        if shallow == "1":
            rec["why"] = "shallow clone"
        elif not first or float(first) > cutoff:
            rec["why"] = "under 5 years of first-parent history"
        elif int(auth or 0) < 20:
            rec["why"] = "under 20 author emails in 5 years"
        elif max(ext.values() or [0]) < 200:
            rec["why"] = "under 200 files in any panel language (raw extension count)"
        elif name.lower() in seen:
            rec["why"] = f"seen: {seen[name.lower()]}"
        else:
            units, excl = unit_files(POOL / rel)
            lang = max(units, key=units.get) if units else None
            rec.update(units=units, excluded=dict(excl), language=lang)
            if lang not in PANEL_ORDER:
                rec["why"] = f"main language {lang} is not a panel language"
            elif units[lang] < 200:
                rec["why"] = f"under 200 unit files of {lang} ({units[lang]})"
            else:
                rec["why"] = None
                by_lang[lang].append(rec["repo"])
        rows.append(rec)
    out.mkdir(parents=True, exist_ok=True)
    (out / "card_a_draw.json").write_text(json.dumps({"reference_date": str(TODAY), "pool": str(POOL),
                                                      "census": str(census), "rows": rows}, indent=1))
    reasons = collections.Counter((r["why"] or "qualifies").split(":")[0].split(" (")[0] for r in rows)
    lines = ["# CGF stage-1 card, part A: qualifying pool repositories per language", "",
             f"Reference date {TODAY}; pool `{POOL}`; census of {len(rows)} git checkouts (review 2's "
             "`pool_feasibility.tsv`). Outcome-free.", "", "| language | qualifying | repositories |", "|---|---|---|"]
    for lang in PANEL_ORDER:
        lines.append(f"| {lang} | {len(by_lang[lang])} | {', '.join(sorted(by_lang[lang]))} |")
    lines += ["", "| reason | repositories |", "|---|---|"] + [f"| {k} | {v} |" for k, v in reasons.most_common()]
    (out / "card_a_draw.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def summarize(out: Path) -> None:
    """Part B tables (tools/cgf_card_strata.py outputs) into one markdown card section. Outcome-free."""
    rows = []
    for f in sorted((out / "strata").glob("*.json")):
        if f.name.endswith("_samples.json"):
            continue
        rows.append(json.loads(f.read_text()))
    order = {lang: i for i, lang in enumerate(PANEL_ORDER)}
    rows.sort(key=lambda r: (order.get(r["language"], 99), r["repo"]))
    pct = lambda a, b: f"{100 * a / b:.1f}%" if b else "n/a"  # noqa: E731
    L = ["# CGF stage-1 card, part B: structure at HEAD (provisional kind prototype)", "",
         "Outcome-free. Kinds from the PROVISIONAL classifier in `tools/cgf_card_strata.py` (gitgalaxy#11136 is the "
         "real instrument). Edges: `fcall_data`, kind=call, cross-file, confident steps (`tools/laws_net.py:34`). "
         "A stratum = a callee function with >= 2 confident cross-file callers whose sites are all one kind; it is "
         "**informative** for a contrast when its callers hold both kinds.", "",
         "## Join and kinds", "",
         "| repo | lang | unit files | conf. cross-file edges | join rate (edges) | static | object | chained | inherited "
         "| test-file share of joined sites | merge share | bot merges |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        k = r["sites_in_confident_cross_file_edges_by_kind"]
        tot = sum(v for kk, v in k.items() if kk in ("static", "object", "chained", "inherited"))
        tk = sum(r["sites_from_test_files_in_confident_edges_by_kind"].values())
        b = r["bot"]
        L.append(f"| {r['repo']} | {r['language']} | {r['files_unit']} | {r['confident_cross_file_edges_name_level']} | "
                 f"{r['join_rate_on_edges']} | " + " | ".join(pct(k.get(x, 0), tot) for x in
                                                             ("static", "object", "chained", "inherited")) +
                 f" | {pct(tk, tk + sum(k.values()))} | {b['merge_share']} | {b['bot_merges_5y']} |")
    L += ["", "## Informative strata per contrast", "",
          "| repo | lang | strata (>= 2 single-kind callers) | object vs static | chained vs object | inherited vs object "
          "| object callers in a descendant class | mixed-kind pairs |", "|---|---|---|---|---|---|---|---|"]
    agg = collections.defaultdict(lambda: collections.Counter())
    for r in rows:
        st = r["strata"]
        n = st["object_vs_static"]["callees_with_2plus_single_kind_callers"]
        cells = [f"{st[c]['informative']} ({pct(st[c]['informative'], n)})" for c in
                 ("object_vs_static", "chained_vs_object", "inherited_vs_object")]
        L.append(f"| {r['repo']} | {r['language']} | {n} | " + " | ".join(cells) +
                 f" | {r['object_callers_in_descendant_class']} | {r['function_pairs_mixed_kind']} of {r['function_pairs']} |")
        if not r["repo"].startswith("dev-"):
            a = agg[r["language"]]
            a["strata"] += n
            for c in ("object_vs_static", "chained_vs_object", "inherited_vs_object"):
                a[c] += st[c]["informative"]
    L += ["", "## Fresh candidates pooled per language", "",
          "| lang | strata | object vs static | chained vs object | inherited vs object |", "|---|---|---|---|---|"]
    for lang, a in sorted(agg.items(), key=lambda kv: order.get(kv[0], 99)):
        L.append(f"| {lang} | {a['strata']} | " + " | ".join(f"{a[c]} ({pct(a[c], a['strata'])})" for c in
                 ("object_vs_static", "chained_vs_object", "inherited_vs_object")) + " |")
    L += ["", "## Resolution step by kind (single-kind function pairs, all part-B repos)", "",
          "| step | static | object | chained | inherited |", "|---|---|---|---|---|"]
    sk = collections.Counter()
    for r in rows:
        sk.update(r["step_by_kind"])
    for step in sorted({x.split("|")[0] for x in sk}):
        L.append(f"| {step} | " + " | ".join(str(sk.get(f"{step}|{k}", 0)) for k in
                                             ("static", "object", "chained", "inherited")) + " |")
    L += ["", "## Same directory and descent by kind (single-kind function pairs, all part-B repos)", "",
          "| kind | same directory | other directory | descendant | not descendant |", "|---|---|---|---|---|"]
    dk, ck = collections.Counter(), collections.Counter()
    for r in rows:
        dk.update(r["dir_by_kind"])
        ck.update(r["descent_by_kind"])
    for k in ("static", "object", "chained", "inherited"):
        L.append(f"| {k} | {dk.get('same_dir|' + k, 0)} | {dk.get('other_dir|' + k, 0)} | "
                 f"{ck.get('descendant|' + k, 0)} | {ck.get('not_descendant|' + k, 0)} |")
    (out / "card_b_strata.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("draw")
    d.add_argument("--census", type=Path, required=True)
    d.add_argument("--out", type=Path, required=True)
    sm = sub.add_parser("summarize")
    sm.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    if a.cmd == "draw":
        draw(a.census, a.out)
    elif a.cmd == "summarize":
        summarize(a.out)


if __name__ == "__main__":
    main()
