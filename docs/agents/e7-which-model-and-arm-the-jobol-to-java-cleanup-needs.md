# Experiment E7: which cell of the 2x2 does the Jobol-to-Java cleanup need, and what does one program cost?

**Type:** confirmatory in direction (agent utility, scope `AG-`), but it fails the template's power floor (n = 3 per cell
per program), so every verdict is reported as **directional**, never as a rate. See "Statistical honesty".
**Registered:** 2026-12-27, tc#200 · registration PR: this one; claim ids **AG-H15..AG-H19** = E7-H1..E7-H5 in order (AG-H1..H14 were taken; highest was E6's AG-H14)
**Status:** registered; no arm has run. No result, no verdict (the result PR is separate, per CONTRIBUTING.md). Design written 2026-12-27 by the designer session.
**Tracking:** gitgalaxy#10920 (part of #10900, #10915 item folded in).
**What the answer would change:**
- Sonnet cleanup proves on >= 8 of 9 -> the business model runs on Sonnet; Opus is not needed for cleanup; the
  per-program price is Sonnet's measured median dollars.
- Sonnet cleanup proves on < 6 of 9, or needs a median of >= 4 proofs -> the business needs Opus (or a stronger loop),
  and the price is Opus's measured number; #10921/#10922 loop gaps go back on the list.
- Opus blind proves about as often as Sonnet cleanup at similar cost -> the tool's added value is proof-first-try and
  contract/quirk knowledge, not capability; the det port alone does not justify the business. Opus blind clearly worse
  (fewer proofs or > 1.5x the dollars) -> the det port plus contract is what the model buys.
