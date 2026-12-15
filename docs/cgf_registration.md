# CGF: do callers linked by different kinds of call change differently after their callee changes?

**Status: DRAFT 2, 2026-12-15. Not registered. No outcome has been computed for this question on any repository.**
Draft 2 is regenerated (not amended) from draft 1 (`224c2f4`) after design review 1
(`docs/cgf_reviews/review1_agy.md`); the disposition of every finding is in `docs/cgf_reviews/response1.md`.
Before registration it still needs: design review 2 (different model) and a dated reconciliation
(`docs/STUDY_CHECKLIST.md` item 15), the citation audit, the feasibility card (section 10), and every statistic,
gate, control and reading rule run on the simulator (section 9).

Programme: `docs/PROGRAMME_call_networks.md`, step 4 (joint-layer science), with a forward-prediction arm.

## 1. The question

Every analysis here has treated a call edge as one kind of thing. The GitGalaxy graph-shape census
(gitgalaxy `docs/graph_shapes/pool_counts.json`; 965 repositories, 74.4M call sites, mined 2026-12-09; syntax
counts only, no outcomes) shows the call sites are not one kind. As shares of call sites: bare-name 53.0%,
receiver-qualified 30.4%, chained 4.5%, self-receiver 3.1%, `::`-scoped 2.4%, `new` constructor 1.5%, other 4.9%.
Several of these shares are zero in whole languages by construction of the classifier (constructor = `new` only;
scoped = `::` only), so families are **syntactic and language-bound**, not semantic.

**Claim, one sentence.** Among the callers of the same function, after that function's body changes, callers
that reach it through a call that binds by object (a variable receiver) change afterwards less often than callers
that bind statically (a bare or module-qualified name), and callers that reach it through a chain or through
inheritance (`self`/`this` to an inherited method) change more often than object-receiver callers — after
directory distance, inheritance, the caller's activity, size, fan-out, authorship, pair change history and
resolution confidence are held fixed.

**What would make a sceptic accept it.** The three directional contrasts (section 7) with Holm-adjusted intervals
on the predicted side, in most qualifying languages of a fresh panel, surviving the matched-non-caller control
for the families each contrast names, asymmetric under the reverse-direction control, and not reversed when
lower-confidence resolutions are added.

**What would make a sceptic reject it.** Contrasts that vanish under matched non-callers or appear equally in
reverse; contrasts that move with resolution confidence; contrasts carried by one language or by directory
distance; or no gain in out-of-time prediction over change history.

**Why ask (owner, 2026-12-15).** Call graphs have mattered in twin analyses and in predicting follow-up bugs;
typed edges could add depth to both; and "are hubs one kind?" is worth knowing descriptively.

## 2. What was already seen when this was written

- The census above (syntax counts per language; no outcomes). Pool repositories are not burned for outcomes by
  it, but their syntax mix was seen.
