# CGF design review 2: Claude Fable 5.2 (independent subagent), 2026-12-15

The reviewer was independent of review 1. It was barred from `docs/cgf_reviews/`, the commit messages and the
PR conversation, and forbidden to compute any association between predictor and outcome on real data. It ran
synthetic simulations only, plus one census of the pool's structure (history length, author count, file
extensions; no predictor, no outcome). Its scripts and outputs are in `review2_sims/`. Local paths were
replaced with relative ones; nothing else changed. The review text below the line is verbatim, except for
those paths.

## Author's spot-check (Claude Opus 5.5, 2026-12-15)

| claim | checked | result |
|---|---|---|
| F1: a bare call cannot reach another class's method | gitgalaxy origin/main `call_resolver.py:2762` | **reproduced** |
| (c4): the best-ranked qualifier wins per (caller, name) | `call_resolver.py:132` `_RANK` comment | **reproduced** |
| (c3): `Shape` has no callee name | `graph_shape_miner.py:48` | **reproduced** |
| (c1): the miner uses one `selector` head for identifier and selector receivers | `graph_shape_miner.py:632` (Go) | **reproduced** for Go; other languages not opened |
| F10: test patterns missing for C#, Kotlin, PHP and C++ | `tools/laws_units.py:47-49` | **reproduced** |
| F3: timing scenario gives OR 2.36 with equal transmission | `review2_sims/sim_design.out` | **output matches the claim**; the generator was not audited |
| F1: mixed-strata detectable OR (1.16 / 1.98 / 5.07) | `sim_design.out` | **output matches**; not audited |
| F4: latent activity rejected 92.7% with three-way clustering | `sim_inference.out` | **output matches**; not audited |
| F9: pool counts per language | `review2_sims/pool_feasibility.tsv` (538 checkouts) | file present; the language call is crude, as the reviewer says |

---

# CGF design review 2 (independent) — draft 2 of `docs/cgf_registration.md`, 2026-12-15

**Verdict in one line: do not register as written.** Four blockers: H1 and H3 are not identified the way the claim says, the O2 outcome can read "supported" with equal transmission, and a caller-level activity confound passes every gate.

**What I did.** Read the draft, checklist, defect log, scaffold, programme, the four cited result docs, `tools/laws_net.py`, `tools/laws_units.py`, and the committed GitGalaxy instruments at `origin/main`. Ran synthetic simulations only. Ran one structure-only census of the local pool (history length, author count, file extensions; no outcome, no predictor). Nothing under `docs/cgf_reviews/`, no commit messages and no PR conversation were opened. No repository was modified.

**Limits of my evidence.**
- The simulations use my own generator, not the dev-set graph. They show that a failure mode exists, not how large it is on real data.
- I did not count real mixed-kind strata on any repository; findings 1 and 2 rest on language semantics and the resolver code.
- The pool census is crude: language by dominant extension, authors by email, no unit rule.

All scripts and outputs are in `review2_sims/`. Copies of the instrument files I read are in `src/` there.

---

## Findings, most severe first

### 1. BLOCKER — H1 (object vs static) is not identified among callers of the same callee
- **Where:** §1 claim, §4 kinds, §7 primary model, CGF-H1.
- **Problem:** A conditional logit stratified by callee event learns the kind coefficient only from strata that hold both kinds. In most panel languages one function cannot be reached both ways:
  - Go: a function is called `pkg.F()` or `F()` (both static); a method is called `x.M()` (object).
  - C#: calling a static method through an instance is a compile error.
  - Java, Kotlin, TypeScript: static and instance members are separate callees. A bare cross-file call to an instance method is, by the draft's own rule, `inherited`.
  - Python: a module function cannot be called through an object.
  - The resolver enforces the same split: "A bare call cannot reach another class's method" (`call_resolver.py` about line 2757), and an untyped receiver searches `bucket.methods` only.
- **What is left to carry H1:**
  - explicit base-class calls (`Base.m(self)`, `Base::m()`, `parent::m()`), which are inheritance in disguise;
  - Rust `Type::m(x)` against `x.m()`;
  - Python classmethods and staticmethods called both ways;
  - classifier or resolver errors.
