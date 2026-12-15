# CGF: reconciliation of design reviews 1 and 2, 2026-12-15

This is STUDY_CHECKLIST item 15's reconciliation of the two design reviews:
- **Review 1:** agy, Gemini 4 Neon High, on draft 1 (`review1_agy.md`).
- **Review 2:** Claude Fable 5.2, independent, on draft 2 (`review2_fable.md`).
- **Author:** Claude Opus 5.5. My disposition of review 1 is `response1.md`.

What was known when this was written: no repository has been scanned for CGF. No outcome has been computed on
real data by anyone. Review 2's pool census is structural only (history length, author count, file extensions).

## Decision

**Draft 2 is not registrable.** Both reviewers say so independently, and the reproduced findings support them.
The next step is **not draft 3**. It is the stage-1 feasibility card (scaffold stage 1, "the count of units
clearing each floor is known before the design is written around them", defect 52), extended with the tables
below. Draft 3 is then written around the contrasts and languages the card shows are identified, and goes to
review 3.

## Where the reviews agree (governs)

| topic | review 1 | review 2 | rule |
|---|---|---|---|
| The instrument does not exist as described | F1: no site line, one row per (caller, name) | F5 and (c): no static/object split in the miner; C++ and Go "chained" differ; no callee token; best qualifier wins; no end line | The **kind classifier is a new instrument**. It needs its own spec, a precedence table (inherited / chained / static / object, including `this.a().b()`, `Base.m(self)`, `parent::m()`, `self.x.f()`), per-language fixtures, and a hand-labelled accuracy audit before any draw. The miner's extractors must emit the callee name from the AST node, so they are extended rather than copied frozen. |
| Contrasts must be identified within strata | F2: constructor vs bare is separated | F1: object vs static barely co-occur for one callee; F2: inherited is collinear with descent | Each contrast votes only in languages where the card shows **informative strata** (both kinds in one callee's risk set) above a floor fixed with the card, and a hand read of 30 such strata (no outcomes) shows they are not artefacts. H3 is restated as "descendant callers via an inherited method vs non-descendant object callers"; the claim no longer says inheritance is "held fixed". Descent × kind joins the collinearity rule. A dropped covariate is named and reported. |
| Locality, inheritance and test code confound kind | F3 | F1, F2, F10 | Directory, path distance and descent stay. Opt-in test patterns for C#, Kotlin, PHP and C++, `.test.tsx` / `.spec.tsx`, `conftest.py`, and the `*.Tests/` directory are added to `laws_units.py` (item 18). The card reports test-suspect share per kind. |
| Resolution selects kinds unevenly | F3 (chains censored) | F6 (object and chained are the monomorphic subset; step ≈ kind) | The card reports, per language and kind, the share of AST sites in unit functions that reach a confident edge. The claim is stated for "confidently resolved calls". |
| Activity confounding | F12 (linear terms) | F4 (latent rate passes every gate) | The simulator gains a **latent caller-rate scenario measured through counts**. A **confound-sharing negative control** is added: a caller attribute fitted on activity alone. A **caller fixed-effects or within-caller sensitivity** becomes gating. The false-call rate is published at the kind–activity correlation the card shows. |
| Null C | F8 | F7 | Per-matched-set estimator (conditional logit on matched sets) with a cluster bootstrap. The match adds the caller's prior-365 count and prior file-pair co-change. The false-pass rate is published under an assortative-rate null calibrated on the development set. |
| Reverse control compares different things | F7 | F8 | The reverse control **no longer gates** a reading until a simulation shows it keeps its nominal rates under a callee-type base-rate difference. Until then it is reported only. |
| H4 forward prediction | F11 | F13 | Computed on mixed strata only, with their share reported. Step is either in both models or in neither, stated. Cluster bootstrap for the difference. All four readings simulated, with a power statement for δ = 0.005. |
| Reading rules must be a simulated truth table | F6 | F15 | Unchanged requirement. Voting is per contrast, not per repository count. A rule covers a "contradicted" primary and disagreeing gates. |

## Where review 2 overrides a change made after review 1

| item | after review 1 (draft 2) | review 2 | governing rule | how it will be settled |
|---|---|---|---|---|
| Primary outcome | O2 (lagged, 1–90 days) | F3: O2 measures *when* callers are adapted, not *whether*; reads OR 2.36 with equal transmission | **Primary = any change, days 0–90.** O1 and O2 are reported as its decomposition, not read for direction. Rules are written for callers already changed in the event commit, same-day changes, and callers deleted or moved in the window. | review 2's `timing` scenario rerun on the new primary must read null |
| Resolution robustness (rule 3) | fires on any disagreement between primary and S2 | F6: S2 adds guessed targets, attenuates true effects, and would call a true result "not robust" | **Rule 3 fires when S2 is contradicted, or has the opposite sign with a CI excluding the primary estimate.** `tie` is dropped from S2 (it has no target). | simulate rule 3 under a planted effect with a wrong-target rate taken from ACC |
| Negative control 2 | keyed hash of the site line | F14: passes even with model-based SE, so it cannot qualify the variance estimator | **Hash of the caller file** (shares caller-level clustering) | its type I error under the shared-caller null, with each variance estimator |
| Negative control 1 | permute each caller's kind across the snapshot | F14: kind is an edge property; permuting creates impossible strata | **Permute kinds on caller–callee edges within callee type** | simulator |
| Inference fallback | graph block bootstrap over connected components | F14: degenerate (one giant component) | **Dropped.** Three-way cluster-robust variance is kept *provisionally*: it held 3.5–5.0% under shared callers in review 2's generator but 9% when kind is a caller-level attribute. It must qualify on the dev-set graph, including the latent scenario, with the score convention for conditional likelihood named. | simulator on the dev-set bipartite graph |

## New items from review 2 only (accepted; to be built into draft 3)

- **Repeated events:** episodes (first body change after N quiet days) as primary, or one event per callee per
  quarter, gating. Report events per callee and the largest callee's share of strata (F12).
- **Outcome commits** get the same sweep and bot exclusions as event commits. In a merge-as-unit repository the
  author is the set of authors of the merged commits. Bot-merge share is reported before the draw (F11).
- **Events:** token-level diff, so comment-, whitespace- and docstring-only edits are not body events. The
  share of functions where engine and tree-sitter spans disagree is reported. The ledger's held-out check is run
  for every panel language it has not been validated on: TypeScript, C#, Kotlin, C++, PHP (F16).
- **Join floor** is defined on edges (edges with at least one joined site), not on sites (F9).
- **Grammar pack pinned** with the miner (F17).
- **Base rates** on the card come from the development set only, until windows and thresholds are frozen (F17).
- **§2 wording:** the cited null C was post hoc and its permutation check was not clean. Fan-out figures are for
  orchestrators against size and complexity, 1.19–1.29 label-free (review 2 (b)).
- **Citations:** check whether Briand, Wüst & Lounis 1999 already compares static against dynamic invocation and
  ancestor against other coupling. If it does, the gap narrows to "within the same callee, many languages,
  syntactic". Search for empirical Law of Demeter studies. Review 2 recalls a WCRE study around 2011; treat it
  as a lead, not a citation.

## Panel risk, recorded now

Review 2's crude pool census (before unit rules and every seen list) finds 2 usable Go checkouts after
exclusions, 2 Kotlin, and about 4 C#. The panel will probably be Java, Python, TypeScript and Rust, plus one or
two of C#, C++ and PHP, unless the pool is extended. Extending the pool is a scan cost and is the owner's
call. H3 has no meaning in Rust or Go, so voting must be per contrast.

## Where the review 1 reading changed

Review 1's suggested fix for F2 kept object vs static as a within-callee contrast. Review 2 F1 shows that
contrast is nearly unidentified in most languages. Draft 3 must justify H1 from the card or drop it. **H2
(chained vs object) is the only contrast both reviews leave standing as naturally identified**, subject to the
resolution and test-code fixes above.

## Next steps

1. Build the kind classifier as an instrument (spec, fixtures, accuracy audit). This is gitgalaxy-side work in
   the miner, opened as its own issue.
2. Run the stage-1 card on the development set and the drawn candidates, outcome-free: informative strata per
   contrast, kind coverage, test share, step × kind, descent × kind, join rate per edge, events per callee,
   bot-merge share.
3. Extend the simulator: latent rate, assortative null, timing, the reverse control under callee-type
   differences, rule 3 under attenuation, the full truth table.
4. Write draft 3 around what 1–3 show, then review 3.
