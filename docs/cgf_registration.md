# CGF: do call edges of different syntactic families carry change differently?

**Status: DRAFT, 2026-12-15. Not registered. No outcome has been computed for this question on any repository.**
Stage 0–2 of `docs/process/STUDY_SCAFFOLD.md` (claim, prior work, design). Before registration it needs: the
citation audit, the feasibility card (section 9), the synthetic runs of section 8, and the design reviews of
`docs/STUDY_CHECKLIST.md` item 15 (at least two, different models, reconciled in one dated amendment).

Programme: `docs/PROGRAMME_call_networks.md`, step 4 (joint-layer science) with a forward-validated
prediction arm. Motivating data: the GitGalaxy graph-shape census (gitgalaxy `docs/graph_shapes/pool_counts.json`,
965 repositories, 82.0M call and import sites, mined 2026-12-09), which holds syntax counts only and no outcomes.

## 1. The question

Every analysis in this repository has treated a call edge as one kind of thing. The census shows the edges are
not one kind: across languages, 48% of call sites are bare-name calls (`f()`), 28% receiver-qualified (`a.f()`),
4% chained (`a.f().g()`), 3% self-receiver (`self.f()`), 2% scoped or static (`X::f()`, `X.f()` on a type), and
2% constructor calls (`new X()`). The families plausibly mean different kinds of dependency: binding fixed at
compile time versus dispatch on an object, knowledge of one function versus knowledge of a chain of objects,
creation and lifecycle versus use.

**Claim, one sentence.** When a function's body changes, the functions that call it change afterwards at rates
that differ by the syntactic family of the call, after the caller's own activity, size, shared authorship,
history of co-change with the callee, number of call sites, and resolution confidence are held fixed.

**What would make a sceptic accept it.** Family contrasts whose intervals exclude 1 in the same direction in most
languages of a fresh panel, surviving null C (matched recently active non-callers) and the reverse-direction
control, with resolution restricted to confident edges.

**What would make a sceptic reject it.** Contrasts that vanish under null C or appear equally in the reverse
direction (shared activity, not transmission); contrasts that track resolution step rather than family; or no
improvement in out-of-time prediction once pair co-change history is in the model.

**Why it is worth asking (owner, 2026-12-15).** Call graphs have mattered in twin analyses and in predicting
follow-up bugs; a typed edge could add depth to both. The question is also descriptive: are hubs one kind?

## 2. What was already seen when this was written

- The census distribution above (syntax counts per language; no outcomes). The pool repositories are therefore
  not burned for outcome questions by this study, but their syntax mix was seen.
- In this repository (summaries from `docs/`, origin/main `bf34dfb`):
  - **Ripple along calls mostly reduces to hot spots.** Fix radius (`fix_radius_orchestrators.md`): 2–18x against
    a repo-wide null, about 1.5x against a directory-matched null; null C never run. Repair radius on GitGalaxy's
    own history (`self_evolution/repair_radius_variants_results.md`): 1.91x random, 1.29x file-mates, about 0.88x
    against null C (recently fix-touched functions); only same-day follow-ups kept an excess (1.21).
  - **Fan-in as a change cost** (same doc): a touched function with 30+ callers drags a mean of 5.5 callers in
    curl, median 0 — heavy-tailed, so a pooled edge average hides most of the action.
  - **Network terms survive size and churn** at the file-year grain: CGR-M1 rewired 1.42, coupled 1.60, cycle
    1.38 (`cgr.md`); with authors and co-change (CEIL, exploratory) 1.29 / 1.49 / 1.31, authors 2.06.
  - **Omission of co-change partners does not predict regressions** (REG ✗).
  - **Centrality as a fix predictor is closed** (CEN-H1/H2 ✗, MOD-1: in-degree loses to LOC in 31/37).
  - **No study has typed call edges by syntax**, and none has used call sites per file pair (CGN-C3 counts distinct
    partners).
  - **Resolution differs by family's likely carriers:** unresolved `receiver`-step calls dominate Java, Go and
    Python (~42k in commons-lang, none in libgit2; `laws_coverage.md`); `CONFIDENT_STEPS` excludes receiver, tie
    and nearest (`tools/laws_net.py`).
- Repositories seen for call-graph questions, all excluded from the confirmatory draw (section 6): the CGT five,
  the CGR eight, the fix-radius thirty, the MOD-1/SA3 forty-six, the TURN thirteen, ACC's commons-io, and the
  LAWS seated twenty.

## 3. Prior work