- **Failure scenario:** Java has 3,000 callee events and 40 of them hold both kinds, all of them `Type.m()` beside `field.m()` where `field` is a capitalised constant. The pooled CI then reports the classifier's errors, or the contrast is "not detected" at a detectable OR of 3 or more.
- **How to check:**
  - Simulation, `sim_design.py` scenario `mixed_only`, true OR 1.5, 1,500 strata:

    | share of strata with both kinds | median SE | detectable OR at 80% | CI wholly > 1 |
    |---|---|---|---|
    | 100% | 0.054 | 1.16 | 100% |
    | 5% | 0.244 | 1.98 | 36.5% |
    | 1% | 0.580 | 5.07 | 8% |

  - The author should add to the feasibility card, per language and per contrast: the number of callee events whose risk set holds both kinds, and a hand read of 30 such strata (no outcomes) saying what they are.
- **Suggested fix:** Either restate H1 as a between-callee comparison with a different design and callee-level confounds, or restrict H1 to the languages and callee types where both forms are legal and say so in the claim. Do not let it vote in languages where mixed strata are errors.
- **Link:** defects 2, 12 (the set compared must be able to vary), 52; checklist 1, 10.

### 2. BLOCKER — H3 (inherited vs object) is collinear with the "caller descends from callee's class" covariate
- **Where:** §4 `inherited`, §7 covariates, CGF-H3, §1 claim ("inheritance … held fixed").
- **Problem:** `inherited` exists only when the caller's class descends from the callee's class. The contrast "holding descent fixed" therefore rests only on object-kind callers that sit in a descendant class (`other.m()` inside a subclass), which are rare. Separately, a cross-file edge gets step `class` only through the lineage walk or `super` (`_resolve_one.walk`, `_SUPER_RECEIVERS`). So the `class` step indicator is the inherited indicator. The draft's variance-inflation rule covers step and kind only, not descent and kind.
- **Failure scenario:**
  - The fitter drops the descent covariate as collinear. The inherited coefficient becomes the plain subclass co-evolution effect and reads "supported: transmission differs by call kind".
  - Or the covariate stays and H3 is carried by a handful of callers.
- **How to check:** `sim_design.py`. The world has descendant callers changing more (log-OR 0.7) and no kind effect.

  | model | object-kind share of descendants | mean OR | median SE | detectable OR | CI wholly > 1 |
  |---|---|---|---|---|---|
  | descent dropped | 3% | 2.02 | 0.072 | 1.22 | 100% |
  | descent kept | 3% | 1.06 | 0.376 | 2.87 | 1.5% |
  | descent kept | 0.5% | 0.99 | 0.881 | 11.8 | 0% (30 of 200 fits unusable) |

- **Suggested fix:** State H3 honestly as "descendant callers that call an inherited method against non-descendant object callers" and drop "inheritance held fixed" for it. Or require a floor on object-kind descendant callers per repo. Add descent × kind to the collinearity rule, and name what happens when a covariate is dropped.
- **Link:** defects 28, 36, 64; checklist 13, 14.

### 3. BLOCKER — O2 can read "supported: transmission differs by call kind" when total transmission is identical
- **Where:** §5 O2, §7 "all on O2", reading rule 5.
- **Problem:** O2 is "changes 1–90 days later *and not in the event commit*". Whether a caller is adapted in the same commit or later depends on call kind, language (a compile break forces same-commit) and workflow (squash, rebase, merge-as-unit). O2 therefore measures the timing of adaptation, not the amount.
- **Spec gaps in the same sentence:**
  - Is a caller that changed in the event commit coded 0 or removed from the risk set?
  - Which date is used, and what happens to a change 3 hours later (it is in neither O1 nor O2)?
  - What is the outcome for a caller deleted, renamed or moved inside the window? Within-quarter identity is path + class + name + signature, so a file move makes every caller vanish.
- **Failure scenario:** Both kinds transmit to 30% of callers. Kind A is fixed in the same commit 70% of the time, kind B 20%. O2 shows B well above A.
- **How to check:** `sim_design.py` scenario `timing`: mean OR 2.36, CI wholly > 1 in 100% of 200 runs, with equal transmission. Null C passes (transmission is real) and the reverse control passes (none in reverse), so rule 5 fires.
- **Suggested fix:** Make the primary outcome "any change in days 0–90" and report O1 and O2 as its decomposition. Or keep O2 and change rule 5's words to "lagged change differs", with O1 required to not point the other way. Fix the three spec gaps as explicit rules.
- **Link:** defects 17, 36, 38, 64; checklist 9, 14.