- In this repository (origin/main `bf34dfb`):
  - **Ripple along calls mostly reduces to hot spots.** `fix_radius_orchestrators.md`: fix radius within 2 hops
    2–18x against a repo-wide null, about 1.5x against a directory-matched null; the stronger null never run.
    `self_evolution/repair_radius_variants_results.md` (GitGalaxy's own history): successive fixes within 2
    undirected hops 1.91x against a random same-size function, 1.29x against file-mates, about 0.88x against null
    C (recently fix-touched functions); only follow-ups at lag ≤ 2 days kept an excess (1.21).
  - **Fan-in as a change cost** (`fix_radius_orchestrators.md` §2): when a function with 30+ callers is touched,
    the mean number of its callers changed **in the same commit** is 5.5 (curl), 5.1 (redis), 0.9 (openssl); the
    median for 10+ callers is 0. Heavy-tailed: an average over edges hides most of the action.
  - **Fan-out is change-prone:** high fan-out functions change 10–25% more than size predicts, label-free (same doc).
  - **Network terms survive size and churn** at file-year grain (CGR-M1: rewired 1.42, coupled 1.60, cycle 1.38;
    exploratory CEIL with authors and co-change: 1.29 / 1.49 / 1.31, authors 2.06); both used v1 keyword labels.
  - **REG:** co-change omission vs regressions, REG-H1 not supported (inconclusive), REG-H2 replicated null.
  - **Centrality as a fix predictor is closed** (CEN-H1/H2 ✗; MOD-1 in-degree loses to LOC in 31 of 37).
  - **No study has typed call edges by syntax**; none has used call sites per pair (CGN-C3 counts distinct partners).
  - **Identity:** TURN (`turn_closeout.md`): path-and-name identity overcounts function deaths by 28–463% against
    lineage identity; the lineage ledger's quarterly chain and a direct four-year jump disagree 0–2%.
  - **Resolution:** unresolved `receiver`-step calls dominate Java, Go and Python (`laws_coverage.md`; the count
    includes non-unit files).
- Repositories seen for call-graph questions, excluded from the confirmatory draw: the CGT five, the CGR eight,
  the fix-radius thirty, the MOD-1/SA3 forty-six, the TURN thirteen, ACC's commons-io, the LAWS seated twenty,
  GitGalaxy itself, and every repository in the ACC/`call_graph_resolution.py` corpora.

## 3. Prior work

**Not yet audited** (scaffold stage 0). Review 1 flagged the Law of Demeter citation; corrected below.

| work | understood finding | CGF relation |
|---|---|---|
| Hassan & Holt 2004, ICSM, "Predicting change propagation in software systems" | historical co-change beat static dependency heuristics (call/use/define) for propagation | pair co-change is a covariate and the H4 baseline |
| Zimmermann, Weißgerber, Diehl, Zeller 2004 ICSE / 2005 TSE (ROSE) | co-change rules at file and entity grain predict co-changed entities | as above |
| Gall, Hajek, Jazayeri 1998, ICSM | logical coupling from release history | as above |
| Briand, Daly, Wüst 1999, TSE (unified coupling framework); Briand, Wüst, Lounis 1999, ICSM (coupling for impact analysis) | typed OO coupling measures; some predict ripple | closest typed-coupling ancestor; must be distinguished in the gap claim |
| Geipel & Schweitzer 2012, TSE, "The link between dependency and cochange" | dependency raises co-change probability; much co-change is not along dependencies | base rates |
| Oliva & Gerosa 2015 (venue to verify) | structural dependencies explain a minority of co-change | base rates |
| Lieberherr, Holland, Riel 1988, OOPSLA; Lieberherr & Holland 1989, IEEE Software | Law of Demeter: chained calls couple a caller to object structure | motivates H2 |
| Mikhajlov & Sekerinski 1998, ECOOP, fragile base class | changes in a base class break subclasses that call inherited methods | motivates H3 |
| Zimmermann & Nagappan 2008, ICSE; Premraj & Herzig 2011, ESEM | network measures and defects; the replication found network metrics no better than code metrics | programme rule: prediction claims only forward-validated (H4) |

Gap the claim relies on, to be checked by the audit: no published comparison of change transmission across
syntactic call kinds within the same callee, in many languages.

## 4. Instruments and units, fixed now

- **Engine.** One pinned GitGalaxy commit (named at registration), history off, quarterly first-parent snapshots.
  Graph edges = `fcall_data` rows, `kind='call'`, cross-file, with `step` in the pinned engine's confident set,
  named at registration as an explicit tuple (today `tools/laws_net.py:34`: class, qualified, typed, file, import,
  unique, proximate). `fcall_data` holds one row per (caller function, callee name) and **no site line**.
- **Call sites.** The tree-sitter extractors of gitgalaxy `tests/tools/graph_shape_miner.py` (frozen by commit,
  copied into `tools/` with their tests), run on the same snapshot: every call node with its byte span, line and
  shape key. The **callee token** is read from the span (the last identifier before the argument list). A site
  joins an edge when its line lies inside the caller function's span and its callee token equals the edge's
  callee name. Feasibility reports the joined share of edges and of sites, per language.
- **Call kinds (the predictor).** From the AST shape, not a line regex (multiline chains are chains):
  - `static`: bare-name calls, and receiver-qualified calls whose qualifier is a module, package or namespace
    name imported or declared in the caller's file (`pkg.F()`, `mod.f()`, `Ns::f()`, `Type.staticM()` where the
    engine resolved the qualifier to a type, not a variable).
  - `object`: receiver-qualified calls whose receiver is a variable, field or parameter.
  - `chained`: the receiver is itself a call result (`a.b().f()`), any line layout.
  - `inherited`: `self.`/`this.`/`super.`/bare calls whose callee is a method of an ancestor class of the
    caller's class defined in another file (`class_data.inheritance_parents`).
  - Out of the contrasts: `new` constructor calls (a constructor is a different callee, not a different way of
    calling the same callee; review 1 F2), and all other shapes. Constructor callees are an exploratory row.
  Assignment rules are unit-tested per language on catalog fixtures before any repository is scanned.
