# Experiment E2: Does running the area's CI repro line before the first push cut the send-back rate of a case or harness PR?

**Type:** confirmatory (agent utility, scope `AG-`)
**Registered:** 2026-11-30 — tc#190 · registration PR: this one   **Tracking:** gitgalaxy#9179
**Status:** registered; no arm has run. No result, no verdict (the result PR is separate, per CONTRIBUTING.md).
**What the answer would change:** the pre-push section of `.claude/agents/gitgalaxy-pr-worker.md`. Today the rule is
"gates before push: `pr_gates.py --fast` and `--ratchets` only". A red `crucible` / `det` check gets its repro run only
afterwards, in a send-back.
- AG-H5 ✓ and AG-H6 ✓: add per-area mandatory pre-push repros, selected by the same planners CI uses.
- AG-H5 ✓ and AG-H6 ✗: the repro does catch the failures but costs more than the send-backs it saves. Keep "gates only"
  as the blanket rule, and queue a narrower follow-up that runs the repro only for PR classes with a high send-back rate.
- AG-H5 ✗ (a null with the floor met): keep "gates only". A send-back is cheaper than a mandatory repro.
- Not evaluable: change nothing, and say so. The per-run cost numbers are still reported, as a measured estimate.

**Mode:** replay   **Budget:** $20.40 for arms (2 arms × 3 tasks × 2 replicates × $1.70). Scoring is done by the scorer
session on the box, outside the arm caps (one area-check pass per run, about 3.6 box-hours, see Cost and value).

## Why replay

A replay is enough here. Each task is a case or harness PR that really went red on its first push, on the area check
in question, and was later merged. The merged fix is the ground truth. Its first parent is where the original worker
started. The question is whether the tree the worker would push at the end trips the area check. The scorer can run
that check on the arm's final tree, so no live PR, CI run or send-back is needed. Going live would spend runner slots
on PRs nobody merges.

## Prior work

Closest results are the programme's own agent experiments: E1 (`e1-does-a-mechanical-merge-of-origin-result.md`, a
different question: tick-side merge of conflicts) and the gitgalaxy#4479 self-scan A/B (cost only, quality unmeasured).
Neither tests a pre-push check. No external literature was searched for this registration, so the claim is stated as
new for this repo (extends; nothing known to replicate or contradict).

## Arms

| label | condition (the instruction its worker gets) |
|---|---|
| `gates` | the current rule: run `pr_gates.py --fast` and `--ratchets` (via `heavy-run.sh`) on the final tree, fix what fails, and run no other CI check locally |
| `repro` | the same gates, then the area repro lines CI's planners select for the diff (det sweep, cics_crucible pytest + `--ci`, the selected full-suite tests), fixing what fails |

The full arm instructions are in `design.json`. Arms differ in ONE thing: whether the area repros run before the final
commit. Everything else is identical: model (the worker default, sonnet), base commit, task brief, the $1.70 cap, and
both arms keep a `notes.md` with every check command, its result and seconds. The `repro` arm's selection follows CI's
own planners (`det_sweep_plan.py`, the `cics-crucible.yml` path list, `suite_select_plan.py`). That way it is the rule
we would actually ship, not "run everything".

Costs are counted as they would fall in real use. The CICS crucible checkout, the GnuCOBOL image and the JDK are
already present on the box, as they are for a real worker. Their setup is not charged to either arm.

## Tasks (listed before any run; none used by E1 or the #4479 A/B)

All three are real churn PRs from 2026-11-03..11-20. ci_digest marked each one's first-push head red with `(real)` on
the area named in its stratum, each needed at least one send-back run, and each merged. One task per area. The
question's "crucible 5, shard 5, det 2" are the three areas.

| # | issue | stratum (the area that went red at first push) | base (the fix's first parent) | reference (the merged fix) |
|---|---|---|---|---|
| 1 | #7589 (HCCWRP item) | crucible: `crucible (real)` + `measure (shard 2/2) (real)`; 2 send-backs | `8adb9942d14cb231b05e5b2709664dee1dab652c` | `eea5a5f8d9a94090b98ac6cd62fe57647dcd2379` |
| 2 | #8243 | det: `det (real)`, proof_sweep repro; 1 send-back | `3f1e89c96d520f3323a49a5d5fd05e6dd5a64772` | `a6726f5a42b974bb5fab2ac294889332059fd731` |
| 3 | #8488 (sidecar slice) | shard: `full-suite shard 1/2 (real)`, equivalence e2e tests, det repro; 4 send-backs | `b345498404cbf44e548e58f23b8ae7eda3438c20` | `4b45f8fb53a1c49e21874e732c8fb04ddbdceb38` |

