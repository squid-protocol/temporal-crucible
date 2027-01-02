# Experiment index — what we've tried to correlate

This is the **map** of the temporal crucible: every predictor we have tested against
real defect ground truth, what outcome we tested it against, on which repo, and how it
came out. It is a *view*, not a source of truth — the authoritative record is still
[`HYPOTHESES.md`](HYPOTHESES.md) (verdicts, direction, α) and the epic
([gitgalaxy#2982](https://github.com/squid-protocol/gitgalaxy/issues/2982)) +
`tc#` issues (registrations and open work). If this file and the register disagree,
the register wins; fix this file.

The narrative of each study (question, why, finding, take-home) is in the [experiment journal](journal/README.md); the
short version is [`TAKEHOMES.md`](TAKEHOMES.md).

Read order for someone new: this file (what's been tried) → [`HYPOTHESES.md`](HYPOTHESES.md)
§ "plain-language summary" (what we learned) → the specific result doc (how).

------------------------------------------------------------------------

## 1. The correlation matrix — predictor × outcome

The question this leg exists to answer (gitgalaxy `README.md` § "Structural Surface
Profile"): **do GitGalaxy's measurements correspond to real software risk, beyond a
line count?** Every row is a *predictor* GitGalaxy can emit; every test asks whether it
beats `LOC` at ordering some *defect outcome*. The bar is always **defect-lift over
size**, never raw correlation.

Legend: ✓ survives · ✗ falsified/reduces-to-size · ⚠ contested/discounted · ○ open/registered.

| Predictor (what GitGalaxy measures) | vs which outcome | curl | nDPI | Durable finding | Hypotheses |
|---|---|---|---|---|---|
| **Recidivism** (prior CVE/bug-fix count) | next fix @review-budget, AUC | ✓✓ | ✓✓ | **SURVIVES** — beats every static ranking, both repos, p<1e-4. The rung-7 baseline. | RW-H2, N-RW2 |
| **Change entropy** (`HCM1_LD_30`, Hassan HCM) | fresh bug labels, out-of-selection | ✓ | ○ | **SURVIVES (1 repo)** — only *feature* to beat LOC out-of-selection (AUC .868 vs .830). Repo-#3 replication owed. | HV-H1, HV-H2, B-H3 |
| **Centrality / PageRank** | CVE + bug labels, by size band | ✗ / ⚠ | ⚠ | small-file: **dead** (inverted, AUC .26); mid-band (49–108 LOC): **open candidate**, registered for repo-#3 | C-H1, C-H2, B-H1, B-H2, N-FIRST |
| **Aggregate structural exposure** (Σ `risk_*`) | fix reduces / introduce raises; @budget | ✗ | ✗ | **= SIZE** — nulls equivalence-confirmed (TOST) on both repos | H1, H2, N-H1, N-H2, RW-H1, N-RW1, IV-H1 |
| **Per-vector exposure** (`safety_score`, `tech_debt`, danger density) | fix Δ; implicated functions | ⚠ | ✗ | curl-only (`safety_score` p=.007); fails to replicate on nDPI; density artifacts caught | H3, R2-H1, N-H3, D-H1, D-H2, D-H1′ |
| **Fix-shaped grammar** (branch/pointer adds, no new alloc) | security-fix vs control | ✓ | ✗ | **curl/human-report-specific** — not a size artifact (survives churn floor), does not travel to fuzzer-found fixes | G-H1, G-H2, N-GRAM, N-FIXSHAPE, W1-H3 |
| **Mechanism specificity** (right vector ↔ right CWE) | CWE-family labels | ✗ | n/a | vectors read as one code-mass blob, not mechanism-specific; cert/auth vocab dead on C | S-H0, S-H1, S-H2, S-H3, S-H4 |
| **Language strictness** (gap count, `analysis_lens.LANGUAGE_STRICTNESS`) | later fix commits per file at equal size + evidence (12 repos, gitgalaxy#2720) | ✗ (pilot) | n/a | **exploratory: no consistent value** — pooled rate ratio 0.67 (0.53–0.84), the *wrong* way; per-repo signs disagree (curl 0.53, redis 5.2); confounded with file role; untestable in single-language repos. Engine weight set to **0** (2026-10-23). | (exploratory) |
| **Per-file dynamism** (`state_heat_triggers`; in C: function-like `#define` + `goto`) | same | ⚠ (pilot) | ○ | **exploratory: positive, size-sensitive** — rate ratio 1.27 (1.06–1.50), shrinking as LOC is held tighter (1.81 → 1.39 → 1.27); carried by curl + redis; 1.20 (0.98–1.50) with the bulk-commit guard. Registered for unseen data. | DYN-H1, DYN-H2 |
| **Line count (`LOC`)** | — | — | — | **the baseline** every predictor above must clear | (control) |
| **Archetypes** (file cluster, composition, function k-means labels) | security fixes @review-budget, AUC over size; label stability | ✗ | ✗ | **DESCRIPTIVE ONLY** — stable (deterministic, ~98% kept under ≤5% edits, κ≈0.9 at 1 yr; openssl too) but never beats size at finding fixes (U3/U4 equivalence-null or worse). | ARCH-S1..S5, ARCH-U1..U4, ARCH-Z1..Z4 (fit z / centroid distance: ✗, direction flips by repo) |
| **New engine metrics** (`fam_*` families, guard balance, wrappers, mitigation tallies; function fan-in/out, pagerank) | security fixes at equal size (strata) | ✗ | ⚠ | **mostly SIZE** — every apparent lead loses head-to-head to LOC; one live lead: `amplified_cascading_flux` (mutation-in-branch) beats size on nDPI + openssl (fuzzer/parser bugs), not curl. 9 engine columns never populated on C. | NM-F, NM-G, AMP-H1 (owed) |
| **Fix class split** (extrinsic / latent / regression, harvested + audited) × history and structure | per-class fixes @review-budget | ⚠ | ⚠ | **classes differ in HISTORY, not structure**: CVEs recur in place (3/3); extrinsic fixes recur on an environment-facing membrane (curl, openssl); regressions never recur in place but follow fix activity; change entropy → regressions on openssl only; external-include proxy ✗ | XC-H1..H6 |
| **Platform-conditional density** (`#if` on platform/compiler/arch macros, per line) | extrinsic fixes @review-budget | ✓ (expl.) | ✓ (expl.) | **SURVIVES on unseen harfbuzz + libarchive** (+0.17 / +0.12 over the stronger size order; worse than size for every other class). The environment-coupling surface, measured statically. | ENV-H1..H3 |
| **Library-coupling surface** (per-file includes + API calls of dependency D) | where D-named work lands @review-budget | ✓ | ✓ | **SHOWN on 21 (repo, library) units**: +0.40 over size, +0.46 over other libraries, +0.22 over file names; OpenSSL 3 migration: 93% of touched files in the top-20% set. The strongest structural result in the program | LIB-H1..H3 |
| **Compiler-release shocks** (GCC 27, Clang 33 majors) | extrinsic share of fixes, 90 d after vs before (5 repos) | ✗ | ✗ | **not timed to releases**: Δ share ≈ 0, placebo as large; extrinsic bursts look project-driven (platform campaigns, new warning sets / CI bots) | BURST-H1..H3 |
| **Co-change omission** (commit leaves strong co-change partners untouched; history-only model) | regression-inducing commits, within size bins | ✗ | ✗ | **adds nothing over commit size**; equivalence null against the coupled-files placebo. Commit size remains the regression predictor | REG-H1/H2 |
| **LLM uniform-attention score** (an auditor scores each file's code at a snapshot, no history shown) | next-6-month fix @review-budget, within LOC strata | ○ | ○ | **registered, not run** — instrument calibration only (size bias, run-to-run reliability, contamination, comment echo); descriptive, no verdicts. Both repos are PANEL-excluded by design | AIAT-P1..P6 |
| **AI-assisted authorship** (commit carries an AI trailer) | a classed fix touches the same files within 90 days, matched on size x area x breadth | ○ | ○ | **exploratory: no effect; a powered null within author** — crude 1.26x pooled falls to 1.114x [0.99, 1.26]; openssl's crude 0.43x becomes 1.15x, so the cross-repo disagreement was confounding. WITHIN AUTHOR the residual vanishes: 0.984x [0.87, 1.11] on 339 events, 5 of 10 authors up, stable under tighter strata and a 180-day window -- the pooled signal was which authors adopt AI. Regression share nearly doubled since 2018 but the rise predates AI entirely | (exploratory, `docs/aiadopt.md`) |
| **Keyword family COUNTS over a function's life** (vs the presence set the lattice uses) | what changes after birth, irrespective of defects | ○ | n/a | **exploratory: the recipe is frozen, the scale is not** — presence set frozen in 64.3% of curl functions but counts move in 27.5% of those; composition drift median 0.998 against an unrelated-pair null of 0.741, so growth is isotropic (median x1.19 mass, mix held). Order and nesting still unmeasured | (exploratory, `docs/kwmature.md`) |
| **Keyword ORDER and NESTING depth over a life** (tree-sitter on source + the scan DB for identity) | what changes after birth, irrespective of defects | ○ | n/a | **exploratory: the skeleton does not move** — of 375 curl functions EDITED with an identical keyword multiset, order changed in 0.0% and nesting in 1.3%; what changed instead was naming and wiring (identifier 41.1% of token differences). A maturation signal must come from the call graph, not from keyword structure | (exploratory, `docs/kwnest.md`) |

**Off-axis: GitGalaxy output as agent context** (the product's claimed use, not defect prediction; same legend):

| Predictor | vs which outcome | repo | Durable finding | Hypotheses |
|---|---|---|---|---|
| **Self-scan DB** (`self-scan-query`, `context_pack.py`) given to a fixing agent, vs grep + Read only | agent tokens / time; fix quality (gitgalaxy#4479, 5 paired runs) | gitgalaxy | **exploratory: no cost benefit** (A slower 5/5 with per-task DB rebuild; tokens −21% to +15%, 4/5 inside the 10% band). **Quality unmeasured:** no rubric, no gates run, unblinded, n = 1 per arm. A found an extra issue in 3/5 pairs, which the cost-first rule could not credit. Quality-first replay proposed. | AG-H1..H3 (proposed, not registered) |

**One-sentence standing (after 2 repos, 3 label families):** *history predicts
(recidivism replicated; change entropy out-of-selection), structure describes* —
everything structural reduces to size, the fix grammar is curl-specific, and centrality's
only live lead is the mid-size band. Repo #3 (openssl) carries every open question.

### Outcome (label) families in play
- **CVE-fix / CVE-introducing** — OSV GIT ranges (curl 186/137, nDPI 121/73)
- **Bug labels** — `Fixes #` / `Bug:` / `regression` (curl, 957 usable) — power the small bands CVEs can't
- **CWE families** — memory / cert-auth / info-leak / concurrency (specificity battery; needs repo #3)
- **Wave-1 classes** — reverts, follow-ups (instrument sanity)
- **First-CVE files** — pre-event standing vs age/size-matched clean files
- **Later fix commits** (gitgalaxy outcome pilot, #2720) — subject-labelled fix commits in a 24-month window after a pin, per file (precision ≈ 83%); 12 repos, many languages

------------------------------------------------------------------------

## 2. Register crosswalk — hypothesis → experiment → doc

Every registered hypothesis, the `tc#` experiment it belongs to, and the doc that
evaluates it. Verdicts are summarized here and authoritative in [`HYPOTHESES.md`](HYPOTHESES.md).

| id | correlate (short) | repo | tc# | verdict | doc |
|---|---|---|---|---|---|
| H1 | aggregate exposure ↓ on fix | curl | — (pilot) | ✗ | exposure_history_report.md |
| H2 | aggregate exposure ↑ on introduce | curl | — | ✗ | exposure_history_report.md |
| H3 | per-vector names carriers | curl | — | ✓ `safety_score` | exposure_history_report.md |
| D-H1 / D-H2 | function guard deficit | curl | — | ✗ degenerate | signal_anatomy.md |
| RW-H1 | exposure > LOC @20%-budget | curl | — | ✗ | rw_hypotheses.md |
| RW-H2 | **recidivism > static** | curl | tc#28 | **✓✓** | rw_hypotheses.md |
| W1-H1 | reverts are net-removal | curl | tc#1 | ✓ | wave1_hypotheses.md |
| W1-H2 | incomplete fixes thinner | curl | tc#1 | ✗ | wave1_hypotheses.md |
| W1-H3 | follow-ups carry grammar | curl | tc#1 | ✗ | wave1_hypotheses.md |
| IV-H1 | structure adds over size | curl | — | ✗ | incremental_value.md |
| HV-H1 | HCM variant clears size wall | curl | tc#24 | ✗ | hcm_variants.md |
| HV-H2 | best HCM beats LOC pooled | curl | tc#24 | ⚠ discounted | hcm_variants.md |
| C-H1 | small-file centrality > LOC | curl | tc#25 | ⚠ not evaluable | centrality_bands.md |
| C-H2 | centrality lift monotone w/ size | curl | tc#25 | suggestive | centrality_bands.md |
| B-H1 | small-file centrality (bug labels) | curl | tc#25 | ✗ | bh_eval.md |
| B-H2 | monotone lift shape (bug labels) | curl | tc#25 | ✗ (inverted-U) | bh_eval.md |
| B-H3 | **`HCM1_LD_30` selection-free** | curl | tc#24 | **✓** | bh_eval.md |
| G-H1 | grammar returns under floor | nDPI | — | ✗ | grammar_floor.md |
| G-H2 | grammar survives floor | curl | — | ✓ | grammar_floor.md |
| N-H1 | aggregate exposure (replicate) | nDPI | — | ✗ null-replicates | ndpi_exposure_report.md |
| N-H2 | introduce raises (replicate) | nDPI | — | ✗ null-replicates | ndpi_exposure_report.md |
| N-H3 | `safety_score` (replicate) | nDPI | — | ✗ fails | ndpi_exposure_report.md |
| N-GRAM | fix grammar (replicate) | nDPI | — | ✗ fails | ndpi_signal_anatomy.md |
| N-FIXSHAPE | fix-shaped signature (replicate) | nDPI | — | ✗ fails | ndpi_signal_anatomy.md |
| N-RW1 | exposure > LOC @budget (replicate) | nDPI | — | ✗ null-replicates | ndpi_rw.md |
| N-RW2 | **recidivism (replicate)** | nDPI | tc#28 | **✓✓** | ndpi_rw.md |
| N-FIRST | standing separates first-CVE | nDPI | tc#25 | ✓ (centrality) | ndpi_stage2.md |
| R2-H1 | danger density at equal length | nDPI | — | ✗ | ndpi_signal_anatomy.md |
| D-H1′ / D-H2′ | branch-per-danger guard | nDPI | — | ✗ | ndpi_stage2.md |
| S-H1 | memory ↔ danger cluster | curl held-out | tc#26 | ✗ | specificity_curl_heldout.md |
| S-H2 | cert/auth ↔ crypto/auth | curl held-out | tc#26 | ⚠ vocab dead | specificity_curl_heldout.md |
| S-H3 | info-leak ↔ io/api | curl held-out | tc#26 | ✗ | specificity_curl_heldout.md |
| S-H4 | concurrency ↔ sync/locks | repo #3 | tc#26 | ○ untestable on curl | — |
| S-H0 | the discriminant (diagonal?) | curl held-out | tc#26 | ✗ | specificity_curl_heldout.md |
| M-H1..M-H3 | multi-label signatures | curl | tc#1 | ○ pending | — |
| X-H1 | unpaired-allocation ↔ introduce | kernel harvest | tc#27 | ○ registered | keyword_pools_explore.md |
| X-H2 | fix-grammar gradient | openssl | tc#26 | ○ registered | keyword_pools_explore.md |
| DYN-H1 | per-file dynamism > LOC within size bands | nDPI, openssl | tc#41 | ✗ not supported (2026-11-06) | cen_hypotheses.md (DYN section) |
| DYN-H2 | dynamism rate ratio > 1 at equal size + evidence (pilot replication) | nDPI, openssl | tc#41 | ✓ SUPPORTED: 2.03 / 2.33, robust to finer strata | cen_hypotheses.md (DYN section) |
| AG-H1 | E1: ≥15% of PR-branch main-merge conflicts are generated-files-only (census, 10-11..17) | gitgalaxy | tc#46 | ○ registered | agents/e1-does-a-mechanical-merge-of-origin.md |
| tc#192 | E2: does running the area's CI repro line before the first push cut the send-back rate of a case or harness PR? (gitgalaxy#9179) | AG-H5, AG-H6 | open — registered 2026-11-30 |
| AG-H2 | E1: status-quo conflict latency exceeds projected tick latency (generated-only) | gitgalaxy | tc#46 | ○ registered | agents/e1-does-a-mechanical-merge-of-origin.md |
| AG-H3 | E1: `tick` clears tool-written conflicts correctly, 8/8 | gitgalaxy | tc#46 | ○ registered | agents/e1-does-a-mechanical-merge-of-origin.md |
| AG-H4 | E1: `tick`'s pattern is too broad (drops the PR's change on hand docs) | gitgalaxy | tc#46 | ○ registered | agents/e1-does-a-mechanical-merge-of-origin.md |
| AG-H5 | E2: not-sent-back rate higher with area repros before first push (`repro` vs `gates`, sign test) | gitgalaxy | tc#192 | not evaluable: 1 discordant pair of 6 (floor 6); R1 5/6 vs 4/6 | agents/e2-does-running-the-failing-check-s-result.md |
| AG-H6 | E2: `repro` arm's added cost per run below break-even B = $129 / N_reach | gitgalaxy | tc#192 | not evaluable: N_reach not counted; descriptive median delta +$5.21/run | agents/e2-does-running-the-failing-check-s-result.md |
| AG-H13 | E6: model-free `lane` clears snapshot-only conflicts as a correct clear, 8/8 (vs `worker`) | gitgalaxy | tc#197 | ✓ `lane` 8/8 correct clears (lower bound 0.688); `worker` 7/8 | agents/e6-would-a-mechanical-model-free-lane-result.md |
| AG-H14 | E6: >30% of conflict-only fix runs (2026-12-18..2027-01-17) conflict only in snapshot paths (census) | gitgalaxy | tc#197 | not yet scored: window open until 2027-01-17, scoring 2027-01-18 | agents/e6-would-a-mechanical-model-free-lane-result.md |
| AG-H15 | E7: Sonnet cleanup PROVED on >= 8 of 9 runs (cleanup needs no Opus) | gitgalaxy | tc#200 | ○ registered | agents/e7-which-model-and-arm-the-jobol-to-java-cleanup-needs.md |
| AG-H16 | E7: Opus blind PROVED on fewer runs than Sonnet cleanup (>= 2 of 9), or needs more proofs if equal | gitgalaxy | tc#200 | ○ registered | agents/e7-which-model-and-arm-the-jobol-to-java-cleanup-needs.md |
| AG-H17 | E7: Sonnet cleanup cheaper per program than Opus blind (paired sign test, 9 pairs, alpha 0.025) | gitgalaxy | tc#200 | ○ registered | agents/e7-which-model-and-arm-the-jobol-to-java-cleanup-needs.md |
| AG-H18 | E7: Sonnet cleanup needs fewer proofs (median) than Opus blind (sign test, alpha 0.025) | gitgalaxy | tc#200 | ○ registered | agents/e7-which-model-and-arm-the-jobol-to-java-cleanup-needs.md |
| AG-H19 | E7: a proved Sonnet cleanup run closes >= half the det-to-hand-target gap on runtime calls/100 lines (median) | gitgalaxy | tc#200 | ○ registered | agents/e7-which-model-and-arm-the-jobol-to-java-cleanup-needs.md |

------------------------------------------------------------------------

## 3. Open experiments (`tc#` roster)

Live experiments and engine gaps, from the `temporal-crucible` issue tracker. Each should
carry a `Register:` line naming its hypothesis ids (see § naming below).

| tc# | title | hypotheses | state |
|---|---|---|---|
| tc#26 | Repo #3: openssl fixed-side harvest (CHANGES parser + NVD CWE join) | S-H1..H4, S-H0, X-H2 | open — primary repo-3 |
| tc#27 | Repo-3 sleeper: kernel subsystem-scoped harvest (net/, fs/) | X-H1 | open — only gold-standard introduced-side |
| tc#28 | Function-grain recidivism — sharpen the strongest predictor | RW-H2, N-RW2 (follow-up) | open |
| tc#24 | Change-entropy (`HCM1_LD_30`) engine adoption + repo-3 replication | HV-*, B-H3 | open |
| tc#25 | Mid-band (49–108 LOC) centrality — pre-register for repo #3 | C-*, B-H1/2, N-FIRST | open |
| tc#37 | SYS/INT wave: risk as a system property (module-level, dispersion, interactions) | (new — register) | open |
| tc#32 | Train the classifier the dataset was built for: multivariate keyword importance | (new — register) | open |
| tc#33 | Net-REMOVE pools + pairing-deviation features | X-H1 sibling | open |
| tc#29 | Engine gap: process features ablated to zero — add history-enabled forward-prediction mode | (engine) | open |
| tc#3 | Panel analyses over the 219-release walk (trajectories, dwell-vs-exposure) | (exploratory) | open |
| tc#1 | Phase M: multi-label harvesters + M-H1..M-H3 | M-H1..M-H3, W1-* | open |
| tc#41 | DYN wave: per-file dynamism (`state_heat_triggers`) over size, from gitgalaxy#2720 | DYN-H1, DYN-H2 | open — registered 2026-10-23 |
| tc#46 | E1: does a mechanical tick-side merge clear conflicting PRs cheaper and sooner than a send-back worker? (gitgalaxy#6643) | AG-H1..AG-H4 | open — registered 2026-10-27 |
| tc#192 | E2: does running the area's CI repro line before the first push cut the send-back rate of a case or harness PR? (gitgalaxy#9179) | AG-H5, AG-H6 | open — registered 2026-11-30 (registration PR #193); result in this PR |
| tc#197 | E6: does a model-free merge-and-rebless lane clear golden-only conflicts as well as a worker fix run? (gitgalaxy#11308) | AG-H13, AG-H14 | open — registered 2026-12-17 (registration PR #198); AG-H13 resulted in this PR, AG-H14 scores 2027-01-18 |
| tc#200 | E7: which cell of the 2x2 does the Jobol-to-Java cleanup need? (gitgalaxy#10920) | AG-H15..AG-H19 | open — registered 2026-12-27 |

------------------------------------------------------------------------

## 4. Result-doc index

Each analysis write-up, one line. Confirmatory docs evaluate registered hypotheses;
exploratory docs claim no p-values and feed future registrations.

**Confirmatory (evaluate registered hypotheses)**
- `exposure_history_report.md` — H1/H2/H3, curl aggregate + per-vector deltas
- `signal_anatomy.md` — D-H1/D-H2, curl function-grain guard deficit
- `rw_hypotheses.md` — RW-H1/RW-H2, review-budget ranking (recidivism)
- `wave1_hypotheses.md` — W1-H1..H3, reverts/follow-ups
- `incremental_value.md` — IV-H1, structure-over-size
- `grammar_floor.md` — G-H1/G-H2, churn-floor de-confound of the grammar
- `hcm_variants.md` — HV-H1/HV-H2, 36-variant HCM sweep
- `centrality_bands.md` — C-H1/C-H2, PageRank by size band (CVE)
- `bh_eval.md` — B-H1..H3, bug-label expansion (HCM validates, small-file centrality dies)
- `ndpi_exposure_report.md` — N-H1/N-H2/N-H3, nDPI replication
- `ndpi_signal_anatomy.md` — N-GRAM/N-FIXSHAPE/R2-H1, nDPI grammar + density
- `ndpi_rw.md` — N-RW1/N-RW2, nDPI ranking
- `ndpi_stage2.md` — D-H1′/N-FIRST + equivalence CIs
- `specificity_curl_heldout.md` — S-H0..H3, held-out curl specificity battery
- `agents/e1-does-a-mechanical-merge-of-origin-result.md` — AG-H1..AG-H4, E1 replay: a mechanical merge of main drops the PR's change (AG-H3 ✗ 2/8, AG-H4 ✓ 4/4); census claims unscored
- `agents/e2-does-running-the-failing-check-s-result.md` — AG-H5, AG-H6, E2 replay: both not evaluable (1 discordant pair of 6; N_reach not counted); repro arm cost +$0.69 and +26 min per run, R1 5/6 vs 4/6
- `agents/e6-would-a-mechanical-model-free-lane-result.md` — AG-H13, AG-H14, E6 replay: AG-H13 ✓ (`lane` 8/8 correct clears, bound 0.688; `worker` 7/8); AG-H14 census not yet scored (window closes 2027-01-17)
- `agents/e7-which-model-and-arm-the-jobol-to-java-cleanup-needs.md` — AG-H15..AG-H19, E7 registration: Sonnet/Opus x cleanup/blind 2x2 on the Jobol-to-Java cleanup; registered, no arm has run

**Exploratory / survey (no verdicts; seed future registrations)**
- `keyword_pools_explore.md` — pairing-deviation pools → X-H1/X-H2
- `specificity_density_explore.md` — family-signal beyond size (density/length-matched)
- `walk_trajectories.md` — 219-release panel trajectories (tc#3)
- `centrality_bands.md` (mid-band cells) — repo-#3 candidate
- `repo2_survey.md` / `repo3_survey.md` — candidate-repo selection
- `class_signals.md` — per-class prevalence profiles (Phase-M precursor)
- `hcm_variants.md` (family pattern) — HCM design space
- `instrument_controls_forensics.md` — instrument audit (caught gitgalaxy#2988)
- `bh_eval.md` (mid-band cells) — exploratory context outside the registered family
- gitgalaxy [`docs/research/outcome_label_pilot.md`](https://github.com/squid-protocol/gitgalaxy/blob/main/docs/research/outcome_label_pilot.md) — the outcome-label pilot (#2720): language strictness and per-file dynamism vs later fix commits, Mantel-Haenszel at equal size + evidence; not pre-registered, so exploratory here → DYN-H1/DYN-H2
- `agent_selfscan_ab_explore.md` — the gitgalaxy#4479 self-scan DB A/B (agent cost and fix quality, 5 pairs), logged with the rubric's gaps → AG-H1..H3 proposed (quality-first historical replay)
- `fix_radius_orchestrators.md` — call-graph position vs fix history, 30 repos in C / Go / Java (fan-out and orchestrators, betweenness and PageRank vs size, fan-in, the fix radius against repo-wide and directory-matched nulls); informal pre-registration, unaudited keyword label, any-commit control; scripts in `tools/fixgraph/`; gitgalaxy#8955-#8958
- `hubsec_hypotheses.md` — registration: do CVE fixes land in hub-hosting files in 11 unseen C and C++ projects? scripts `tools/hubsec_units.py`, `tools/hubsec_power.py`
- `hubsec.md` — HUBSEC-H1 scored: not detected, OR 0.83 [0.61, 1.14] in 7 projects; script `tools/hubsec_eval.py`
- `curl_recheck_calls.md` — the curl part of CGT, CGN, CGK and the orchestrator study re-measured with a newer engine (same snapshots, both fix labels); exploratory, no verdict moves; script `tools/curl_recheck_calls.py`
- `curl_recheck_shape.md` — the curl part of LIFE, SIG, SFS, LAT-M, LAT-F, GR, FORT-V and FIXK re-measured with the same newer engine; exploratory, no verdict moves; script `tools/curl_recheck_shape.py`

------------------------------------------------------------------------

## 5. Naming convention (use this for the repo-#3 wave)

The register grew batch-by-batch, so prefixes historically encoded *which batch*
(`N-` = nDPI, `B-` = bug-label, `W1-` = wave 1). Going forward, keep it consistent:

- **`<SCOPE>-H<n>`** for a confirmatory claim: `<SCOPE>` = the repo/wave it's registered
  *for* (`O-` = openssl/repo-3, `K-` = kernel harvest, `SYS-` = the tc#37 system wave).
- **`<SCOPE>-<NAME>`** (word, not `H<n>`) for a *named* test that isn't a numbered
  hypothesis in a family — as with `N-GRAM`, `N-FIXSHAPE`, `N-FIRST`.
- **`AG-H<n>`** for an *agent* experiment (does a tool, brief or setting change how well or how cheaply an AI agent
  fixes issues?). These are run by churn's experiment lane, designed from
  [`_agent_experiment_template.md`](_agent_experiment_template.md), registered as `docs/agents/<id>-<slug>.md` and
  resulted in `docs/agents/<id>-<slug>-result.md`, in two separate PRs. The precedent and its lessons:
  [`agent_selfscan_ab_explore.md`](agent_selfscan_ab_explore.md).
- A replication of an existing claim on a new repo keeps the **base name prefixed by the
  new scope** (curl `RW-H2` → nDPI `N-RW2` → openssl `O-RW2`), so a predictor's whole
  cross-repo history reads down one grep.
- Every registration lands in **three places, same session**: the epic comment
  (timestamp = the pre-registration proof), a `Register:` line on its `tc#` issue, and a
  row in [`HYPOTHESES.md`](HYPOTHESES.md). Then this index gets a row. Registration and
  verdict never ship in the same PR (see [`CONTRIBUTING.md`](../CONTRIBUTING.md)).

New confirmatory experiments start from [`_experiment_template.md`](_experiment_template.md).
