#!/usr/bin/env python3
# ==============================================================================
# temporal-crucible
# Copyright (c) 2026 Joe Esquibel
"""HUBSEC (docs/hubsec_hypotheses.md): the fix units. Reads git history and advisories only, never a call network.

    python3 tools/hubsec_units.py --osv <osv dump>/GIT.zip --pool <clones> --events <dir of *_xc2.json> --out units.json

The comparison fixes come from tools/xc_harvest.py (--exts .c,.h,.cc,.cpp,.hh,.hpp) and then tools/fixlike_v2.py.
"""
from __future__ import annotations

import argparse
import bisect
import collections
import json
import re
import subprocess
import time
import zipfile
from pathlib import Path
from urllib.parse import unquote

UPSTREAM = {'ffmpeg': ('ffmpeg',),
 'freerdp': ('freerdp/freerdp',),
 'gpac': ('gpac/gpac',),
 'imagemagick': ('imagemagick/imagemagick',),
 'libpng': ('pnggroup/libpng', 'glennrp/libpng', 'libpng'),
 'libtiff': ('libtiff/libtiff',),
 'php-src': ('php/php-src', 'php-src'),
 'radare2': ('radareorg/radare2', 'radare/radare2'),
 'suricata': ('oisf/suricata',),
 'tcpdump': ('the-tcpdump-group/tcpdump',),
 'vim': ('vim/vim',)}
SRC = (".c", ".h", ".cc", ".cpp", ".hh", ".hpp")
# Tests, examples, docs and bundled third-party code. vim's src/version.c is stamped by every patch.
OUT = re.compile(
    '(^|/)(tests?|testsuite|testdata|testdir|unittests?|fuzz\\w*|oss-fuzz|examples?|samples?|docs?|contrib|third[-_]?party|3rdparty|vendor|subprojects|deps|shlr|extra_lib|libvterm|xdiff|oniguruma|libmagic|libsqlite|pcrelib|pcre2lib|libgd|libmbfl|libxmlrpc|libbcmath|lexbor|libbzip2|libzip/lib|sqlite3?/libsqlite|date/lib|zip/lib|quickjs)(/|$)|^src/version\\.c$', re.IGNORECASE)
RELEASE = re.compile('^\\W*(\\[\\w+\\]\\s*)?(preparing|imported)\\b|^GPAC Release\\b|^Update ABI version\\b|^\\W*(release|prepare|bump|version|changelog|import|merge|sync|update to|post release)\\b|\\breleased?\\b\\s*\\.?$|^\\S*\\s*v?\\d+(\\.\\d+)+\\S*$', re.IGNORECASE)
SEC_WORD = re.compile('CVE-|GHSA-|oss-?fuzz|clusterfuzz|\\bsecurity\\b|\\bvulnerab|OSV-', re.IGNORECASE)
# Component of a file, from its path alone. Headers first, then the first match, else "core".
COMPONENT = {'ffmpeg': [('plugin', '^lib(avcodec|avformat|avfilter|avdevice)/'),
            ('frontend', '^(fftools|tools|compat|ff\\w+(_\\w+)?\\.c|cmdutils)')],
 'freerdp': [('plugin', '^channels/'), ('frontend', '^(client|server|uwac|rdtk|X11|cunit)/')],
 'gpac': [('plugin', '^(modules|src/filters)/'), ('frontend', '^(applications|share|extra)/')],
 'imagemagick': [('plugin', '^(coders|filters)/'),
                 ('frontend', '^(utilities|Magick\\+\\+|MagickWand|www|api_examples)/')],
 'libpng': [('plugin', '^(arm|intel|mips|powerpc|loongarch|riscv)/')],
 'libtiff': [('frontend', '^(tools|port)/')],
 'php-src': [('plugin', '^ext/'), ('frontend', '^(sapi|win32|netware)/')],
 'radare2': [('plugin', '^libr/(\\w+/p|\\w+/arch|bin/format)/'), ('frontend', '^(binr|sys)/')],
 'suricata': [('plugin', '^(src/(detect|app-layer|decode|output|source|runmode)-|plugins/)')],
 'tcpdump': [('plugin', '^print-')],
 'vim': [('frontend', '^src/(gui|os_|if_|xxd|GvimExt|tee|dosinst|uninst|iscygpty|winclip|xpm)')]}