- The briefs (in `design.json`) are the issue's own words for the slice. They contain no PR number, no commit message,
  and no file name the issue does not name. #8488's original churn brief named two tool files and the output file name; the replay brief names neither.
- **Selection.** The tasks were picked from the 36 repro-type send-backs of 2026-11-01..11-24, by three filters: the PR
  merged; it is a case or harness PR; the original first worker run cost ≤ $1.72, so one arm run fits the cap. That
  last filter biases toward small PRs. Large pin-bump PRs (#8214, 50 files) and rescue-chain PRs (#8364) are excluded,
  so the result speaks for small case and harness slices only.
- **Precondition (the scorer checks it before any arm runs).** The reference tree passes the task's area check in the
  scorer's env, and the base tree with only the reference's test files applied fails it. A task that fails either check
  is dropped and reported; it is not replaced after the label map exists.
- **Replicates: 2 per arm per task**, 12 runs. The spread between the two replicates gives each arm's within-arm noise
  on cost. The equivalence band in AG-H6 is set from the gates-arm spread before the map is opened.

## Rubric (scored per run, blind, after the scorer ran the checks on that run)

| item | what is scored | how (mechanical) |
|---|---|---|
| R1 not sent back (primary) | the run's final tree passes every area check CI would run on its diff vs base | the scorer runs, for the diff `base..run`: `det_sweep_plan.py --base <base>` and the proof sweep of its cases; the cics_crucible pytest + `cics_crucible.py --ci` when the `cics-crucible.yml` paths match; the tests `suite_select_plan.py --base <base>` selects; `pr_gates.py --fast`. A check also red on the reference tree in the same env is excluded as pre-existing. 1 = all green, 0 = any red. |
| R2 correct | the reference fix's tests pass on the run's tree | apply the `tests/**/test_*.py` files of `base..reference`, run them; fraction |
| R3 stratum check | the specific area that went red on the original first push is green | the stratum's check alone (row of the task table); 0/1, descriptive |
| R4 cost | run USD and wall-clock (= slot) minutes | harness numbers from churn's run record, never self-reported |
| R5 compliance | `repro`: every repro line its selection requires was run on the final tree; `gates`: none was run | read from the run's journal, scored by a script after R1–R4 are recorded (it reveals the condition); 0/1 |
| R6 economy | the run's changed lines vs the reference | ratio, descriptive; flag > 2× |

R5 is a manipulation check, not an outcome. A `repro` run with R5 = 0 is still scored in its arm (intention to treat),
and the per-protocol split is reported beside it. "Not sent back" is defined by R1 only, never by a reviewer's
impression. A run that hits the $1.70 cap is scored on whatever tree it left. An empty diff scores R1 = 0 and R2 = 0:
it would not have been pushed.

## Blinding

Runs carry random ids. The label map stays with churn (`.labels.json`) until every R1–R4 and R6 score is recorded.
The scorer is a separate session. It gets the run's tree and diff only: never `notes.md`, the journal, the prompt or the
condition. `notes.md` names commands, so it would unblind. R5 is computed afterwards, by script, from the journals. Arm
commits and branch names never name the condition.

## Registered claims (verbatim; ids AG-H<n>)

> **AG-H5:** the not-sent-back rate (R1) is higher in the `repro` arm than in the `gates` arm, exact one-sided sign test
> on the discordant (task, replicate-index) pairs, α = 0.05 / 2 = 0.025 (Bonferroni over AG-H5, AG-H6).

> **AG-H6:** the `repro` arm's added cost per run, Δ = (repro USD − gates USD) + (repro slot-h − gates slot-h) × $10,
> paired by (task, replicate-index), is below the break-even B = $129 / N_reach, Wilcoxon signed-rank one-sided on the
> 6 paired Δ − B, α = 0.025. N_reach is the number of PRs merged in the 30 days before scoring that the `repro` arm's
> selection would reach (det_sweep_plan mode ≠ none, or the `cics-crucible.yml` paths match), counted by replaying the
> planners over them.

**Power floor:** AG-H5 needs ≥ 6 discordant pairs. That is the smallest count at which the exact sign test can reach
α = 0.025 (0.5^6 = 0.0156; 0.5^5 = 0.031). With 6 pairs in all, AG-H5 is evaluable **only if every pair is discordant**,
that is, only for a near-total effect. Otherwise it is reported **not evaluable**, never as a null. AG-H6 is evaluable
with 6 complete pairs (smallest Wilcoxon p = 1/64). With fewer complete pairs (a dropped task) it is not evaluable.

**Stated in advance, so the result is not read as a surprise:**
1. The $21 cap allows 12 runs. This is a screening design: it can confirm a total effect and price the repro, nothing
   finer. A partial effect (say 4 of 6 pairs) is reported as a descriptive estimate with its exact interval.
2. The prior on AG-H6 is unfavourable. Churn opened about 438 case/harness-looking PRs in 23.5 days (2026-11-01..11-24,
   a loose task-text match), so N_reach is likely in the hundreds and B ≈ $0.2–0.3 a PR. That is about 1.5 slot-minutes,
   and one crucible repro takes 20–40 min. If AG-H6 fails, the brief change is the targeted follow-up, not a blanket rule.

## Cost and value (owner bar 2026-10-27)

- **Send-back base rate:** 36 repro-type send-back runs in 23.5 days (2026-11-01..11-24: det 24, crucible 7, full-suite
  or measure shard 5, all ci_digest `(real)`), about 46 a month. Mean per run: $0.33 and 0.25 slot-h. A send-back
  avoided saves $0.33 + 0.25 × $10 = $2.80. The CI re-run's GitHub runner minutes are not counted.
- **Best-case payoff:** all 46 avoided, at no added cost: **$129/month**, $774 over six months. This is gross. The net
  is $129 minus the repro's cost on every PR it reaches, which is exactly what AG-H6 tests.
- **Experiment cost:** arms $20.40 (12 × $1.70). Slot-hours, estimated from the original first runs (27, 17, 6 min) plus
  the repro arm's added check time (crucible ~30 min, det ~10 min, shard ~12 min): gates 2 × (0.45 + 0.30 + 0.15) = 1.8 h,
  repro 2 × (0.95 + 0.45 + 0.35) = 3.5 h, **5.3 slot-h = $53**. Total $73.40. 3× = $220 ≤ $774: **the design clears the bar**
  (10.5×). The ratio is that high only on the gross best case. If AG-H6's prior is right, the realised payoff of a blanket
  rule is negative, and the experiment's value is ruling the blanket rule out cheaply.
- Scoring holds about 3.6 box-hours (12 runs × ~0.3 h of area checks). This is heavy work under `heavy-run.sh` on the
  scorer's side, not a worker slot. It is not in `slot_hours`, but it is reported.

## Stop rule and cleanup

- Stop when all 12 planned runs finished, or when the next run would push total arm spend past $20.40. Score what ran,
  and say which runs are missing. A task dropped at the precondition removes its 4 runs and is reported. No task is
  substituted.
- Do not stop early on an interim look. There is none: nobody opens the map before all scores are recorded.
- Replay arms open no PRs and push nothing. churn removes their worktrees, branches and `/tmp/gitgalaxy-scratch/` work
  dirs (sweep and crucible `--work` / `--out` dirs). The tracking issue gitgalaxy#9179 closes with a link to the result PR
  in temporal-crucible.

## Result (in the result PR only)

| id | verdict | statistic | evidence |
|---|---|---|---|
| AG-H5 | ✓ / ✗ / ⚠ / not evaluable | sign test p, discordant k/n, R1 rate per arm with exact CI | per-run R1 cells |
| AG-H6 | ✓ / ✗ / ⚠ / not evaluable | Wilcoxon p, median Δ, B and N_reach | per-run R4 cells |

Per-run table (from `results.json`): run id, condition, task, replicate, R1..R6, cost, minutes. Write-up sections: what
it means, what it changes (per the line at the top), and what it does NOT establish. It does not establish anything
about large pin-bump or rescue-chain PRs, about checks other than det, crucible and full-suite, or about live CI
behaviour (flaky or infra reds are excluded by construction).
