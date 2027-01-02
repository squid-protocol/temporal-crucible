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

UPSTREAM = {'ffmpeg': ('ffmpeg',),
 'freerdp': ('freerdp/freerdp',),
 'gpac': ('gpac/gpac',),
 'imagemagick': ('imagemagick/imagemagick',),
 'libpng': ('pnggroup/libpng', 'glennrp/libpng', 'libpng'),
 'libtiff': ('libtiff/libtiff',),
 'php-src': ('php/php-src',),
 'radare2': ('radareorg/radare2', 'radare/radare2'),
 'suricata': ('oisf/suricata',),
 'tcpdump': ('the-tcpdump-group/tcpdump',),
 'vim': ('vim/vim',)}
SRC = (".c", ".h", ".cc", ".cpp", ".hh", ".hpp")
# Tests, examples, docs and bundled third-party code. vim's src/version.c is stamped by every patch.
OUT = re.compile(
    '(^|/)(tests?|testsuite|testdata|testdir|unittests?|fuzz\\w*|oss-fuzz|examples?|samples?|docs?|contrib|third[-_]?party|3rdparty|vendor|subprojects|deps|shlr|extra_lib|libvterm|xdiff|oniguruma|libmagic|libsqlite|pcrelib|pcre2lib|libgd|libmbfl|libxmlrpc|libbcmath|lexbor|libbzip2|libzip/lib|sqlite3?/libsqlite)(/|$)|^src/version\\.c$', re.IGNORECASE)
RELEASE = re.compile('^\\W*(release|prepare|bump|version|changelog|import|merge|sync|update to|post release)\\b|\\breleased?\\b\\s*\\.?$|^\\S*\\s*v?\\d+(\\.\\d+)+\\S*$', re.IGNORECASE)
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
            m = re.search(r"^https?://((?:github|gitlab)\.[\w.]+/[\w.-]+/[\w.-]+?)(?:/-)?/commits?/([0-9a-f]{40})\b", r.get("url", ""))
            if m:
                got.append((m[1].lower(), m[2]))
        named.update(s for _, s in got)
        if ids and not d.get("withdrawn"):
            for url, s in got:
                cve[url][s] |= ids
    return cve, named


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for x in ("osv", "pool", "events", "out"):
        ap.add_argument("--" + x, required=True, type=Path)
    a = ap.parse_args()
    cve, named = advisories(a.osv)
    out = {}
    for r, ups in UPSTREAM.items():
        ids = collections.defaultdict(set)
        for url, x in cve.items():
            if url.endswith(ups):
                for s, c in x.items():
                    ids[s] |= c
        head = json.loads((a.events / f"{r}_xc2.json").read_text())["head"]
        log = subprocess.run(["git", "-C", str(a.pool / r), "-c", "core.quotepath=off", "log", "--no-merges", "--name-only",
                              "--format=%x01%H%x02%ct%x02%s%x02%B%x03", head], capture_output=True, text=True, errors="replace", check=True).stdout
        sec, worded, touch = [], set(), collections.defaultdict(list)
        for b in log.split("\x01")[1:]:
            h, fs = b.split("\x03", 1)
            s, ct, subj, body = h.split("\x02", 3)
            fs = [f for f in fs.split("\n") if f.endswith(SRC) and not OUT.search(f)]
            for f in fs:
                touch[f].append(int(ct))
            if SEC_WORD.search(body):
                worded.add(s)
            c = ids.get(s, set()) | set(re.findall(r"CVE-\d{4}-\d{4,}", subj))
            if c and 1 <= len(fs) <= 50 and not RELEASE.search(subj):
                sec.append({"sha": s, "sec": 1, "cluster": "|".join(sorted(c)), "ct": int(ct), "files": fs, "subject": subj})
        for x in touch.values():
            x.sort()
        sha = {e["sha"] for e in sec}
        halves = {half(e["ct"]) for e in sec}
        mid = sorted(e["ct"] for e in sec)[len(sec) // 2]
        other, more = [], []
        for e in json.loads((a.events / f"{r}_xc2.json").read_text())["events"]:
            fs = [f for f in e["c_files"] if not OUT.search(f)]
            if (e["class"] in ("other-fix", "regression", "extrinsic") and fs and e["sha"] not in sha and half(e["ct"]) in halves
                    and e["sha"] not in named and e["sha"] not in worded):
                (other if e["class"] == "other-fix" else more).append({"sha": e["sha"], "sec": 0, "cluster": e["sha"], "ct": e["ct"], "files": fs, "subject": e["subject"]})
        for e in sec + other + more:
            e["period"], e["half"] = int(e["ct"] > mid), half(e["ct"])
            # S7: commits to each file in the 365 days before the fix
            e["recent"] = [bisect.bisect_left(touch[f], e["ct"]) - bisect.bisect_left(touch[f], e["ct"] - 365 * 86400)
                           for f in e["files"]]
        out[r] = {"head": head, "halves": sorted(halves), "fixes": sec + other, "more": more}
        print(f"{r}: {len(sec)} security fixes, {len(other)} other fixes, {len(halves)} half-years")
    a.out.write_text(json.dumps(out))
    print("snapshots", sum(len(x["halves"]) for x in out.values()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