### 4. BLOCKER — a caller-level activity confound passes the primary and every control
- **Where:** §7 covariates, null C, reverse control, §9 simulator scenario (b), negative control 1.
- **Problem:** Prior-90 and prior-365 change counts are noisy measures of a caller's change rate. If kind is correlated with that rate (glue code, orchestrators, leaked test code — see finding 10), the residual is read as a kind effect. The draft's scenario (b) generates outcomes from the measured covariates, so it cannot see this.
- **Failure scenario:** Object callers are on average in hotter code. With no transmission anywhere, each gate behaves as follows:
  - the primary rejects;
  - the permutation control reads null, because permutation removes the correlation;
  - null C passes when hot functions call hot functions (finding 7);
  - the reverse control stratifies by caller, so caller hotness cancels there and the result looks "asymmetric" (this last point is argued, not simulated).
- **How to check:** `sim_inference.py` scenario `latent`: kind correlated about 0.4 with latent log-rate, no kind effect, the draft's four activity terms in the model.
  - Mean log-OR for kind is +0.254 (sd 0.075).
  - It is rejected at 5% in 92.7% of 300 runs with the three-way cluster variance.
  - In the 60 runs with the permutation control, permuted-kind estimates centre on +0.001 while the real estimate is +0.273 and is flagged in 100%.
- **Suggested fix:**
  - Add a simulator scenario with a latent rate measured through counts, and a negative-control predictor that shares the confound (for example, a caller attribute fitted on activity alone).
  - Add caller fixed effects, or a within-caller design, as a gating sensitivity.
  - Publish the false-call rate at the correlation the feasibility card shows between kind and prior activity (an outcome-free table).
- **Link:** defects 14, 15, 28, 34, 50; scaffold "negative controls must share the confound".

### 5. MAJOR — the kind assignment in §4 cannot be built from the cited code as described
See section (c) below for the code evidence. Summary:
- The miner does not separate a module or type qualifier from a variable receiver.
- Its C++ and Go "chained" heads are not the draft's "chained".
- `Shape` carries no callee name.
- `fcall_data` holds one row per (caller, callee name) with the best-ranked qualifier winning.
- `function_data` stores no end line.

**Suggested fix:** Treat the kind classifier as a new instrument: its own spec, a precedence table, per-language fixtures, and an accuracy audit against hand labels before the draw. **Link:** defects 21, 23, 37, 58.