**Citations below are not yet audited** (scaffold stage 0: a second model opens each source and marks it "can be
relied on" or not). Each line says what the study is understood to have found and how CGF relates to it.

| work | understood finding | CGF relation |
|---|---|---|
| Hassan & Holt 2004, ICSM, "Predicting change propagation in software systems" | compared propagation heuristics (call/use/define dependencies, historical co-change, code layout, developer); historical co-change outperformed static dependency | CGF types the static dependency, and includes pair co-change history as a competitor (H6) |
| Zimmermann, Weißgerber, Diehl, Zeller 2004/2005, ICSE / TSE (ROSE) | co-change history mined into rules predicts files changed together | the history baseline H6 must beat |
| Gall, Hajek, Jazayeri 1998, ICSM | logical coupling from release history | as above |
| Briand, Daly, Wüst 1999, TSE, unified coupling framework; Briand, Wüst, Lounis 1999, ICSM, coupling for impact analysis | coupling types (method invocation, attribute, inheritance) differ; some predict ripple | closest typed-coupling ancestor; CGF's families are syntactic, not semantic, and language-general |
| Geipel & Schweitzer 2012, TSE, "The link between dependency and cochange" | dependency raises co-change probability, but most co-change is not along dependencies | the base rate CGF's per-family rates sit on |
| Oliva & Gerosa 2015, ISSRE, structural dependencies and change propagation | structural dependencies explain a minority of co-change | as above |
| Lieberherr, Holland, Riel 1988/89, Law of Demeter | chained calls couple a caller to object structure | motivates H3 |
| Zimmermann & Nagappan 2008, ICSE, network measures and defects | network metrics predict defects (Windows) | programme rule: fix-prediction claims only as forward-validated replications (H6, H8) |

Literature gap the CGF claim relies on, to be checked by the audit: no published study found that compares change
or fix transmission across syntactic call families in many languages.

## 4. Instruments and units, fixed now

- **Engine.** One pinned GitGalaxy commit for every snapshot (named at registration), scanned with history off
  (`GITGALAXY_DISABLE_GIT_HISTORY=1`), as in CGR.
- **Edges.** `fcall_data` rows with `kind='call'`, cross-file only (caller file ≠ callee file), resolution step in
  `CONFIDENT_STEPS`. Each row is one call site.
- **Family of a site.** The family function of gitgalaxy `tests/tools/call_graph_resolution.py::shape_family`,
  frozen by commit at registration and copied into `tools/` with its tests, applied to the site's source line.
  Six registered families: `bare-name-call`, `receiver-qualified-call`, `self-receiver-call`, `chained-call`,
  `scoped-call`, `constructor-call`. All other families pool as `other`; `callee-not-written` sites are dropped
  (the line does not name the callee, so the family is unknown). Feasibility gate: `fcall_data` must carry the
  site line for every row; if it does not, the study stops here (section 9).
- **Edge (unit of analysis).** A directed function pair (caller function → callee function) at a snapshot. A pair
  with sites of several families carries the **set**; primary analysis uses pairs with one family (single-family
  pairs), mixed pairs are a sensitivity. **Multiplicity** = number of call sites in the pair.
- **Snapshots.** Quarterly, first-parent; the graph of snapshot *s* is used only for events in the quarter after
  *s*, so every edge is fixed before any outcome it predicts.
- **Callee change event.** A commit in the quarter after *s* whose diff overlaps the callee function's span at the
  commit's parent (function spans from the engine at the nearest earlier snapshot, shifted through intervening
  diffs; feasibility reports the share of events placed). Excluded: commits that touch more than 50 unit files or
  over the repo's 99th percentile of touched files (sweeps, reformatting, licence headers; checklist item 8), bot
  authors, merges in non-merge-workflow repos (item 3).
- **Function identity across the window.** File path plus function name, renames followed with `git diff -M`
  inside the window. Windows are at most 90 days; TURN found survivors mostly frozen and monthly chains equal to
  yearly jumps for 98% of functions, so name identity is adequate at this horizon (sensitivity: drop events whose
  caller file was renamed in the window).

## 5. Outcomes, fixed now

- **O1, same-commit ripple.** The caller function's span is changed by the same commit as the callee event.
- **O2, lagged ripple.** The caller function changes in a later commit within 1–90 days, by any author, and did not
  change in the event commit.
- **O3, fix follow-up (secondary).** Callee event is a fix-labelled commit (v3c label) and the caller function is
  touched by a fix-labelled commit within 1–90 days. Only in repos whose v3c precision is ≥ 0.70 on the label card
  (`tools/label_card.py --assert`); else O3 is not computed for that repo, listed with the reason.

