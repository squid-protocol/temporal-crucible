#!/bin/bash
# Structure-only feasibility census of the pool: no outcomes, no predictors. Read-only git, no lazy fetch, no gc.
export GIT_NO_LAZY_FETCH=1 GIT_OPTIONAL_LOCKS=0
out="$(cd "$(dirname "$0")" && pwd)/pool_feasibility.tsv"
: > "$out"
cd "${POOL:-/nvme-data/gitgalaxy-data}"
find . -maxdepth 5 -name .git -prune 2>/dev/null | while read g; do
  r=$(dirname "$g")
  shallow=0; [ -f "$g/shallow" ] && shallow=1
  exts=$(timeout 30 git -C "$r" -c gc.auto=0 ls-files 2>/dev/null | awk -F. 'NF>1{e=tolower($NF); c[e]++} END{printf "java=%d py=%d ts=%d tsx=%d go=%d cs=%d rs=%d kt=%d cc=%d cpp=%d php=%d", c["java"],c["py"],c["ts"],c["tsx"],c["go"],c["cs"],c["rs"],c["kt"],c["cc"]+c["cxx"],c["cpp"],c["php"]}')
  first=$(timeout 60 git -C "$r" -c gc.auto=0 log --first-parent --reverse --format=%at 2>/dev/null | head -1)
  last=$(timeout 20 git -C "$r" -c gc.auto=0 log -1 --format=%at 2>/dev/null)
  auth=$(timeout 60 git -C "$r" -c gc.auto=0 log --since="5 years ago" --format=%ae 2>/dev/null | sort -u | wc -l)
  printf "%s\t%s\t%s\t%s\t%s\t%s\n" "$r" "$shallow" "$first" "$last" "$auth" "$exts" >> "$out"
done
echo done