### 6. MAJOR — the confident edge set keeps different fractions of each kind, and step is nearly a function of kind
- **Where:** §4 engine, §7 step indicators, S2, reading rule 3.
- **Problem (verified in `call_resolver.py`):**
  - An untyped receiver is confident only when exactly one visible class defines the method (`_visible_receiver`); otherwise it is `receiver` and excluded.
  - A method that is only declared (abstract, interface) ends the walk as `receiver`.
  - Overloads that cannot be picked are `overload` and excluded (Java, C++, C#, Kotlin).
  - `_ladder(visible_only=True)` never returns `unique`.
  - So `object` and `chained` edges are the monomorphic or locally typed subset, while static edges resolve through `import`, `qualified` and `unique`.
  - `docs/laws_coverage.md` already says coverage failures "concentrate on dynamically dispatched calls".
- **Failure scenarios:**
  - The claim is about binding by object, but the calls where dispatch actually varies are removed.
  - Chained callers of a callee were resolved by name visibility and object callers by type. Wrongly linked callers dilute the chained rate, biasing H2 toward "contradicted".
  - Merging a collinear step level "with its neighbour" removes the only control for this.
  - S2 adds guessed targets (`nearest`, `receiver`; `tie` has no target at all, so it cannot be added). That attenuates a true effect to "not detected", and rule 3 then calls a true result "not robust to resolution".
- **How to check:**
  - Feasibility card, outcome-free: per language and kind, the share of AST sites in unit functions that end in a confident edge.
  - Simulate rule 3 under a planted effect with a wrong-target rate taken from the ACC results.
- **Suggested fix:** Report kind coverage. State the claim for "confidently resolved calls". Change rule 3 to "S2 contradicted, or opposite sign with a CI excluding the primary estimate".
- **Link:** defects 25, 51, 63 (gate fails a correct study), 37.

### 7. MAJOR — null C: the rate ratio is unspecified, and it passes without transmission when callers resemble their callee in activity
- **Where:** §7 matched non-callers.
- **Problem:**
  - "Rate ratio linked/matched" with "up to 3" matches does not say how sets are weighted. A pooled ratio gives inactive callers (which find 3 matches easily) triple weight in the denominator.
  - The interval method and its clustering are not stated.
  - Matching is on coarse bins of noisy counts. Prior-365 activity and pair history are not matched.
  - The gate tests only the "higher-transmitting kind", not the difference.
- **How to check:** `sim_nullc.py` and `sim_nullc2.py`, 100 worlds each, no transmission, bootstrap over callees.

  | world | pooled RR | pooled gate passes | per-set RR | per-set gate passes |
  |---|---|---|---|---|
  | stationary rates, random calls | 1.036 | 11% | 1.003 | 1% |
  | callers drawn near the callee's latent rate | 1.305 | 100% | 1.253 | 100% |
  | bursty features, callers mostly in the callee's feature | 1.062 | 47% | 1.019 | 4% |

  Unmatched share was 44–54%.
- **Suggested fix:**
  - Specify a per-matched-set estimator (or conditional logit on matched sets) and a cluster bootstrap.
  - Add to the match the caller's prior-365 count and the prior co-change of the caller's file with the callee's file.
  - Publish the false-pass rate under an assortative-rate null calibrated on the dev set.
- **Link:** defects 14, 15, 53, 63.

### 8. MAJOR — the reverse-direction control compares two different estimands
- **Where:** §7 reverse direction, rule 2.
- **Problem:** Forward strata are callee events; kind varies across callers (scarce, finding 1). Reverse strata are caller events; kind varies across that caller's callees (plentiful), and it is confounded with callee type: static-kind callees are free functions and helpers, object-kind callees are methods. `log OR(forward) − log OR(reverse)` therefore subtracts a callee-type change-proneness contrast from a caller contrast.
- **Failure scenario:** Methods are more change-prone than helpers given LOC, fan-in and prior activity. The reverse OR is above 1, and the difference lands on H1's predicted side with a forward OR of exactly 1. In the other direction, a true effect reads "shared activity".
- **How to check:** Not simulated by me. The author must run this gate under no effect, under a planted forward effect, and under a callee-type base-rate difference. Also specify how the interval of a difference between two models on different strata is computed.
- **Link:** defects 25, 50, 51.

### 9. MAJOR — feasibility of ≥ 4 qualifying repositories per language
- **Where:** §6.
- **How to check:** `pool_feasibility.sh` → `pool_feasibility.tsv`. The pool has 538 git checkouts within five directory levels (the census's 965 includes non-git packages). The pre-filters applied were: ≥ 200 files of the language, not shallow, ≥ 5 years of first-parent history, ≥ 20 author emails in 5 years.

  | language | pass pre-filters | notes |
  |---|---|---|
  | Java | 10 | includes spock (seen), a COBOL language server, selenium |
  | Python | 36 | includes mis-called repos (linux, cosmopolitan) |
  | TypeScript | 44 | |
  | Go | 6 | go, kubernetes, moby are in `docs/draw40.json`; prometheus is seen and in the dev set → 2 left (lazygit, terraform) |
  | C# | 6 | one is mis-called (capstone); runtime is in draw40 → 4 left |
  | Rust | 14 | |
  | Kotlin | 2 | |
  | C++ | 15 | 7 are in draw40 (blast, freebsd-src, godot, opencv, root, swift, tensorflow); one of the rest is flutter (Dart) |
  | PHP | 10 | mediawiki and wordpress are in draw40 |

  All this is before the unit rule, the LAWS seated twenty, scan completeness, the inbound-call floor and the join floor.
- **Failure scenario:** Go and Kotlin do not vote and C# sits on the edge. The panel becomes Java, Python, TypeScript, Rust and one or two of C#, C++, PHP. H3 has no meaning in Rust, so "two-thirds of voting languages" changes meaning per contrast.
- **Second problem:** "joined site share ≥ 0.80" is ambiguous. As a share of sites it can never pass, because most call sites are external calls with no edge. It must be a share of edges with at least one joined site.
- **Suggested fix:** Run stage 1 now and write the panel into the draft. Define the join floor on edges. Define voting per contrast.
- **Link:** defect 52; checklist 17.

### 10. MAJOR — test code leaks into the unit set in several panel languages, and test callers are kind-skewed
- **Where:** §11 item 1, `tools/laws_units.py`.
- **Problem (verified in the file):**
  - `TEST_NAMES` has no pattern for C# (`*Tests.cs`), Kotlin (`*Test.kt`), PHP (`*Test.php`), C++ (`*_test.cc`, `*_unittest.cc`), `*.test.tsx` / `*.spec.tsx`, or Python `conftest.py`.
  - `TEST_PARTS` matches whole directory names, so the C# convention `Foo.Tests/` is not matched.
  - Tests call through constructed objects and fluent assertion chains, and they change after the code under test changes.
- **Failure scenario:** In C#, test methods are "object" and "chained" callers with high lagged change. H2 is supported by test maintenance.
- **Suggested fix:** Add opt-in patterns (checklist 18). Validate the unit rule on a repository with known test files per language. Report test-suspect share per kind on the card.
- **Link:** defects 29, 55, 56.

### 11. MAJOR — sweep and bot filters cover event commits only; merge-as-unit breaks the author rule
- **Where:** §4 callee event, §5, §7 covariates.
- **Problems:**
  - Outcome commits are unfiltered. `docs/turn_closeout.md` item 6 says 4–44% of edits to surviving functions are sweeps where "one call or macro [is] swapped across many functions". A call-pattern migration selects callers by call syntax.
  - In merge-workflow repositories the merge author is the merger, often a bot (bors, a merge queue). Either every event is excluded, or "event author changed the caller" describes the merger.
- **Failure scenario:** A Rust repository merged by bors has no events, or an author covariate that is constant.
- **Suggested fix:** Apply the same exclusions to outcome commits. For merge units, define the author as the set of authors of the merged commits. Report the per-repo bot-merge share before the draw.
- **Link:** defects 11, 22, 29, 59; checklist 3, 8.

### 12. MAJOR — repeated events and overlapping windows
- **Where:** §4 callee event, §7 risk set.
- **Problem:** A callee changed 20 times in a quarter gives 20 strata with the same risk set. A caller change at day 10 is O2 for an earlier event and O1 for a later one, so "lagged" contains later simultaneous co-change. Events are weighted by callee hotness.
- **Suggested fix:** Use episodes (first body change after N quiet days), or one event per callee per quarter as a gating sensitivity. Report the events-per-callee distribution and the largest callee's share of strata.
- **Link:** defects 19, 35.

### 13. MAJOR — H4 can read "equivalent to none" by construction
- **Where:** CGF-H4.
- **Problems:**
  - Adding kind shifts the linear predictor by a constant in every single-kind stratum, so the change in c-statistic is exactly 0 there. With 5% mixed strata, a strong effect is diluted below 0.005 and the 90% interval sits inside ±0.005.
  - The baseline model keeps the step indicators, which carry kind (`class` = inherited, `typed` ≈ object). "Without kind" is not without kind.
  - The mean over events gives two-caller events the same weight as two-hundred-caller events.
  - "The §7 cluster method" is defined for model coefficients, not for a difference of mean c-statistics.
  - The 0.005 threshold has no power statement.
- **Suggested fix:** Compute on mixed strata and report their share. Drop step from both models or from neither, and say which. Use a cluster bootstrap. Simulate all four readings.
- **Link:** defects 10, 13, 28, 43.

### 14. MAJOR — inference details that the simulator must settle
- **Where:** §7 inference, §9 controls.
- **Results** (`sim_inference.py`, `sim_inference2.py`; exact conditional logit; rejection at 5% under no effect):

  | null world | model-based | callee cluster | three-way cluster |
  |---|---|---|---|
  | independent outcomes | 4.7–5.0% | 6.7–7.0% | 7.5–8.5% |
  | shared callers (draft's null a) | 11.5–12.7% | 6.5–8.7% | 3.5–5.0% |
  | directory activity bursts, kind by directory | 21% | 7% | 4.5–6.0% |
  | kind almost wholly a caller attribute | 17% | 11% | 9.0% |
  | pseudo-kind independent per edge (as negative control 2) | 5.5% | 5.5% | 5.5% |

- **Readings:**
  - The three-way variance held under shared callers in my generator. It over-rejects mildly with heavy-tailed callee degree and when kind is caller-level (9%).
  - Negative control 2 (hash of the line number) passes at nominal even with the model-based SE. It does not share the caller-level clustering of the real predictor, so it cannot qualify the variance estimator.
  - Observation-level scores for a conditional likelihood are not unique. Raw `(y−π)x` against stratum-centred residuals gave one-way caller SEs of 0.076 against 0.050 on independent data. The draft must name the convention.
  - The fallback "block bootstrap over connected components" is degenerate. In my synthetic graph 246 of 250 callees sat in one component. Check the dev-set graphs (structure only).
  - Negative control 1 permutes "each caller's kind", but kind is an edge property. It also moves kinds into strata where they cannot occur.
- **Not specified:**
  - a "Holm-adjusted CI" (defect 42);
  - what happens to a repository whose contrast is not estimable (separation, no mixed strata);
  - the random-effects method with few repositories.
- **Suggested fix:** Hash the caller file for control 2. Define control 1 on caller-callee edges within callee type. Give a floor of informative strata per repository per contrast, with listed dropouts.
- **Link:** defects 13, 25, 26, 27, 42, 45, 63.

### 15. MAJOR — the reading rules are not yet a truth table
- **Where:** §7 reading rules.
- **Problems:**
  - "Supported" already needs two-thirds of voting languages, so rule 4's first clause cannot fire.
  - "Voting" is per repository count, not per contrast (H3 in Rust or Go; H1 where no mixed strata exist).
  - No rule covers a "contradicted" primary that passes gates, or gates that disagree.
  - Null C is required only for the higher kind.
  - Artefact routes to "supported" exist through findings 2, 3 and 4.
- **Suggested fix:** Generate the full table and run every cell on the simulator, as the draft promises, before review 3.
- **Link:** defects 7, 43, 47, 51.

### 16. MAJOR — identity and event definitions taken on trust
- **Where:** §4 function identity, callee event.
- **Problems:**
  - `docs/turn_closeout.md` validates the ledger on C, Python, Java, Go, Rust and Zig only. TypeScript, C#, Kotlin, C++ and PHP are unvalidated.
  - Rename recall is 84.4% with 5.9% wrong links, concentrated in near-duplicate siblings.
  - Comment-only, whitespace-only and docstring-only edits count as body events.
  - Engine function spans are regex-based (start line and `loc` only), while the event spans are tree-sitter. The two can disagree on which function a line belongs to.
- **Suggested fix:** Run the ledger held-out check per panel language. Use a token-level diff for events. Report the share of functions where engine and tree-sitter spans disagree.
- **Link:** defects 23, 37, 39, 58.

### 17. MINOR
- §10 computes O1/O2 base rates on confirmatory repositories while the design is still open. Freeze windows and thresholds first, or use the dev set.
- The miner is pinned by commit but the grammar pack is not. `pool_counts.json` was mined on 1.24.0; shape keys depend on it.
- Positive control 2 runs on the dev set only and is not split by kind. No real-data positive control exists for a kind difference.
- §2 does not mention that the null C in the cited doc was post hoc, or that its permutation check "does not come out clean".
- "> 50 unit files or > 99th percentile" — say that either triggers.

---

## (a) Section 3 citations
- **Believe wrong:** none.
- **Cannot verify** (not opened; I had no library access in this session):
  - Oliva & Gerosa 2015 — venue and the "minority of co-change" wording.
  - Geipel & Schweitzer 2012 — the second half of the summary.
  - Whether Briand, Wüst & Lounis 1999 already compares coupling by static against dynamic invocation and by ancestor against other classes. If it does, the gap claim narrows to "within the same callee, many languages, syntactic".
- **Consistent with my memory of author, year, venue and finding:** Hassan & Holt 2004; Zimmermann et al. 2004/2005; Gall et al. 1998; Briand, Daly & Wüst 1999; Lieberherr et al. 1988 and 1989; Mikhajlov & Sekerinski 1998; Zimmermann & Nagappan 2008; Premraj & Herzig 2011.
- **Gap claim:** the audit should search for empirical Law of Demeter studies. I recall one at WCRE around 2011 but did not open it; treat that as a lead, not a citation.

## (b) Section 2 summaries against the cited docs
All numbers I checked match:
- fix radius: 2–18x, about 1.5x, stronger null not run;
- fan-in cost: 5.5 / 5.1 / 0.9, median 0;
- repair radius: 1.91, 1.29, 0.88, 1.21;
- CGR-M1 and CEIL odds ratios;
- REG verdicts;
- MOD-1: 31 of 37;
- CGN-C3 distinct partners;
- TURN: 28–463% and 0–2%;
- LAWS coverage: receiver step and the non-unit caveat;
- `tools/laws_net.py:34`.

Imprecise or incomplete:
- "High fan-out functions change 10–25% more than size predicts": the source says orchestrators (fan-in < 8 and fan-out ≥ 8) and consumer-ish functions, against size **and complexity**. The label-free figures are 1.19–1.29.
- The TURN line omits the ledger's error rates and its language coverage (finding 16).
- "Both used v1 keyword labels" — not checked.

## (c) Can the call-kind assignment be built from the cited code?
**Not as described.** What I verified:

1. **Static against object.** The miner gives one head for both: Java, Go, C#, Rust and Kotlin `selector`; Python and TypeScript `attribute` (`_java_call`, `_go_callee`, `_py_callee`, `_js_callee`, `_cs_call`, `_kt_call`). Deciding whether an identifier is a module, package, type or variable needs a per-language symbol table. The engine does not store that per site: `fcall_data` has `step` only. `import` covers `mod.f()`, an imported bare `f()`, and an untyped `obj.m()` with one visible class.
2. **Chained.**
   - C++: `a.b().f()` has a `field_expression` callee and is keyed `selector`. The miner's `chained` there means calling a call result (`f()()`), with an empty name. The census confirms it: C++ chained is 0.1% of call sites.
   - Go: `chained` is any operand that is not an identifier or selector, so it includes `a[i].f()` and type assertions.
   - Python: `super().m()` has a call receiver, and the miner keys it `super`.
   - The draft gives no precedence among inherited, chained and static. Open cases: `this.a().b()`, `Base.m(self)`, PHP `parent::m()`, `self.x.f()`, `Enum.CONST.m()`, module singletons.
3. **Callee token.** `Shape` is (key, family, line, span, anchor). The name is computed and discarded. "Last identifier before the argument list" inside a span is ambiguous for nested calls, Kotlin trailing lambdas and Rust macros. The name must be read from the AST node, so the extractors must be changed, not copied frozen.
4. **Join.** `fcall_data` is one row per (caller, callee name). With several qualifiers the best-ranked step wins ("`self.save()` beats `x.save()` in the same body", `_RANK`). `a.save()` and `b.save()` on different classes join the same edge, so multiplicity and "single-kind" are properties of the name, not of the target.
5. **Caller span.** `function_data` has `start_line` and `loc`; the end line is scratch state and is not stored. I did not establish that `loc` is the physical span. Nested functions, lambdas and anonymous classes overlap by line. The miner does not extract function definitions.
6. **Inherited.** `class_data.inheritance_parents` is unresolved parent names. The resolver's lineage (by leaf name, capped at 16, refusing shared names) is not persisted. A usable shortcut is "cross-file edge with step `class`", but calls to abstract or overridable methods end as `receiver` and are excluded.
7. **Join rate.** It has never been measured. The engine extracts calls by regex and the miner by tree-sitter, and the miner also counts `new`, decorators and JSX as calls.

## (d) Verdict
The idea of comparing callers of the same changed callee is a good one, and stratifying by callee event removes callee-side confounds cleanly. As drafted, though, the core design does not measure its claim:
- H1 has almost no within-callee variation in most panel languages.
- H3 cannot be separated from descent.
- The O2 outcome measures when callers are adapted rather than whether.
- A caller-level activity confound passes the primary, both negative controls and null C in simulation.

H2 (chained against object) is the one contrast that is naturally identified within a callee. It still needs the resolution-selection problem (finding 6) and the test-code leak (finding 10) fixed. The kind classifier is a new instrument that does not yet exist. The local pool probably cannot seat Go or Kotlin.

I would not register this draft. I would:
1. run stage 1, with the informative-strata counts and kind-coverage tables added;
2. rebuild the claim around the contrasts and languages that the card shows are identified;
3. change the primary outcome to 0–90 days;
4. add a latent-activity scenario and a confound-sharing negative control to the simulator;
5. only then send it to a third review.
