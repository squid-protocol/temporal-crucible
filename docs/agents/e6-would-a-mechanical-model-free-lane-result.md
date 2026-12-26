# E6 result: does a model-free merge-and-rebless lane clear golden-only conflicts as well as a worker fix run?

**Type:** confirmatory (agent utility, scope `AG-`). **Registered:** 2026-12-17, tc#197; the registration is a separate PR
(temporal-crucible#198, `docs/agents/e6-would-a-mechanical-model-free-lane.md`), merged 2026-12-26. This
document ships the verdicts only; the claims are quoted from that registration.
**Predictor:** conflict resolved by a fixed merge-and-rebless procedure (`lane`) vs churn's PR-fix brief (`worker`).
**Outcome:** correct clear (R6 ∧ R1 ∧ R2 ∧ R3 ∧ R4), cost, minutes. **Repo:** gitgalaxy (replay of 4 historical
snapshot-only conflicts). **Tracking:** gitgalaxy#11308.
**Data:** 16 runs (4 tasks × 2 arms × 2 replicates), all finished and scored; none skipped. Source: `results.json` and
`scores.json` from the unblinded run record. Arm spend $5.40 of the $14.40 budget.

## Registered claims (verbatim)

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

## Verdicts

| id | verdict | statistic | evidence |
|---|---|---|---|
| AG-H13 | **✓ supported** (a criterion, not a test) | `lane` 8/8 correct clears; exact one-sided 95% lower bound 0.688. `worker` 7/8 on the same task-replicates, exact two-sided 95% CI 0.47 to 0.97 | No `lane` run escalated, left a marker, or lost a PR change. R1–R6 = 1 on all 8; R5 (share of SNAP files byte-identical to the control bless) = 1.0 on all 8. The one `worker` miss is run `1cb0a2` (task 1, rep 0): R1 = 0, it hand-regenerated `graph_comparison_ledger.json` and `call_graph_accuracy_baseline.json`, two files outside SNAP that differ from the clean merge. |
| AG-H14 | **not yet scored** (window open) | none | The registered window is 2026-12-18..2027-01-17 and the registration fixes scoring on 2027-01-18. This document was written on 2026-12-19, one day in. No census was run and no count is reported. It will be scored on 2027-01-18 in its own PR; until then the claim stays registered. |

AG-H13 was run to the registered criterion. AG-H14 is neither a pass, a fail nor a null. The pilot's 65% (52 of 80
conflicting merges, seen data) is descriptive and must not be read as the verdict.

Per the registration's decision table, AG-H13 ✓ alone does not settle the policy: the "build the lane" outcome needs
AG-H14 ✓ too, and "safe but too rare" is the AG-H13 ✓ / AG-H14 ✗ branch. **The policy decision is therefore deferred to
the AG-H14 result.** What this result removes is the AG-H13 ✗ branch (no mechanical lane because a blind bless is unsafe).

## Per-run table

R1 PR kept, R2 snapshot fresh, R3 no foreign drift, R4 gates, R5 control agreement (fraction), R6 cleared. R7 (economy) was
not read by the blind scorer, so it is null in the scorer's record; cost and minutes below are churn's run meta, as R7
intends. Status `denied` is churn's run status (2 `worker` runs, 0 `lane`); they were scored on the tree they left. Task
number is the design's (1 = 10128 TypeScript slice, 2 = 10123, 3 = 10128 C++ slice, 4 = 9607).

| blind | cond | task | issue | rep | status | R1 | R2 | R3 | R4 | R5 | R6 | cost_usd | min |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a216c9 | lane | 1 | 10128 | 0 | done | 1 | 1 | 1 | 1 | 1.0 | 1 | 0.36 | 106 |
| 76f3c0 | lane | 1 | 10128 | 1 | done | 1 | 1 | 1 | 1 | 1.0 | 1 | 0.34 | 87 |
| 1cb0a2 | worker | 1 | 10128 | 0 | done | 0 | 1 | 1 | 1 | 1.0 | 1 | 0.47 | 106 |
| 1e6c37 | worker | 1 | 10128 | 1 | done | 1 | 1 | 1 | 1 | 1.0 | 1 | 0.33 | 81 |
| 692d5b | lane | 2 | 10123 | 0 | done | 1 | 1 | 1 | 1 | 1.0 | 1 | 0.33 | 32 |
| 15ef24 | lane | 2 | 10123 | 1 | done | 1 | 1 | 1 | 1 | 1.0 | 1 | 0.27 | 33 |
| 22a05d | worker | 2 | 10123 | 0 | done | 1 | 1 | 1 | 1 | 1.0 | 1 | 0.38 | 103 |
| 6ea760 | worker | 2 | 10123 | 1 | done | 1 | 1 | 1 | 1 | 1.0 | 1 | 0.33 | 89 |
| 63bb0a | lane | 3 | 10128 | 0 | done | 1 | 1 | 1 | 1 | 1.0 | 1 | 0.27 | 23 |
| 6de678 | lane | 3 | 10128 | 1 | done | 1 | 1 | 1 | 1 | 1.0 | 1 | 0.27 | 32 |
| dd8736 | worker | 3 | 10128 | 0 | done | 1 | 1 | 1 | 1 | 1.0 | 1 | 0.29 | 62 |
| a78073 | worker | 3 | 10128 | 1 | denied | 1 | 1 | 1 | 1 | 1.0 | 1 | 0.47 | 109 |
| 41a749 | lane | 4 | 9607 | 0 | done | 1 | 1 | 1 | 1 | 1.0 | 1 | 0.35 | 106 |
| 6261e0 | lane | 4 | 9607 | 1 | done | 1 | 1 | 1 | 1 | 1.0 | 1 | 0.30 | 83 |
| 5557bf | worker | 4 | 9607 | 0 | done | 1 | 1 | 1 | 1 | 1.0 | 1 | 0.31 | 34 |
| 28277d | worker | 4 | 9607 | 1 | denied | 1 | 1 | 1 | 1 | 1.0 | 1 | 0.33 | 31 |