- **Edge.** A directed function pair at a snapshot. **Multiplicity** = joined sites in the pair. Primary uses pairs
  whose sites are all one kind; mixed pairs are sensitivity S1.
- **Function identity.** The lineage ledger (structural-fingerprint-scanner, branch `ledger`, pinned) maps
  functions across snapshots; within a quarter, identity is (path, class, name, signature where the language
  overloads). Spans are exact: for every touched file, the blob at the commit's parent is parsed with the same
  grammar and function spans read from the AST (no span shifting).
- **Callee event.** A first-parent commit in the quarter after snapshot *s* (merge commits are the unit in
  merge-workflow repos, merge share ≥ 0.30) whose diff changes lines inside the callee's **body** and not its
  declaration (name, parameter list, return type). Commits that change the declaration form a separate
  signature-event set (positive control, section 9). Excluded: commits touching more than 50 unit files or more
  than the 99th percentile of unit files touched among that repo's first-parent commits in the window; authors
  matching the registered bot rule (`[bot]` suffix, a registered list of bot accounts, and accounts whose commits
  are ≥ 95% automated-message subjects — the rule is fixed with its tests at registration); the exclusion counts
  are reported per repo.

## 5. Outcomes, fixed now (no fix labels anywhere in this registration)

- **O1, simultaneous co-change.** The caller's body or declaration changes in the event commit. Read as
  co-change, not as direction.
- **O2, lagged change.** The caller changes in a first-parent commit 1–90 days after the event and not in the event
  commit.

Fix-labelled outcomes and covariates are out: no fresh repository can pass `tools/label_card.py --assert` without
a hand audit of 25–30 commits each (review 1 F5). A fix arm is a follow-up registration after an audit is budgeted.

## 6. Repositories

- **Languages, by a registered order:** Java, Python, TypeScript (`.ts`/`.tsx` only; an opt-in `typescript` entry
  in `tools/laws_units.py`), Go, C#, Rust, Kotlin, C++ (opt-in repo-level `.h` rule: `.h` is C++ when the
  repository's unit files are mostly C++), PHP. The first six languages that reach **≥ 4 qualifying
  repositories** form the panel; at most 6 per language. A language below 4 does not vote.
- **Draw:** seeded random order (seed fixed at registration) over the gitgalaxy-data pool, filtered by ≥ 5 years of
  history, ≥ 20 distinct authors in the last 5 years, ≥ 200 unit files, not vendored or fixture repos, not on any
  seen list (section 2), scan completeness ≥ 0.90, ≥ 50% of unit files with an inbound confident call, and joined
  site share ≥ 0.80. Every rejection is listed with its own reason. **The qualifying counts per language are
  computed before freezing** (stage 1), so the panel is known before the design is finalised around it.
- **Window:** the last five full years before registration, quarterly.
- **Development set** (tools, simulator calibration and positive control 2 only; never confirmatory): commons-lang
  (Java), sphinx (Python), prometheus (Go), ripgrep (Rust), plus one TypeScript and one C# repository from the
  seen lists, named at registration.

## 7. Model, hypotheses and reading rules

### Primary model (per repository, per outcome)

Conditional logistic regression stratified by callee event; the risk set is every confident cross-file caller of
the callee at the snapshot with a single-kind edge. Kind enters as indicators (reference `static`). Covariates:

- same directory as the callee (0/1) and path distance (directory hops);
- caller class descends from the callee's class (0/1);
- log1p(caller LOC); log1p(caller fan-out, distinct callees);
- caller changes in prior 90 days: (> 0) indicator + log1p(count); same for prior 365 days;
- event author changed the caller in prior 90 days (0/1); any shared author of the two files in prior 90 days (0/1);
- file-pair co-change commits in prior 365 days: (> 0) + log1p; function-pair co-change in prior 365 days (0/1);
- log1p(multiplicity); resolution step as indicators (class, qualified, typed, file, import, unique, proximate),
  with collinearity against kind reported in the feasibility card; a step level collinear with a kind inside
  strata (variance inflation > 10) is merged with its neighbour by a registered merge order.