O1 and O2 use no labels (the fix-radius study found its "fix" excess was general change-proneness; a label-free
outcome is primary so that the label problem cannot decide the result).

## 6. Repositories

- **Fresh draw, by rule, before any scan.** Six languages with family variety in the census: Java, Python, Go,
  TypeScript, C++, Rust (C is excluded from the primary: 87% of its sites are bare-name calls, so contrasts would
  be unpowered; it is an exploratory row). Six repositories per language, drawn by seeded random order (seed fixed
  at registration) from the gitgalaxy-data pool, filtered by: ≥ 5 years of history, ≥ 20 distinct authors in the
  last 5 years, ≥ 200 unit files, not vendored or a fixture repo (defect 29), not on any seen list of section 2,
  scan completeness ≥ 0.90 (item 4), and per-language instrument check (item 5: ≥ 50% of unit files with an
  inbound confident call). The draw continues down the order until six pass or the pool is exhausted; every
  rejection is listed with its own reason (item 17).
- **Window.** The last five full years before the registration date, quarterly.
- **Development set (tools and simulator calibration only, never confirmatory):** one already-seen repository per
  language — commons-lang (Java), sphinx (Python), prometheus (Go), ripgrep (Rust), and one each of TypeScript
  and C++ from the fix-radius thirty or TURN lists. Results on it are reported as development, apart.

## 7. Statistic, hypotheses and reading rules

### Primary model

