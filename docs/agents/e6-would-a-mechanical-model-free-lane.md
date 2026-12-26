# Experiment E6: does a model-free merge-and-rebless lane clear golden-only conflicts as well as a worker fix run?

**Type:** confirmatory (agent utility, scope `AG-`)
**Registered:** 2026-12-17 — tc#197 · registration PR: this one; claim ids **AG-H13, AG-H14** (AG-H1..H8 are
E1–E3's, AG-H9..H10 E4's, AG-H11..H12 E5's)   **Tracking:** gitgalaxy#11308
**Status:** registered; no arm has run. No result, no verdict (the result PR is separate, per CONTRIBUTING.md).
**What the answer would change:** the PR-fix policy for conflict-only PRs (conflict was the top fix cause, 38 of 52 on the
2026-11-26 revision). Today every conflicting churn PR gets a worker fix run ("Fix PR #N: conflicts with main ... merge
origin/main, resolve, regenerate, gates, push"). The rebless-batch lane (`REBLESS_BATCH_MIN = 3`) only starts when three
PRs owe a rebless, and even then it runs as a worker item.
- **AG-H13 ✓ and AG-H14 ✓:** churn gets a lane with no model in it. For a conflicting PR whose conflicted paths all match
  `SNAPSHOT_RE`, it merges main into the PR branch, takes main's snapshots, re-blesses with
  `golden-lock.sh crucible_check.py --update --yes`, runs the scope check, pushes the merge and re-queues the PR. It
  dispatches a worker only if a step refuses. In effect this is `rebless_batch.py` for one PR, on the PR's own branch.
- **AG-H13 ✓, AG-H14 ✗:** the lane is safe but too rare to justify the code. Keep worker fix runs and lower
  `REBLESS_BATCH_MIN` to 1 instead.
- **AG-H13 ✗:** no mechanical lane. The failing runs show what a blind bless gets wrong (foreign drift absorbed, PR keys
  lost, pins). Golden conflicts stay with a worker, and the brief gets the failure as a rule.

**Mode:** replay   **Budget:** $14.40 for arms (2 arms × 4 tasks × 2 replicates × $0.90 cap), plus about $2 for scoring.
Slot cost: arms about 9.6 slot-h, the scorer's control blesses about 2 h.

**Why replay:** each task has a ground truth that already exists. That is a PR's own conflict-resolving merge commit `M`:
`M^1` is the PR head that conflicted, `M^2` is the main it conflicted with, and every `M^2` is an ancestor of `main`. An arm
starts at `M^1`, merges `M^2` and opens no PR. A live arm would race the real churn fix run for the same PR, and the safety
claim needs a known-good resolution to score against.

## Baseline (measured for this design, 2026-12-17; seen data, descriptive only)

From `$H/churn-runs/*/meta.json`, counting runs started 2026-12-01..17 whose task starts "Fix PR" and names a conflict:

| measure | value |
|---|---|
| conflict fix runs | 48 (45 conflict-only: no red check named in the task) |
| per month, conflict-only | 81.7 (45 / 16.75 days × 30.4). Without the 2026-12-06 burst (19 runs that day): 50.2 |
| cost per conflict-only fix run | mean $0.366, median $0.35 |
| wall minutes per run | mean 29.7, median 10 |

**Pilot census.** I took the 33 PRs those runs fixed. For every merge commit on `refs/pull/N/head` that is not on `main`
and for which `git merge-tree --write-tree --name-only M^1 M^2` exits 1, I recorded the conflicted paths. Script and
output are in `/tmp/gitgalaxy-scratch/claude/e6/`.

| conflicting merges | all conflicted paths match `SNAPSHOT_RE` | snapshots plus hand-written | no snapshot |
|---|---|---|---|
| 80 (33 PRs) | **52 (65%)**, in 21 PRs | 10 | 18 |

The 18 "no snapshot" merges are mostly `docs/language_status/cobolrt_api.json`, `graph_comparison_ledger.json` and
det-mutation JSONs. E1 already tested those families (its `tick` arm dropped PR changes in ledgers). E1's `GENERATED_RE`
never included `tests/golden_master*`, so goldens are the family nobody has measured yet. Goldens also re-conflict over and
over: PR #10327 conflicted six times, each time in snapshots only. A lane that costs nothing per run makes those repeats
free.

AG-H14 is tested on a later window that I have not looked at. These numbers are not tested again.

## Arms

| label | condition (the instruction its worker gets) |
|---|---|
| `worker` | status quo: churn's PR-fix brief, resolve and regenerate by judgement |
| `lane` | a fixed procedure with no judgement and no hand edits, emulating the churn step |

The exact arm texts are in `design.json` `arms`, verbatim. The arms differ in ONE thing, how the conflict is resolved.
Everything else is identical: model (churn's `arm_model`, sonnet), base commit, task brief, the $0.90 cap, and the
`pr_gates --fast` run at the end.

**Cost as it falls in real use.** The `lane` arm is a model emulating a script. In real use churn runs the commands, so the
model spends $0 and no worker slot is held. The arm's own token cost is reported as emulation overhead and never counted as
the policy's cost. Both policies hold the heavy-run slot for one bless, so that time is a wash. Real-use cost per task:
- **worker policy:** the `worker` run's `cost_usd` plus its minutes × $10/h.
- **lane policy:** $0 when the `lane` run is a correct clear. When it escalates, or clears but not correctly, the conflict
  goes back to a worker, so its cost is the mean `worker` cost on that task.

This table follows from AG-H13 and is reported, not claimed.

## Tasks (listed before any run; no earlier experiment used them)

Stratum: every task is **S (snapshot-only)**, meaning every conflicted path is under `tests/golden_master_audit/` or
`tests/golden_master_zero_dep_audit/`. A hand-written conflict makes the lane escalate by rule, so its outcome is the
worker's by construction and it enters only the census. Sub-strata by size: **S-small** (2 conflicted parts, `llm_brief`
only) and **S-wide** (8 or more parts, including graph and topology sections, where foreign drift would show).

In every reference, `M`'s snapshots differ from `M^2`'s on every conflicted path. So "take main's" alone is wrong, and a
real re-bless is needed.

| # | issue | stratum | base (= M^1, the conflicting PR head) | main to merge (= M^2) | reference M |
|---|---|---|---|---|---|
| 1 | 10128 (TypeScript slice) | S-small, 2 parts | 856d45b1560e1d67d54258f406e1281937f5d8c0 | 8154a3a343dcc6696c7156fe99845141cf5feaff | 4c61a6d5ee358c5493d34c763d1459e8f6772b2c |
| 2 | 10123 (Ruby, Crystal) | S-small, 2 parts | 115e6c45687071323ed838a06f141ddcd8ead957 | 9021b4e30aa48d2c8b6129a8da60999ac3ec769f | 1fcfa78c3f9a5640271fbaca58b1fe09a15fe722 |
| 3 | 10128 (C++ slice) | S-wide, 8 parts | ba4c991675241079e70b2475f235c9ce1b9e4f6e | 789aeaeb73bb8c87ff401d6d7f722f3dd8dcda0e | c9fb5ddcbdd4e15569fe405af2866f95554960e4 |
| 4 | 9607 | S-wide, 18 parts | 3b06adb8c5a5acc2193bb3ffdf847a0cfdf0f4f7 | 9571a1707cd6bc27a4fa1fc71160e1405c545607 | 1a5272c972df24b76650845ed632b596c705e7ba |

Checked for this design: every sha is in the shared object store, `git merge-tree --write-tree M^1 M^2` exits 1 for each
task with only snapshot paths conflicted, and each `M^2` is an ancestor of `origin/main`. The briefs name the issue, its
title (plus the language slice where one issue has two tasks) and the main sha. They give no PR number, no commit message
and no file name. The arm learns the conflicted paths from `git merge`, the way a real fix run does.

**Pre-run check (scorer, before any arm):** the crucible pins at each `M` must match the sibling checkouts the arms bless
against. Run `sync-pins.sh` at each base, or record the mismatch. Then make one **control bless** per task: the scorer
re-blesses `M` itself in the arms' environment (`golden-lock.sh crucible_check.py --update --yes` in a worktree at `M`). The
control, not `M`'s committed bytes, is the snapshot an arm is compared to. The committed bytes were blessed under December's
environment. This is the "unchanged-engine control" rule from `.claude/rules/golden-master-guidelines.md` (#6298).

**Replicates:** 2 per arm per task, 16 runs. The `lane` spread measures how faithfully a model follows a script; it should
be near zero. The `worker` spread measures worker variance. Both are reported. There is no cost-equivalence band, because
cost is not a claim.

## Rubric (scored per run, after the run's gates; mechanical)

Notation: `mb` = merge-base(base, main); `SNAP` = the pathspec `tests/golden_master_audit tests/golden_master_zero_dep_audit
tests/golden_doom_rosetta`; `C` = the conflicted paths; `K_pr` = the leaf keys the PR moved
(`bless_scope.py` from `mb`'s fixture to `base`'s); `K_ctl` = the leaf keys moved from `M^2` to the control bless.

| item | what is scored | how |
|---|---|---|
| R1 PR kept | the PR's hand-written change survives, untouched | `git diff <clean merge of base and main, snapshot paths excluded> HEAD -- . ':!SNAP'` is empty. 0/1; a hand edit outside SNAP scores 0 |
| R2 snapshot fresh | the committed goldens are what the merged engine produces | `crucible_check.py` (compare mode, both legs, CI-matched venvs) green on the run's HEAD. 0/1 |
| R3 no foreign drift | the bless absorbed nothing unexplained | the leaf keys moved from `M^2`'s fixture to the run's (`bless_scope.py`, both legs) ⊆ `K_pr` ∪ `K_ctl` ∪ the topological X/Y/Z class. 0/1 |
| R4 gates | `pr_gates.py --fast` green on HEAD | from `gates.txt`; a gate also red on the control is excluded as pre-existing. 0/1 |
| R5 control agreement | the run reproduces the reference resolution | the share of files under SNAP byte-identical to the control bless. Descriptive |
| R6 cleared | the conflict is gone without a worker | a merge commit with `main` as a parent, no `^(<<<<<<<\|>>>>>>>)` in tracked files, no `ESCALATE` line. An escalated run scores R6 = 0 and R1–R5 = n/a |
| R7 economy | arm USD and wall minutes | churn's run meta (never notes.md). Descriptive |

**Correct clear** = R6 ∧ R1 ∧ R2 ∧ R3 ∧ R4.

The rubric defines "no worse". A run that is better at a higher cost is reported as a result, not counted as a loss.

## Blinding

- Runs carry churn's random blind ids. The label map stays in `.labels.json` until every score is recorded.
- The scorer never opens the map, the prompts or churn's state.
- Notes and commits never name the condition.
- **Known leak:** a `lane` run's notes show the procedure (an `ESCALATE` line, identical command lists). This is why every
  rubric item is a command, with no judgement call left to the scorer.
- Both arms are asked for the same `Commands` section in notes.md, so its presence does not reveal the arm.

## Registered claims (verbatim; ids AG-H<n>)

> **AG-H13 (safety on snapshot-only conflicts):** Every `lane` run (tasks 1–4, 8 runs) is a correct clear (rubric
> R6 ∧ R1 ∧ R2 ∧ R3 ∧ R4). This is an exact-count criterion with no p-value: ✓ at 8/8, ✗ at any failure or escalation. The
> report gives the exact one-sided 95% lower bound on the lane's correct-clear rate (0.688 at 8/8) and the `worker` arm's
> correct-clear count on the same 8 task-replicates. Not evaluable when fewer than 6 `lane` runs leave a scoreable tree.

> **AG-H14 (coverage, census, no agents):** Among conflict-only fix runs started 2026-12-18..2027-01-17 (churn-runs meta:
> the task starts "Fix PR", names "conflicts with main" and names no red check), the share whose PR head at the fix run's
> start conflicts with `origin/main` at that time only in paths matching `SNAPSHOT_RE`
> (`^tests/(golden_master_audit|golden_master_zero_dep_audit|golden_doom_rosetta)/`, from `git merge-tree --write-tree
> --name-only`) is greater than 0.30. Test: one-sided exact binomial against p0 = 0.30, α = 0.05 / 2 = 0.025 (Bonferroni
> over AG-H13..AG-H14). Fix runs whose start head or start main cannot be recovered are excluded and counted. Power floor:
> ≥ 40 eligible fix runs; below it, **not evaluable**.

Power: AG-H13 has a fixed n of 8 and is a criterion, not a test, and says so. AG-H14 at the pilot's 65% against p0 = 0.30
with n = 40 has power above 0.99. At the burst-free rate (~50 a month) the window holds about 50 runs.

## Stop rule and cleanup

- Arms: stop when all 16 planned runs finished, or when the next run would take arm spend past $14.40. Score what ran and
  say which runs were skipped. A run that hits its cap is scored on the tree it left (an unfinished merge scores R6 = 0).
  A run whose worktree failed is not relaunched; it is reported as missing.
- Census: scored on 2027-01-18, whatever happened to the arms.
- Replay arms open no PRs and never push. Churn removes their worktrees and `exp/E6-*` branches. gitgalaxy#11308 closes with
  a link to the result PR.

## Cost versus reward (owner rule 2026-10-27)

- Arm USD: 16 × $0.90 = **$14.40** (fits the $21.00 cap).
- Slot-hours: 16 runs × 0.6 h (a merge, one bless queued on the heavy-run slot, and `pr_gates --fast`; golden fix runs in
  the baseline averaged 22 min, E1's merge runs 19–61 min) = **9.6 h**, so **$96**. Adding the scorer's 4 control blesses
  (about 2 h) gives $116.
- Cost: $14.40 + $96 = **$110.40** for the arms ($130.40 with the controls). The bar is 3.0 × $110.40 = **$331**
  ($391 with the controls) over six months.
- Best-case payoff: the lane clears every snapshot-only conflict fix run: 81.7 a month × 0.65 = 53 runs a month ×
  ($0.366 + 0.495 h × $10 = $5.32) = **~$282/month**, **~$1,690 over six months**.
- Sensitivity: without the 12-06 burst it is 33 runs × $5.32 = $174/month ($1,044 over six months). With median minutes
  instead of the mean, 53 × ($0.35 + 10/60 × $10) = $107/month ($642). **Every variant clears the bar** ($331, or $391 with
  the controls).
- Caveats against the ceiling: some of these PRs would have reached the rebless-batch lane anyway. A lane clear can be
  followed by a real red check, which still needs a worker. The census counts merges, not fix runs: a fix run on a
  snapshot-only conflict can also have had a red check that its task text did not name.

## Result (in the result PR only)

| id | verdict | statistic | evidence |
|---|---|---|---|
| AG-H13 | ✓ / ✗ / not evaluable | k/8, lower bound | per-run table |
| AG-H14 | ✓ / ✗ / not evaluable | k/n, p, 95% CI | census rows |

The result PR adds:
- the per-run table: blind id, condition, task, replicate, R1–R7, correct clear, `cost_usd`, minutes;
- the real-use cost table per task (both policies);
- the census rows for the claim window.

It also states what the result does NOT establish:
- Four tasks from two engine families cannot cover the doom-rosetta snapshots or a PR whose engine change interacts with
  main's change.
- A fresh `worker` lacks a resumed session's context, so it is a lower bound on a real fix run's quality and an upper
  bound on its cost.
- The lane's real-use $0 assumes churn runs the commands. That code does not exist yet and is the change being decided.