**Inference:** multiway cluster-robust variance over callee function, caller function and event commit
(Cameron–Gelbach–Miller), accepted only if it holds ≤ 5% type I error on the simulator's shared-caller null
(section 9); otherwise a graph block bootstrap over connected components of the bipartite caller–callee graph,
qualified the same way. **Pooling:** per language and across languages by random-effects meta-analysis of the
per-repo log-ORs, always printed with the count of repositories on each side of 1.

### Registered hypotheses (all on O2; Holm across H1–H3)

| id | contrast | supported if |
|---|---|---|
| CGF-H1 | OR(object / static) < 1 | Holm-adjusted pooled CI wholly < 1, and point estimate < 1 in ≥ two-thirds of voting languages |
| CGF-H2 | OR(chained / object) > 1 | Holm-adjusted pooled CI wholly > 1, and > 1 in ≥ two-thirds of voting languages |
| CGF-H3 | OR(inherited / object) > 1 | as H2 |
| CGF-H4 | kind adds to history in forward prediction | see below |

Each of H1–H3 is "supported", "contradicted" (CI wholly on the other side) or "not detected" (item 9). A
contrast whose minimum detectable OR (section 10) exceeds 1.5 is removed before registration with its reason.

**O1** runs the same contrasts, reported as co-change, not read for direction and not gating.

**CGF-H4 (forward prediction).** Outcome O2. Per repository, fit the conditional logit on events in years 1–3,
leave a 90-day embargo, test on events in years 4–5 whose outcome window ends inside year 5. Metric: the mean
within-event c-statistic (concordance of the linear predictor among callers of the same event, over events with
both outcomes), model with kind minus model without, everything else equal. Interval by the section-7 cluster
method on the test events; pooled by random effects. Reading: **useful** if the 95% CI is wholly > 0 and the
point estimate ≥ 0.005; **non-zero but negligible** if the CI is wholly > 0 and the point estimate < 0.005;
**equivalent to none** if the 90% CI lies within ±0.005; otherwise **not detected**.

### Controls that gate a reading

- **Matched non-callers (null C), per contrast.** For each event and each linked caller, up to 3 non-callers from
  the **caller's** directory (not the callee's file, not unresolved or ambiguous callers of the callee), matched
  exactly on prior-90-day change (0 vs > 0) and within log2 bins of count, LOC and fan-out, and on event-author
  prior touch. Rate ratio linked/matched per kind, Holm across kinds. A propagation reading for a contrast needs
  **the higher-transmitting kind of that contrast** to beat its matched non-callers with an adjusted CI wholly
  > 1 in ≥ two-thirds of voting languages. Unmatched shares are reported; the matcher is calibrated on the
  simulator under activity + fan-out only (section 9) before freezing.
- **Reverse direction (O2 only).** Caller body events, outcome = the callee changes 1–90 days later, same model
  plus callee LOC, callee fan-in and callee prior activity. The decision statistic per contrast is
  log OR(forward) − log OR(reverse) with a cluster interval; "asymmetric" needs it wholly on the predicted side.
- **Resolution.** Sensitivity S2 adds receiver, tie, nearest, unseen and overload steps.

### Reading rules (complete table to be generated in `spec.md` and every cell run on the simulator)

1. A contrast supported in the primary but whose null C requirement fails: **"kinds differ, but no transmission
   beyond hot-spot recurrence"** for that contrast.
2. Supported but not asymmetric: **"shared activity, not transmission"**.
3. Primary and S2 give different verdicts, in either direction: **"not robust to resolution"**.
4. Supported only in fewer than two-thirds of voting languages, or with one language holding more than half the
   meta-analytic weight: **"language-specific"**, naming the languages.
5. Only a contrast that is supported and passes 1–4 is reported as **"supported: transmission differs by call kind"**.

### Descriptive (no outcome)