For each callee change event *e*, the risk set is every function that calls the callee by a confident cross-file
edge at the snapshot (the event's callers). A **conditional logistic regression stratified by event** estimates,
for O1 and O2 separately:

`outcome ~ family (reference: bare-name) + log(multiplicity) + caller log LOC + caller changes in prior 90 days
+ caller fix touches in prior 365 days + shared author (any author touched both caller and callee files in prior
90 days) + pair co-change count in prior 365 days + resolution step tier`

Stratifying by event holds the callee, the commit, the time and the repo fixed: families are compared among the
callers of the same changed function. Estimated per repository; pooled per language and across languages by a
random-effects meta-analysis, always printed beside the count of repositories on each side of 1 (item 12).
Inference by cluster bootstrap over callee functions within repo (2,000 resamples). Multiple comparisons:
Holm across the registered contrasts within each outcome.

### Registered hypotheses

| id | claim | test | supported if |
|---|---|---|---|
| CGF-H1 | transmission differs by family (O2) | likelihood-ratio test of the family block, pooled, plus per-language | LR p < 0.01 pooled **and** the family block is significant at 0.05 in ≥ 4 of 6 languages |
| CGF-H2 | constructor-call edges transmit more than bare-name edges (O2) | OR(constructor / bare) | pooled 95% CI wholly > 1 and ≥ 4 of 6 languages point estimate > 1 |
| CGF-H3 | chained-call edges transmit more than receiver-qualified edges (O2) | OR(chained / receiver-qualified) | as H2 |
| CGF-H4 | the H1–H3 pattern holds at O1 (same commit) | same model on O1 | as H1–H3; differences between O1 and O2 are reported, not read |
| CGF-H5 | family edges beat matched non-edges only for some families (null C) | per family: linked callers vs matched non-callers (same directory, caller changes in prior 90 days within ±1 band, LOC band) | per-family rate ratio CI wholly > 1 for at least one family **and** the H1 contrast survives inside the linked set |
| CGF-H6 | family adds to history in forward prediction | train on years 1–3, test on years 4–5: AUC of the model with family minus the model without (all else equal, including pair co-change) | ΔAUC 95% CI wholly > 0 pooled; equivalence bound δ = 0.005 for a null reading (TOST) |
| CGF-H7 | (secondary, O3) the H1 pattern holds for fix follow-ups | H1 test on O3, only in label-card-passing repos | as H1, with ≥ 3 qualifying repos per included language; otherwise "not testable" |

Directions not registered (scoped vs bare, self-receiver vs bare, other) are reported two-sided and exploratory.

### Descriptive (no outcome): hub composition

**CGF-D1.** For callee functions in the top 5% of confident cross-file in-degree per repo (hubs), the share of
inbound sites per family, against non-hubs, per language. Answers "are hubs one kind?". Being outcome-free, D1
is also computed on the development set and may be computed on the census pool; nothing is inferred from it.
Exploratory follow-up only: whether a hub's inbound mix moderates its O2 ripple.

### Reading rules

- Directional claims: supported only if the CI is wholly on the predicted side; the other side is
  "contradicted"; a CI including 1 is "not detected", never "no effect" (item 9).
- If H1 is supported but H5 fails for every family, the reading is **"families differ, but no family transmits
  beyond hot-spot recurrence"**, and no propagation claim is made.
- If H1–H3 are supported only when receiver-step edges are included (sensitivity S2), the reading is **"not robust
  to resolution"**.
- If the reverse-direction control (section 8) shows the same family contrasts at comparable size, the reading is
  **"shared activity, not transmission"**.
- If H6's ΔAUC is not detected, structural typing "describes, does not predict", consistent with programme
  standing; H1–H5 readings stand on their own.

## 8. Controls

**Negative.**
1. **Family permutation within event** (500 permutations): the family block must read as null at the nominal rate.
2. **Reverse direction:** caller-change events with callee as outcome, same model. Transmission should be
   asymmetric; symmetric contrasts mean shared activity.
3. **Null C (H5):** matched recently active non-callers, the control that dissolved the repair-radius result.
4. **Non-structural attribute:** a family label drawn from the call site's line-length tercile instead of syntax
   must read null in the model (it shares the "line-level property" confound, not the dependency).

**Positive.**
1. **Synthetic histories** (simulator in `sim/`): real event and risk-set structure from the development set, with
   outcomes redrawn under (a) no effect, (b) only caller activity, (c) only size, (d) only shared authorship,
   (e) planted family ORs of 1.2, 1.5, 2.0. Every statistic, gate and control runs on all of them before any real
   outcome is read (defects 13, 25, 51); recovery rates and false-call rates are reported.
2. **Known mechanism on real data:** in statically typed repos (Java, Go, Rust, C++, TypeScript), callee events
   that change the callee's parameter count must produce elevated O1 for callers of every family. If not, the
   instrument is blind and the study stops.

## 9. Feasibility card, computed before freezing (stage 1)

Per drawn repository, computed and not typed: confident cross-file edges per family; share of rows with a site
line; share of callee events placed on a function; events per quarter; callers per event; single-family pair
share; receiver-step share; O1 and O2 base rates **with outcomes withheld from the author** (a job writes the
counts only); label-card precision for O3. **Power** (stage 1 exit): the smallest OR per registered contrast the
design can detect at 80%, from the simulator under the drawn repos' event structure. A contrast whose detectable
OR exceeds 1.5 is dropped before registration, with its reason.

## 10. Sensitivities, declared now (reported, never gating unless named)

- S1 mixed-family pairs included (family set as indicators).
- S2 receiver/tie/nearest-step edges included. **Gating** for the "not robust to resolution" reading.
- S3 file-level grain (caller file changes, families aggregated as counts).
- S4 windows of 30 and 180 days.
- S5 drop events whose caller file was renamed in the window.
- S6 merge-workflow-removed (item 3).
- S7 C added as a seventh language.
- S8 fresh-repos-only is the primary by construction; the development set is printed beside it (item 11).

## 11. Checklist answers (`docs/STUDY_CHECKLIST.md`)

1. Only unit files' functions are callers or callees. 2. O1/O2 have no label; O3 only where the label card passes.
3. Merges as unit where merge share ≥ 0.30; S6. 4. Scan completeness ≥ 0.90 per snapshot. 5. Per-language
inbound-call share; C excluded from primary. 6. Language by unit files. 7. 1st-percentile commit date; window
recorded. 8. Sweep exclusion; largest event commit share reported. 9. Directional reading rules above.
10. Power from the feasibility card. 11. Confirmatory set is fresh; development printed apart. 12. Per-repo
estimates with intervals and side counts. 13. Size enters as a covariate and the question is "adds", not
"replaces". 14. Sensitivities and reading rules above. 15. Two or more independent design reviews before tools.
16. Amendments dated. 17. Every exclusion listed with its own reason. 18. Family tagging is an opt-in tool, and
shared tools gain switches, not edits.

## 12. What a result will and will not license

- **Will:** whether, in six languages on a fresh panel, callers linked by different syntactic families change at
  different rates after their callee changes, beyond activity, size, authorship, pair history and resolution; and
  whether that typing improves forward prediction over history.
- **Will not:** any semantic claim about why (families are syntax); any claim about dynamic or unresolved calls
  (they are out of the instrument by construction); any claim about C; any bug-prediction claim beyond H6/H7's
  forward test; any engine change. A weighted call graph in GitGalaxy is a separate decision after the result.

## 13. Not in this registration

Import edges; callback or closure context (a miner feature, not a family); function-pointer and reflection calls;
twin-analysis or follow-up-bug pipelines using typed edges (follow-ups after a result).