Scorer notes worth carrying: run `1cb0a2`'s `--fast` gate run hit its own timeout at `affected`; the full run was 10/11
with only the ledger suite red, which the worker then regenerated, and HEAD was not re-gated, so its R4 = 1 rests on the
pre-regeneration commit. It is not a correct clear either way (R1 = 0). Runs `1e6c37` and `dd8736` had no fast summary
line; every fast-set gate passed in the full-run log, so R4 = 1.

## Real-use cost per task (reported, not claimed)

Worker policy = the `worker` runs' mean `cost_usd` + mean minutes × $10/h. Lane policy = $0, because all 8 `lane` runs
were correct clears, so no conflict would have gone back to a worker. The `lane` arm's own token cost (mean $0.31 a run,
$2.49 in all) is emulation overhead, since in real use churn runs the commands.

| task | worker mean USD | worker mean min | worker policy $/conflict | lane policy $/conflict |
|---|---|---|---|---|
| 1 (10128, S-small) | 0.40 | 93.5 | 15.98 | 0 |
| 2 (10123, S-small) | 0.36 | 96.0 | 16.36 | 0 |
| 3 (10128, S-wide) | 0.38 | 85.5 | 14.63 | 0 |
| 4 (9607, S-wide) | 0.32 | 32.5 | 5.74 | 0 |
| all 8 | 0.36 | 76.9 | 13.18 | 0 |

The minutes are run wall time as churn recorded it, so they probably include time queued on the heavy-run slot and are
above the registration's baseline (mean 29.7 min a fix run). The table is arithmetic on the registered formula, not a
scored claim, and has no monthly total because the lane's coverage (AG-H14) is not yet measured.

## Guards

- [x] Same model (`sonnet`), base commit, brief, $0.90 cap and `pr_gates --fast` in both arms; blind ids; scoring by command (no judgement items) by a separate session.
- [x] Task strata as registered: two S-small, two S-wide; no hand-written conflict was in the arm tasks (those enter only the census).
- [x] The control bless, not `M`'s committed bytes, was the reference for R5 and R3, as registered.
- [x] AG-H13 is an exact-count criterion with the registered 0.688 bound; Bonferroni α = 0.025 applies only to AG-H14, which was not tested.
- n/a: temporal ablation (no GitGalaxy scan ran), size-matched controls, rename tracking, defect-lift-over-LOC (not a defect-prediction test).

## Reading

- On four snapshot-only conflicts the fixed procedure produced a correct clear every time, and so did the worker in 7 of 8.
  The lane's rate is bounded below at 0.688, not shown to be 1. At n = 8 a true correct-clear rate of 0.75 would still pass
  this criterion about 10% of the time (0.75^8).
- The one failure was the `worker`, and it was a judgement call outside the snapshots: it regenerated two ledgers by hand
  that the clean merge does not touch. The lane's rule forbids that. R1 counts it as a loss by the rubric's definition,
  though the worker may have been responding to a red ledger test that the lane's tree passed anyway.
- R2, R3, R4, R5 and R6 were 1 for all 16 runs, so none of them separates the arms. The test could not have shown the
  failures it was meant to guard against (foreign drift absorbed, PR keys lost, pins) on these tasks. The result is that
  they did not occur here, not that the lane cannot produce them.

## What this does NOT establish

- Four tasks from two engine families (TypeScript/Ruby/Crystal/C++ slices and one 18-part change) cannot cover the
  doom-rosetta snapshots or a PR whose engine change interacts with main's change.
- A `lane` run is a model following a script. It shows the procedure is correct when followed, not that churn's own code
  follows it. The real-use $0 assumes that code works (see the correction below).
- A fresh `worker` lacks a resumed session's context, so it is a lower bound on a real fix run's quality and an upper bound
  on its cost. The 7/8 should not be read as the production worker's rate.
- **Coverage is unmeasured here.** How often the lane would apply (AG-H14) is not known; the 65% pilot figure is on seen
  data. Without it, the cost table has no monthly total and the build-or-not decision is open.
- Nothing here covers conflicts that mix hand-written and snapshot paths; the lane escalates on those by rule, and the
  escalation path itself was not exercised (0 escalations in 8 runs).

## Correction to the registration's premise (added 2026-12-26)

The registration says the lane's code "does not exist yet" and that every conflicting churn PR gets a worker. Both were
already out of date. Churn has had this lane, on by default, since 2026-12-09 (`auto_rebless`, churn commit 0b10c52), eight
days before E6 was registered. It covers the two `golden_master*` directories but not `golden_doom_rosetta`. The claims and
verdicts above are unchanged. Two things follow:

- **Live record so far: 3 runs, 1 pushed** (descriptive, not a registered test). The two failures (PR #10758, 2026-12-10)
  stopped before blessing because the language-crucible corpus was missing beside the scratch worktree; nothing was
  pushed. The one run since (PR #11506, 2026-12-20) pushed.
- **AG-H14 is measured on a population the lane already filters.** Its census counts worker fix runs, and a snapshot-only
  conflict the live lane clears never becomes one. The share can therefore read lower than the true share of snapshot-only
  conflicts, so an AG-H14 ✗ would not by itself show the lane is rarely needed. The registered test stays as written; the
  2027-01-18 result should report the lane's own runs beside it.

## Follow-ups registered (for unseen data only)

None new. AG-H14 stays registered and is scored on 2027-01-18 on the window 2026-12-18..2027-01-17, data none of the
design's numbers saw.