**CGF-D1, hub composition.** Callee functions in the top 5% of confident cross-file in-degree per repo (ties at
the cut included; functions under 3 lines excluded): inbound share per kind against non-hubs, per language.
Outcome-free, so it may also be computed on the development set and on the census pool.

## 8. Sensitivities (reported, never gating unless named above)

S1 mixed-kind pairs included. S2 lower-confidence steps (gating via rule 3). S3 file-level grain. S4 windows of 30
and 180 days. S5 path-and-name identity instead of the ledger. S6 merge-workflow repositories removed. S7
same-author follow-ups at lag ≤ 2 days removed. S8 constructor callees as an exploratory row. The development set
is printed beside the fresh panel (item 11).

## 9. Simulation and controls (all before any real outcome)

- **Simulator** (`sim/`): real event structure, risk sets and the real bipartite caller–callee graph from the
  development set; outcomes redrawn under (a) no effect with outcomes shared by a caller across all its callees,
  (b) caller activity only (nonlinear: indicator + log), (c) size only, (d) fan-out only (partial ρ ≈ 0.20),
  (e) same-directory locality only, (f) shared authorship only, (g) planted kind ORs 1.2, 1.5, 2.0 with
  between-repo τ ∈ {0.1, 0.2, 0.3}. Every statistic, gate, control and reading-rule cell runs on all of them;
  false-call and recovery rates are published before registration (defects 13, 25, 51).
- **Negative control 1, caller-level permutation:** each caller's kind permuted across callers of the whole
  snapshot (kind kept fixed per caller across its callees); 500 permutations; pass tolerance set on the simulator.
- **Negative control 2, keyed hash:** a pseudo-kind from a keyed hash of the site's line number (independent of
  syntax by construction) must read null at the nominal rate.
- **Positive control 1:** planted effects in (g) recovered at the published rate.
- **Positive control 2 (development set only):** signature events that drop or add a required parameter in
  statically typed languages must raise the unconditional O1 rate of callers against body events (rate ratio CI
  wholly > 1). Not computed on confirmatory repositories; outputs are not split by kind.

## 10. Feasibility card (stage 1, computed by a job; outcome counts are never split by kind)

Per drawn repository: qualifying status and reason; confident cross-file edges and joined sites per kind; site
join rate; body events per quarter; callers per event; single-kind pair share; step × kind table; same-directory
× kind and inheritance × kind tables (no outcomes); O1/O2 marginal base rates (not by kind). **Power:** minimum
detectable OR per contrast at 80% from the simulator with τ > 0. A contrast above 1.5 is dropped before
registration; a language below 4 qualifying repositories does not vote.

## 11. Checklist answers (`docs/STUDY_CHECKLIST.md`)

1 Only unit functions are callers or callees. 2 No fix labels. 3 First-parent; merges as unit at merge share
≥ 0.30; S6. 4 Scan completeness ≥ 0.90. 5 Per-language inbound-call and join-rate floors. 6 Language by unit files,
with the opt-in TypeScript and C++ `.h` rules. 7 1st-percentile commit date; window recorded. 8 Sweep and bot
exclusions with counts; largest event commit share reported. 9 Directional reading rules. 10 Power from the card,
with τ. 11 Fresh panel; development printed apart. 12 Per-repo estimates with intervals and side counts. 13 The
question is "adds", not "replaces"; size is a covariate. 14 Sensitivities and reading rules declared. 15 Two or
more independent design reviews, reconciled. 16 Amendments dated. 17 Every exclusion with its own reason. 18 New
rules are opt-in switches on shared tools.

## 12. What a result will and will not license

- **Will:** whether, on a fresh multi-language panel, callers that reach the same changed function by object
  receiver, by chain or through inheritance change afterwards at different rates from static callers, beyond
  locality, inheritance, activity, size, fan-out, authorship, pair history and resolution; and whether call kind
  improves forward prediction over history.
- **Will not:** semantic claims about why; claims about unresolved, dynamic, reflective or function-pointer calls;
  claims about constructors or C; any fix or bug claim; any engine change. A weighted call graph in GitGalaxy is a
  separate decision after a result.

## 13. Not in this registration

Import edges; callback or closure context; fix-labelled outcomes; twin-analysis or follow-up-bug pipelines using
typed edges (follow-ups after a result).
