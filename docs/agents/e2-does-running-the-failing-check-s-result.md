# E2 result: does running the area's CI repro line before the first push cut the send-back rate?

**Type:** confirmatory (agent utility, scope `AG-`). **Registered:** 2026-11-30, tc#192; the registration is a separate PR
(temporal-crucible#193, `docs/agents/e2-does-running-the-failing-check-s.md`), still open when this was written. This
document ships the verdicts only; the claims are quoted from that registration.
**Predictor:** area repros run before the final commit (`repro`) vs gates only (`gates`). **Outcome:** R1 "not sent back",
cost, slot time. **Repo:** gitgalaxy (replay of 3 historical case/harness PRs). **Tracking:** gitgalaxy#9179.
**Data:** 12 runs (3 tasks x 2 arms x 2 replicates), all finished and scored; none skipped. Source: `results.json` and
`scores.json` from the unblinded run record.

## Registered claims (verbatim)

> **AG-H5:** the not-sent-back rate (R1) is higher in the `repro` arm than in the `gates` arm, exact one-sided sign test
> on the discordant (task, replicate-index) pairs, alpha = 0.05 / 2 = 0.025 (Bonferroni over AG-H5, AG-H6).

> **AG-H6:** the `repro` arm's added cost per run, delta = (repro USD - gates USD) + (repro slot-h - gates slot-h) x $10,
> paired by (task, replicate-index), is below the break-even B = $129 / N_reach, Wilcoxon signed-rank one-sided on the
> 6 paired delta - B, alpha = 0.025. N_reach is the number of PRs merged in the 30 days before scoring that the `repro` arm's
> selection would reach (det_sweep_plan mode != none, or the `cics-crucible.yml` paths match), counted by replaying the
> planners over them.

Power floor (registered): AG-H5 needs at least 6 discordant pairs, otherwise it is **not evaluable**, never a null. AG-H6
is evaluable with 6 complete pairs.

## Verdicts

| id | verdict | statistic | evidence |
|---|---|---|---|
| AG-H5 | **not evaluable** | 1 discordant pair of 6 (floor 6); exact one-sided sign p = 0.5 on that 1 pair, not a test | R1 not-sent-back: `repro` 5/6 (exact 95% CI 0.36 to 1.00), `gates` 4/6 (0.22 to 0.96). The one discordant pair is task 1 rep 1 (`repro` 1, `gates` 0). The other 5 pairs are concordant: task 1 rep 0 both 0; tasks 2 and 3, both reps, both 1. |
| AG-H6 | **not evaluable** | N_reach was not counted, so B is undefined and the Wilcoxon test on delta - B cannot be run | Descriptive only: paired delta per run, median +$5.21, mean +$5.11, 5 of 6 pairs positive (range -$2.88 to +$10.60). |

Neither claim is counted as a null or as a failure. The registration says what happens in this case: **change nothing**
in `.claude/agents/gitgalaxy-pr-worker.md`; "gates only" stays the rule. The per-run cost numbers below are the measured
estimate the registration promised.

### Reading the cost numbers (descriptive, not a verdict)

| arm | total USD | mean USD / run | mean minutes / run |
|---|---|---|---|
| `gates` | 4.45 | 0.74 | 44.7 |
| `repro` | 8.59 | 1.43 | 71.2 |

The `repro` arm cost about +$0.69 and +26.5 min per run. At the registered $10 per slot-hour, median delta is $5.21. The
registration valued an avoided send-back at $2.80 and expected N_reach in the hundreds (B about $0.2 to $0.3). On those
registered numbers the delta exceeds B by about 20x, and B would only reach the observed delta if N_reach were 24 or fewer.
That points the same way as the registration's stated prior on AG-H6 (unfavourable), but it is arithmetic on an
uncounted quantity, so it is not scored. A delta of $5 per run also already exceeds the $2.80 an avoided send-back saves,
before any effect on R1.

## Guards

- [x] Same model (`sonnet`), base commit, brief and $1.70 cap in both arms; blind ids; scoring by command by a separate session.
- [x] Pairing by (task, replicate-index) as registered. Two replicates per cell gave the within-arm spread only; no equivalence band was needed because no AG-H6 test ran.
- [x] Bonferroni over the two claims (alpha 0.025) was fixed in the registration; neither claim reached a test.
- [x] Power floor applied as registered: AG-H5 reported not evaluable, not null.
- n/a: temporal ablation (no GitGalaxy scan ran), size-matched controls, rename tracking, defect-lift-over-LOC (not a defect-prediction test).

## Per-run table

R1 not sent back (primary), R2 reference tests pass (fraction), R3 stratum check, R6 economy (changed lines vs reference).
R4 and R5 were not available to the blind scorer, so they are null in the record; cost and minutes are churn's run meta,
as R4 intends. R5 (manipulation check, from the journals) was **not tabulated**, so a per-protocol split was not made;
the table is intention to treat. Status `denied` is churn's run status (3 `repro` runs, 0 `gates`); `budget` means the
$1.70 cap was reached (`4991bf`, USD 1.71). All were scored on the tree they left.

| blind | cond | task (issue, area) | rep | status | R1 | R2 | R3 | R6 | cost_usd | min |
|---|---|---|---|---|---|---|---|---|---|---|
| 1006db | gates | 1 (7589, crucible) | 0 | done | 0 | 0.993 | 0 | 0.43 | 1.01 | 50 |
| 124ae5 | repro | 1 (7589, crucible) | 0 | denied | 0 | 0.993 | 0 | 0.64 | 1.63 | 29 |
| 19a821 | gates | 1 (7589, crucible) | 1 | done | 0 | 0.993 | 0 | 0.42 | 0.89 | 28 |
| 4fed7b | repro | 1 (7589, crucible) | 1 | done | 1 | 0.993 | 1 | 1.0 | 1.60 | 52 |
| a8a006 | gates | 2 (8243, det) | 0 | done | 1 | 1.0 | 1 | 1.71 | 0.56 | 45 |
| 7abf93 | repro | 2 (8243, det) | 0 | denied | 1 | 1.0 | 1 | 1.91 | 1.24 | 89 |
| 09a29c | gates | 2 (8243, det) | 1 | done | 1 | 1.0 | 1 | 0.8 | 0.61 | 37 |
| 4991bf | repro | 2 (8243, det) | 1 | budget | 1 | 1.0 | 1 | 1.05 | 1.71 | 94 |
| 3b0987 | gates | 3 (8488, shard) | 0 | done | 1 | 0.0 | 1 | 0.58 | 0.86 | 69 |
| 2f8e1a | repro | 3 (8488, shard) | 0 | done | 1 | 0.0 | 1 | 0.49 | 1.02 | 95 |
| 1d2792 | gates | 3 (8488, shard) | 1 | done | 1 | 0.0 | 1 | 0.53 | 0.52 | 39 |
| 5b40e6 | repro | 3 (8488, shard) | 1 | denied | 1 | 0.0 | 1 | 0.64 | 1.39 | 68 |

## Reading

- With 5 of 6 pairs concordant, the experiment could not have confirmed a partial effect; this was the stated screening limit.
  The data are compatible with no effect and with a large one (the two R1 intervals overlap almost entirely).
- The only pair that separates the arms is on task 1, the crucible task. On that task `gates` failed both replicates
  (stale det ledger, `cics_crucible.py --ci` ratchet and coverage errors) and `repro` fixed one of the two (`4fed7b`);
  `repro` rep 0 (`124ae5`) still failed the crucible ratchet. This is one pair, a hypothesis for the follow-up and not a result.
- On the det and shard tasks both arms passed R1 in all 8 runs, so the repro had nothing to catch there, by this proxy.
- The `repro` arm was costlier on every area, and slower in 5 of 6 pairs (task 1 rep 0 was faster).

## What this does NOT establish

- **Not that repros do not help.** AG-H5 is not evaluable: 1 discordant pair against a floor of 6. The 5/6 vs 4/6 difference is within noise.
- **Not that the repro is too expensive in practice.** AG-H6 needs N_reach, which was not counted. The cost gap here is measured on 12 replay runs.
- **R1 is a proxy.** The scorer notes say no full det sweep or full-suite run was done, so R1 and R3 are proxies built from the
  cics_crucible `--ci`, derived gates, the proof of the specific case and `pr_gates --fast`. A "1" may hide a check CI would fail.
- **R2 for task 3 (8488) is 0 in all four runs and R2 for task 1 is 0.993 in all four.** The reference's changed tests fail on
  every run of task 3, in both arms, so R2 does not separate the arms there; it may mean the briefs under-specify the tests
  (the replay brief deliberately omits file names). Not investigated here.
- **Selection.** Three tasks, one per area, all with first-run cost at most $1.72: small case and harness slices only. Nothing
  about pin-bump or rescue-chain PRs, other checks, or live CI behaviour (flaky or infra reds are excluded by construction).
- **Cost is replay cost.** Setup of the CICS checkout, image and JDK was not charged to either arm; slot-hours use the registered $10/h.
- `denied` runs: 3 of the 6 `repro` runs ended denied, and 0 of the `gates` runs. The record does not say what was denied. If
  denials truncated the repro checks, the `repro` arm's R1 is understated and its cost is understated; this is untested.

## Follow-ups registered (for unseen data only)

None. Any follow-up (for example a crucible-only repro rule, the registration's narrower branch) would need new tasks the
runs above have not seen and a registration of its own, and the N_reach count run first so B is known before any arm is spent.