def component(repo, path):
    if path.endswith((".h", ".hh", ".hpp")):
        return "header"
    return next((c for c, x in COMPONENT[repo] if re.search(x, path)), "core")


def half(ct):
    t = time.gmtime(ct)
    return f"{t[0]}H{1 + (t[1] > 6)}"


def commit_link(url):
    """(repository url, commit) from a GitHub, GitLab or gitweb commit link; the commit may be abbreviated."""
    url = unquote(url)
    m = re.search(r"^https?://((?:github|gitlab)\.[\w.]+/[\w.-]+/[\w.-]+?)(?:/-)?/(?:pull/\d+/)?commits?/([0-9a-f]{7,40})\b", url)
    if m:
        return m[1].lower(), m[2]
    m = re.search(r"^https?://git\.(?:php\.net|videolan\.org|ffmpeg\.org)/.*?\b(php-src|ffmpeg)\b.*?[?;&]h=([0-9a-f]{7,40})\b", url, re.IGNORECASE)
    return (m[1].lower(), m[2]) if m else None


def snapshot(pool, repo, head, half_year):
    """Last first-parent commit before the half-year starts."""
    start = f"{half_year[:4]}-{'01' if half_year.endswith('H1') else '07'}-01T00:00:00Z"
    return git(pool / repo, "rev-list", "-1", "--first-parent", f"--before={start}", head).strip()


def git(repo, *a, **k):
    return subprocess.run(["git", "-C", str(repo), "-c", "core.quotepath=off", *a], capture_output=True, text=True,
                          errors="replace", check=True, **k).stdout


def patch_ids(repo, shas):
    """{commit: patch id} over the source files of each commit."""
    diff = subprocess.run(["git", "-C", str(repo), "diff-tree", "-p", "--stdin", "--", *("*" + x for x in SRC)],
                          input="\n".join(shas).encode() + b"\n", capture_output=True, check=True).stdout
    out = subprocess.run(["git", "patch-id", "--stable"], input=diff, capture_output=True, check=True).stdout.decode()
    return {c: p for p, c in (x.split() for x in out.splitlines())}


def advisories(dump):
    """{repository url: {fixing commit: CVE ids}}, and every commit any advisory of any kind names as fixed."""
    cve, named = collections.defaultdict(lambda: collections.defaultdict(set)), set()
    z = zipfile.ZipFile(dump)
    for n in z.namelist():
        d = json.loads(z.read(n))
        ids = {x for x in [d["id"], *d.get("aliases", [])] if x.startswith("CVE-")}
        got = []
        for a in d.get("affected", []):
            for g in a.get("ranges", []):
                if g.get("type") == "GIT":
                    url = re.sub(r"^\w+://|\.git$|/$", "", g.get("repo", "").lower())
                    got += [(url, e["fixed"]) for e in g["events"] if re.fullmatch("[0-9a-f]{40}", e.get("fixed", ""))]
        for r in d.get("references", []):
            got += [x for x in [commit_link(r.get("url", ""))] if x]
        named.update(s for _, s in got)
        if ids and not d.get("withdrawn"):
            for url, s in got:
                cve[url][s] |= ids
    return cve, named