- Gap closed (the #10915 checklist item): fills the "how far does cleanup get toward the hand targets" number.
**Mode:** live (agents write Java and run the equivalence harness; no PRs, no merges).
**Budget:** $75 hard ceiling (owner approval 2026-12-27; ledger $77.00, expires 2027-01-01 00:00Z = **2026-12-31 7:00 PM
Eastern**). Tier 1 (18 runs) priced about $45-54; failed-run allowance about $21; optional Tier 2 anchors about $14.

## Cells

2x2 = {Sonnet 5.5, Opus 5.5} x {cleanup of the det port (the product loop), blind port from COBOL}. Model ids pinned to
the ones used on 2026-12-11 (`claude-sonnet-5-5`, `claude-opus-5-5`). If the API no longer serves a pinned id, stop and
ask; do not substitute a 5.6 model silently.

| cell | label | new runs here | existing data (12-11, other base/brief; NOT pooled) |
|---|---|---|---|
| Sonnet cleanup | SC | **9** (3 programs x 3) | r1-SC x3, r2-SC x3 (6/6 proved; r1 brief v1, r2 brief v2) |
| Opus blind | OB | **9** (3 programs x 3) | r2-OS x2 eligible (r2-OS-inqcust excluded by owner ruling), r1-OS x3 "siblings-visible" |
| Sonnet blind | SB | Tier 2 only: 3 | r2-SS x3 (3/3), r1-SS x3 siblings-visible |
| Opus cleanup | OC | Tier 2 only: 3 | pilot x3, r1-OC x3, r2-OC x3 (all proved) |

Why the old cells are not pooled with the new ones: the base moved (see "What changed since 12-11"), the cleanup brief is
now the product's, and 12-11 subagents inherited this session's AGENTS.md/MEMORY.md (owner rulings, e.g. the GenApp 1900
date) while E7 workers start in a clean directory. So E7's cells are compared with each other; 12-11 numbers appear beside
them as context only. Tier 2 exists because without it the 2x2 has two cells measured on one base and two on another.

## Programs (fixed now, before any run)

| key | case | what |
|---|---|---|
| INQCUST | `cbsa-inqcust` | CICS + VSAM, one program; case now has 32 scenarios (two #11612 DELAY/SYSIDERR scenarios added since 12-11) |
| READACCT | `carddemo-readacct` | batch, CBACT01C, 16 runs; evidence.json changed since 12-11 |
| GENAPP | `genapp-lgucus01` | CICS + Db2, LGUCUS01 + LGUCDB01 + LGUCVS01 + LGSTSQ (4 programs, one agent) |

Same three as 12-11 and as the three hand targets (needed for "gap closed"). Not a sample of the portfolio: see weaknesses.

## What changed since 12-11 (and what each brief must therefore change)

1. **Base.** 12-11 used `exp10920-base` = main `37f53047ed`. Main is now `a48419f840` (1,087 commits later; 271 touch
   `det/`, mostly typed/idiomatic work). The det port the cleanup arm starts from is different (typed fields, fewer
   runtime calls), so the "gap" to clean is smaller than on 12-11. **Re-pin**: E7 base = a `git archive` export of
   `a48419f840` (no `.git`, no history), into `/srv/storage_16tb/projects/gitgalaxy/scratch/exp-e7/base` (outside the
   `exp-10920/` tree so greps of old runs/det ports cannot reach it), with these paths **deleted from the export**:
   `tests/java_targets/` (it now holds the answers for all three programs and is on main), `tests/equivalence/*/port/`
   if any, and any doc that quotes a target. Then check the export: `grep -rlE '(Inqcust|Cbact01c|Lgucus01|Lgucdb01|Lgucvs01|Lgstsq)(Service|Cics|Commarea)' base | grep -v cobolrt` must list nothing. Re-run each case's det port proof at the pin first (precondition P2).
2. **Cleanup brief.** tools/brief.py's cleanup text is replaced by the product's own loop: `docs/java_like/cleanup_brief.md`
   + `python3 tests/tools/java_cleanup.py brief CASE --work W` (writes `W/CASE/cleanup/prompt.md`: shared domain classes
   and names seeded over the estate, adapter interfaces, and the **#10921 must-not-change contract**, closed 12-21) and
   `java_cleanup.py prove CASE --clean DIR --work W` (one-line verdict, first differing field, COBOL lines behind it,
   contract entry-point check, spend row in `cleanup_log.jsonl`). 12-11 cleanup agents had none of this. Edits to the
   shipped brief, same for every SC run: (a) delete input 5 "worked examples" (they are the three answers; the base has
   no targets anyway); (b) run `brief` with a fresh W per case and **no `--shared`** (an earlier case's cleaned classes
   or another program's target would leak shape; the estate-sharing feature is therefore not measured); (c) add the
   experiment paragraph, the stop rule and the result.json block from brief.py v2 unchanged.
3. **Blind brief.** brief.py v2 `blind` text, with: BASE/run paths changed; a `reference/` folder (generated project
   minus `service/` and controller, as `mknh.py` built for no-harness) in the run dir so nobody needs the shared cache
   (all six 12-11 blind runs fetched DTOs from `~/.cache/gitgalaxy-equivalence/`, which also held every det service
   port); `contract.md` = the signature sheet only (as 12-11); the proof command stays raw
   `equivalence.py run CASE --port RUN/port`. Blind agents do **not** get the must-not-change quirk list or the
   glossary: that is part of what the tool gives, and is a deliberate arm difference. Added grep rule, see
   "Contamination".
4. **Both briefs.** Add "your working directory is `RUN`; there is no project memory; do not use the Agent tool" (the run
   is one headless session, so subagent spend is not hidden). Add `tool_calls` to result.json (the driver fills tokens,
   dollars and minutes from the session output, not the agent). Keep the 6-proof / 45-minute rule and the "an honest did
   not prove is useful" paragraph. A proof run = any invocation that starts the harness, including one that fails to
   compile.
5. **Equal text rule.** Within a column (cleanup, blind) the two models get byte-identical briefs. Across columns the text
   differs only where the arm differs (det port, contract, product loop).

## Arms differ in more than "the det code" (said plainly)

SC gets: det port + must-not-change contract + glossary/adapter seed + the one-line verdict printer. OB gets: COBOL +
signature sheet + support classes + the raw harness report. So SC vs OB measures **the product loop vs the best a model
does without it**, not "det port code alone". The verdict printer is a real confound for "proofs needed". I could not
give OB the printer without handing it a det port in a known place (`java_cleanup prove` det-ports the case into W). If
the owner wants det-code-only isolation, that is a different experiment (SC with raw `equivalence.py`), not priced here.

## Contamination and blinding

The scoring is mechanical (a proof either passes or not; code metrics are computed by script), so there is no judge to
blind and no rubric opinion. The operator and the agent both know the arm (the brief says so; that was already true on
12-11). What is protected is the **blind arm's isolation**.

- **Precedent.** r2-OS-inqcust: a `grep -n` over sibling directories printed six lines of sibling det-port call sites
  (BNK1DCS/CREACC/INQACCCU `InqcustService.handleLink`) plus ABNDPROC boilerplate. No rule was broken in intent; the
  command's *output* leaked. The owner excluded the run. Two others (SS-inqcust, OS-genapp) generated or copied det
  code into scratch and were ruled clean.
- **Structural measures (cheaper than rules).** (1) The E7 base has no translated Java for any program, no targets, no
  history. (2) Run dirs live under `scratch/exp-e7/runs/`, not under `exp-10920/`. (3) Each blind run gets a private
  `GITGALAXY_EQUIV_CACHE=<RUN>/.cache` (the harness honours it: `equivalence_cache.py`), so the shared cache with every
  det port is not on its path. Residual leak, unavoidable: the harness regenerates the case's det project inside its
  own temp/cache dir during every proof, including the program's det service. It is not hidden from a determined agent
  (same user). It is covered by rule + audit, not by walls.
- **Rule added to the blind brief:** "Search only inside `RUN` and the runtime/harness paths named above, with explicit
  paths. Never run `grep -r`, `find` or `ls -R` on `~/.cache`, `/tmp`, or any directory you did not create. If a harness
  work directory appears, do not open `service/` in it."
- **Audit (extends `tools/audit_reads.sh`, which only matched paths).** After every blind run, scan the transcript's
  `tool_use` inputs **and `tool_result` outputs** for: det-service markers (`extends DetProgram`, `DetCics.`,
  `handleLink(` or `runTask(` lines from a path outside `RUN`), the program class names above in paths outside `RUN`,
  `java_targets`, `proto/target-`. Any hit in a result is contamination even if the command was innocent (the INQCUST
  precedent). A find/ls listing of names is logged, not contaminating, as in 12-11.
- **Handling.** A contaminated run is excluded from its cell, reported with the lines, and replaced by one new run of the
  same cell/program (counted against the failed-run allowance). The contamination rate is itself reported. If >= 3 of 9
  OB runs are contaminated, the OB cell is declared "not clean" and AG-H2 is not evaluable.
- **Cleanup-arm rule** (as v2): no hand/model Java for these programs; contract and det port are allowed.
- **Scorer separation.** Metrics come from one script (`tests/tools/java_likeness_score.py`, the same scorer as
  `variety/jl/scores.json`) run by the driver after all runs, over each run's own files (not `cobolrt/`), with run ids
  stripped of model/arm in the output table until the table is frozen. A dollar or line count cannot be argued with; the
  "readability" of the code is NOT judged by a model or a person (SOP-005 judge limits), only by those counts.

## Per-run caps and the stop rule

Unchanged: **at most 6 proof runs or about 45 minutes wall time, whichever first**; report the state reached. I argue
against changing it: it let 12/12 on 12-11 finish with 1-3 proofs, so it is not binding at the median, and keeping it
keeps E7 comparable. Enforcement is by the driver, not the agent's own clock (12-11 agents mis-timed by up to 5x
elsewhere): the headless session gets `--max-budget-usd` and the driver kills at 50 minutes wall.

| run | `--max-budget-usd` | basis (12-11 list-price cost x ~2) |
|---|---|---|
| SC INQCUST / GENAPP | $4.50 | $1.57 / $1.73; product prompt adds contract + glossary, allow x1.3 then x2 |
| SC READACCT | $2.00 | $0.84 |
| OB INQCUST / GENAPP | $9.00 | $4.0-6.0 / $4.95 |
| OB READACCT | $4.00 | $1.64 |

The budget flag is checked between turns, so a run can overshoot a little. A run killed by cap or clock is **not proved**
and is a result (counted in the denominator, dollars counted), not a failure to be replaced. Only contamination, an
infrastructure error (API/credit/host failure, harness crash that is not the agent's) or a precondition fault
(base wrong) triggers a replacement run.

## Metrics (per run, all mechanical)

| metric | how |
|---|---|
| proved | every scenario equal on the Java side and the facade side (CICS), or all runs equal (batch), per `equivalence.py`/`java_cleanup prove` verdict |
| proofs needed | count of harness invocations up to and including the first PROVED (or 6 if none); first-try = 1 |
| tokens | from the headless session's JSON usage: new input, cache write, cache read, output, per model |
| dollars at list | the 12-24 table (Sonnet $2 in / $10 out / $0.10 cache read; Opus $4 / $20 / $0.20; new input at 1.25x as 5-min cache write) applied to those tokens, so numbers are comparable with the $50 estimate. Also record the CLI's own `total_cost_usd` and, at the end, reconcile the sum with the Console balance. |
| minutes | driver clock, start to finish |
| code lines | `java_likeness_score` loc over the run's own files |
| runtime calls / 100 lines | same scorer (`runtime_calls_per_100_loc`) |
| method count; methods > 60 lines share | same scorer. Method count is raw only: cleanup raises it (more, smaller methods), so "closer to target" is meaningless for it; the readability signal is the > 60-lines share |
| gap closed vs det | per metric M in {loc, runtime calls/100}: (M_det − M_run) / (M_det − M_target), with det port (at the E7 pin) and the three hand targets (laid over that det port) **all re-measured at once with the same scorer**, because the README's 1,003/50.75 (INQCUST) vs findings.md's 980/55.2 show they are not comparable across dates. Report uncapped; values above 1 or below 0 are shown as they are. Expect loc gap-closed to be low or negative: 12-11 versions had about 37% more lines than blind (more files, more methods). |
| contamination / exclusions | from the audit |

## Registered claims (E7-H1 = AG-H15, E7-H2 = AG-H16, E7-H3 = AG-H17, E7-H4 = AG-H18, E7-H5 = AG-H19; claim text verbatim)

Notation: SC-prove = proofs within the stop rule. Exact (Clopper-Pearson) 95% intervals are reported with every count.

> **E7-H1 (cleanup needs no Opus):** Sonnet cleanup reaches PROVED within the stop rule on >= 8 of the 9 new SC runs.
> Descriptive threshold; with 9/9 the two-sided exact 95% lower bound is 66%. Not a test.
>
> **E7-H2 (the tool is not capability-neutral):** Opus blind reaches PROVED on fewer new runs than Sonnet cleanup
> (OB < SC by >= 2 of 9), or, if equal, needs more proofs (below). Descriptive count, no test.
>
> **E7-H3 (price):** Sonnet cleanup costs less per program than Opus blind: SC dollars < OB dollars in the paired
> (program, sample-index) comparison, sign test over the 9 pairs, one-sided, alpha = 0.05 / 2 = 0.025 (8/9 gives
> p = 0.020, 9/9 gives 0.002). Pairs are matched by program only; the sample index is arbitrary.
>
> **E7-H4 (proofs needed):** the median proofs-needed of SC is lower than that of OB, same sign test, alpha = 0.025
> (ties dropped; if fewer than 6 non-tied pairs, "not evaluable").
>
> **E7-H5 (gap closed):** a proved SC run closes at least half of the det-to-hand-target gap on runtime calls / 100
> lines (median over proved SC runs >= 0.5). Lines closed and the method-size share are reported, no claim.

Power floor: the template wants >= 20 discordant pairs; E7 has at most 9 pairs, so H3 and H4 are **directional**: a pass
means "not a coin flip in this sample", not an estimated rate. H1, H2 and H5 are thresholds, not tests. Bonferroni over
the two sign tests (k = 2) is applied above.

## Budget fit ($75)

Per-run expectation from `tokens-recounted.csv` at the 12-24 prices (output about 11% of new tokens):

| cell | INQCUST | READACCT | GENAPP | one sample of 3 programs |
|---|---|---|---|---|
| SC (12-11 r2-SC, x1.3 for the longer product prompt) | $2.0 | $1.1 | $2.3 | about $5.4 |
| OB (12-11 r2-OS; INQCUST figure is the excluded run's $6.0, a probable overestimate of $4-6) | $4-6 | $1.6 | $5.0 | about $11-13 |

Three samples: SC about $16, OB about $33-38, **Tier 1 total about $49-54** (12-24 estimate: $50, range $48-55).
**Failed-run allowance:** $75 − $54 = $21, about four to five replacement Opus INQCUST/GENAPP runs, or a mix. Worst
case if every run hit its cap: 3x(2.0+4.5+4.5) + 3x(4+9+9) = $99, which is more than the credit; hence the launch gate:

**Launch gate (per run):** start run k only if `balance − floor − (sum of caps of runs in flight) >= cap_k`. Set
`floor_usd` to at least $2 so the credit never goes under $2 and E7 stays under $75 of a $77.00 ledger (the ledger has a
−$23 sync entry; run `churn credit sync <Console balance>` first and use the Console figure, not the ledger).
If the gate fails for a run, wait for in-flight runs to finish and re-check; if it still fails, stop (see order).
**Tier 2** (Sonnet blind x3 about $5.4, Opus cleanup x3 about $9; about $14 total): run only if, after Tier 1 and
replacements, spend is <= $52 and the clock allows. Order inside Tier 2: OC first (it decides Sonnet-vs-Opus cleanup
on one base), SB second.

## Run order (useful answer first if credit or time runs out)

Pairs of one SC and one OB run on the same program, two at a time (`max_running` 2). Sequence:

1. INQCUST s1, GENAPP s1, READACCT s1 (wave 1: 6 runs, about $17). After this there is one paired sample per program and a first read on H1/H2/H3.
2. INQCUST s2, GENAPP s2.
3. INQCUST s3, GENAPP s3.
4. READACCT s2, READACCT s3 last: batch, easy, 4/4 first-try across every 12-11 arm, so it separates least; it is what gets
   dropped (and reported as dropped) if credit or time is short.
5. Tier 2 (OC then SB) as above.

Checkpoints after each pair: update `e7-results.tsv`; stop everything if spend is within one cap of the ceiling or
the clock passes **2026-12-30 12:00 Eastern** for launches (**2026-12-31 12:00 Eastern** for the last finish; the
credit expires at 7:00 PM Eastern on 12-31 and a run cut by expiry is lost money). Stopping early is a valid outcome and
is reported with the order position reached. Cheapest decisive probe, if the owner wants to spend less: stop after step 3
(10 of the 18 runs): INQCUST and GENAPP x 3 samples x 2 cells = 12 runs, about $38.

## How the arms are launched with the API credit

How 12-11 was launched: **not on the API.** Round 2 ran as Claude Code subagents (the Agent tool, `model: sonnet|opus`,
4-6 at a time, one Agent per run, prompt "Your complete instructions are in RUN_DIR/BRIEF.md") inside the owner's
interactive session, on the subscription (findings.md: "subagents inherit session context"; round-2 transcripts are
`/tmp/.../tasks/*.output`). The $50 is a list-price equivalent, not a past API bill. E7 therefore needs a different path:

- Key and billing: the credit key lives in `~/.config/promoter-bot/anthropic-credit.key` (mode 600) and is read **only**
  by `cmd_run` for `lane == "credit"` workers (`env["ANTHROPIC_API_KEY"] = key`; `plan_env` strips any API key from every
  other environment). **Never export it into a shell**, never put it in a brief or `WORKER_ENV`.
- **Gap in stock churn (a prerequisite, not done here):** there is no CLI to launch a credit-lane worker with a chosen
  model, a custom brief and a cwd. `churn worker` has no `--lane`; `credit_lane` only launches queue items on
  `credit.model` (default sonnet; Opus items stay on the plan). And the **experiment lane (`churn experiment ...`) does
  not fit and would bill the plan, not the credit**: its arms are `lane="experiment"` (no key), take one `arm_model` for
  all arms, and tasks are GitHub issues with replay `base`/`reference` shas and a gates/PR-oriented arm brief. So E7 is
  launched by a small driver (a churn change: `churn credit launch --model M --brief-file F --cwd DIR --budget USD
  --task "E7 <run id>"` calling `cmd_worker` with `lane="credit"`), or by an equivalent script that does what
  `credit_lane` does (budget cap, ledger row, `--max-budget-usd`). Whoever builds it: use the run dir as cwd, no
  gitgalaxy checkout (the repo's AGENTS.md would be loaded and carries owner rulings), headless `claude -p` with
  `--strict-mcp-config`, as `claude_cmd` does. No ledger entry, no launch: every E7 run must appear in `churn credit`.
- Churn config for the window (the designer changed nothing): `churn credit set max_running 2`, `churn credit set
  floor_usd 2`, and **`churn credit when paused`** (it is `always` now, so `credit_lane` would spend E7's money on queue
  issues) and `churn credit ticks off` (credit ticks are on, capped $1.5/$4 a tick, only while the plan is paused; they
  draw on the same balance). Restore both afterwards.
- `churn experiment approve E7` is not the right gate for this design (see above); the owner's 12-27 approval of the spend
  is the gate. If the experiment framework's rule "six-month payoff >= 3x cost" is applied anyway: I cannot state a
  defensible `payoff_usd_per_month` (it is delta-dollars-per-program x programs per month, and the volume is unknown),
  so the value block would be a guess. I would not invent one.
- Isolation checks before wave 1 (cheap, do them once): launch one no-op worker in a run dir and `ls -a` it and its
  parents for AGENTS.md/CLAUDE.md, confirm its memory directory is empty, and confirm the model id in the session JSON.

## Preconditions (all must hold, else do not start)

- P1. Registration done in temporal-crucible (claims above verbatim) before wave 1. (Done by this PR once merged; wave 1 must not start before it is.)
- P2. At the E7 pin, `det_port.py` + `equivalence.py` prove the det port of all three cases (the cleanup arm's
  baseline), and `java_cleanup.py brief` + a no-op `prove` returns PROVED for each. Record det and hand-target metrics then.
- P3. #10921's contract emitted for each case (`--emit-contract`); read each once for leaked hand-target names.
- P4. The three 12-11 harness traps (SQL fault seam text search; STARTBR/READPREV event on injected abend; `putText` pads
  NUL not space) are checked at the pin. If still open, they stay open for both arms and are listed under findings; do not
  hand a fix or a sheet to one arm only.
- P5. `churn credit sync` to the Console balance; launch driver exists and logs to the ledger; credit settings above applied;
  `churn stop` (pause churn) first, since this is fixture-class box load and the box was saturated on 12-11.
- P6. Pinned model ids reachable.
- P7. Base export checked clean (grep above), run dirs built, `audit_reads` extension tested on a seeded leak (plant a
  `handleLink(` line in a fake sibling path and confirm the audit flags it).

## Statistical honesty

n = 3 per cell per program, 9 per cell if the three programs are pooled. The programs are not exchangeable (READACCT is
batch and easy), so per-program tables come first and pooled counts second. Counts of proved runs carry exact intervals
(9/9 gives a 95% lower bound of 66%, 8/9 about 52%). The two sign tests have at most 9 pairs and the pairing within a program is arbitrary. Nothing here is a
rate; it is a direction on three hand-picked programs under one brief. Run-to-run noise is unmeasured beyond 3 repeats
(12-11 had one run per cell; cost differed 2x within a cell on INQCUST). Do not extrapolate dollars to the portfolio:
three programs of a few hundred to ~2,000 COBOL lines, the median portfolio program is not these.

## Where this design is weak

1. **Hand-picked, already-solved programs.** Same three as 12-11 and as the hand targets; all have mature cases. The
   result says nothing about harder shapes (BMS, DL/I, MQ, SORT/IDCAMS: #10914).
2. **Confounded arms.** SC bundles det code + contract + glossary + verdict printer; OB has none. This answers the
   product question, not "does det code help".
3. **Hand targets removed from the cleanup brief.** The shipping brief points agents at worked examples; E7 deletes them
   (and the estate-sharing of cleaned classes). Real cost per program may be lower with examples and a shared package
   (the issue's item 5: the targets' biggest wins crossed program boundaries). E7 measures a cold single-program pass.
4. **Residual blind leak.** The harness materialises a det project during every proof; isolation is by rule, private
   cache dir and audit, not a wall. A second contaminated Opus INQCUST run is plausible, and replacement runs eat the allowance.
5. **Old cells not comparable; Tier 2 may not fit.** Without Tier 2, SB and OC come from 12-11 on a different base, brief
   and context, so cross-model-within-column claims lean on old data. Tier 2 needs about $14 and may not fit after failures.
6. **Models and prices.** Pinned to the 5.5 models of 12-11; current 5.6 models are not tested. List prices follow the
   12-24 table; the Console bill can differ (cache-write TTL, price changes). Token counts come from the session JSON,
   whose cache accounting I have not seen for `claude -p` on these models; reconcile with the Console at the end.
7. **Different harness than 12-11.** Headless `claude -p` workers, not Agent subagents: no inherited memory (cleaner; the
   1900-date and other rulings are only what the contract carries) but also different tool defaults and a different
   system prompt. First-try rates may move for reasons unrelated to the arm.
8. **Operator not blind, readability is counts only.** The scorer is mechanical and the arm is visible to everyone. Code
   metrics can reward shape (smaller methods) over a reader's taste; no human or model reads the 18 outputs.
9. **Cost of the answer vs its value.** The three number lines above are a model-tier decision for a business that has no
   priced program volume in this repo yet; if the owner is already committed to Sonnet for cost reasons, only H1 matters, and Tier 1 SC alone (9 runs, about $16) answers it.

## Outputs

`scratch/exp-e7/e7-results.tsv` (one row per run: run id, cell, program, sample, proved, proofs, first-try, scenarios,
tokens by kind, list dollars, CLI dollars, minutes, loc, calls/100, methods, >60 share, gap closed, audit verdict, notes),
`runs/<id>/result.json`, the proof logs, the audit output, and a one-page result comment on #10920 with the per-program
table first. The result PR in temporal-crucible is separate from registration. No run opens a PR; arm directories are
deleted (not the logs) when the result is merged.