def once(fixes, pid):
    seen, out = set(), []
    for e in sorted(fixes, key=lambda e: (e["ct"], e["sha"])):
        k = pid.get(e["sha"], e["sha"])
        if k not in seen:
            seen.add(k)
            out.append(e)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for x in ("osv", "pool", "events", "out"):
        ap.add_argument("--" + x, required=True, type=Path)
    a = ap.parse_args()
    cve, named = advisories(a.osv)
    out = {}
    for r, ups in UPSTREAM.items():
        head = json.loads((a.events / f"{r}_xc2.json").read_text())["head"]
        log = git(a.pool / r, "log", "--no-merges", "--name-only", "--format=%x01%H%x02%ct%x02%s%x02%B%x03", head)
        full = collections.defaultdict(list)  # abbreviated commit ids are resolved inside this clone only
        for b in log.split("\x01")[1:]:
            full[b[:7]].append(b[:40])
        resolve = lambda s: [x for x in full.get(s[:7], []) if x.startswith(s)]
        ids = collections.defaultdict(set)
        for url, x in cve.items():
            if url.endswith(ups):
                for s, c in x.items():
                    if len(hit := resolve(s)) == 1:
                        ids[hit[0]] |= c
        here = {h for s in named for h in resolve(s)}
        sec, worded, touch = [], set(), collections.defaultdict(list)
        for b in log.split("\x01")[1:]:
            h, fs = b.split("\x03", 1)
            s, ct, subj, body = h.split("\x02", 3)
            raw = [f for f in fs.split("\n") if f.endswith(SRC)]
            fs = [f for f in raw if not OUT.search(f)]
            for f in fs:
                touch[f].append(int(ct))
            if SEC_WORD.search(body):
                worded.add(s)
            c = ids.get(s, set()) | set(re.findall(r"CVE-\d{4}-\d{4,}", subj))
            if c and fs and len(raw) <= 50 and not RELEASE.search(subj):
                sec.append({"sha": s, "sec": 1, "cluster": "|".join(sorted(c)), "ct": int(ct), "files": fs, "subject": subj})
        for x in touch.values():
            x.sort()
        # Patches carried to several branches count once (the earliest), and never in both classes.
        old = {h: set(git(a.pool / r, "rev-list", snapshot(a.pool, r, head, h)).split()) for h in {half(e["ct"]) for e in sec}}
        cand = [e for e in json.loads((a.events / f"{r}_xc2.json").read_text())["events"] if half(e["ct"]) in old]
        pid = patch_ids(a.pool / r, [e["sha"] for e in sec + cand])
        before = len(sec)
        sec = [e for e in once(sec, pid) if e["sha"] not in old[half(e["ct"])]]
        dup = before - len(sec)
        sha = {e["sha"] for e in sec}
        twins = {pid.get(e["sha"], e["sha"]) for e in sec} | {(e["subject"], tuple(sorted(e["files"]))) for e in sec}
        halves = {half(e["ct"]) for e in sec}
        mid = sorted(e["ct"] for e in sec)[len(sec) // 2]
        other, more = [], []
        for e in once(cand, pid):
            fs = [f for f in e["c_files"] if not OUT.search(f)]
            if (e["class"] in ("other-fix", "regression", "extrinsic") and fs and e["sha"] not in sha and half(e["ct"]) in halves
                    and e["sha"] not in here and e["sha"] not in old[half(e["ct"])]
                    and not {pid.get(e["sha"], e["sha"]), (e["subject"], tuple(sorted(fs)))} & twins and e["sha"] not in worded):
                (other if e["class"] == "other-fix" else more).append({"sha": e["sha"], "sec": 0, "cluster": e["sha"], "ct": e["ct"], "files": fs, "subject": e["subject"]})
        for e in sec + other + more:
            e["period"], e["half"] = int(e["ct"] > mid), half(e["ct"])
            # S7: commits to each file in the 365 days before the fix
            e["recent"] = [bisect.bisect_left(touch[f], e["ct"]) - bisect.bisect_left(touch[f], e["ct"] - 365 * 86400)
                           for f in e["files"]]
        out[r] = {"head": head, "halves": sorted(halves), "fixes": sec + other, "more": more}
        print(f"{r}: {len(sec)} security fixes, {len(other)} other fixes, {len(halves)} half-years (CVE copies or misdated dropped: {dup})")
    a.out.write_text(json.dumps(out))
    print("snapshots", sum(len(x["halves"]) for x in out.values()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
