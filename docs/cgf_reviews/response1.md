# CGF: disposition of design review 1 (agy, Gemini 4 Neon High), 2026-12-15

Author: Claude Opus 5.5. Review: `review1_agy.md`. Draft 1: `224c2f4`. Draft 2: `docs/cgf_registration.md` at
this commit, regenerated rather than amended. This is not the reconciliation of STUDY_CHECKLIST item 15. That
comes after review 2, and may overturn anything here.

**Status key:**
- **reproduced:** checked in code or data.
- **accepted by reading:** the fault is visible in draft 1's own text.
- **to be settled by simulation:** the claim needs `sim/`, so draft 2 makes the simulation a gate.
- **partly false:** the review contained an error.

| # | finding | status | what draft 2 does |
|---|---|---|---|
| 1 | `fcall_data` has no site line and holds one row per (caller, callee name); `shape_family` absent from gitgalaxy main | **reproduced** (schema, resolver header). The "absent from main" part is **false**: it is at `tests/tools/call_graph_resolution.py:291` | Call sites come from the tree-sitter miner, joined to edges on caller span and callee token; join rate is a floor |
| 2 | constructor vs bare cannot be identified (zero sites in many languages; separation within callee) | **reproduced** (0% in Python, Go, Rust, C++, TypeScript and Kotlin) | Constructor calls are out of the contrasts, as an exploratory row only |
| 3 | kind is confounded with directory, inheritance and resolution; scoped is `::` only; chains are censored and misread across lines | **reproduced** for the scoped and constructor shares; the rest **accepted by reading** | AST-based kinds (static / object / chained / inherited); covariates for directory, path distance, inheritance and fan-out; step indicators with a collinearity rule; S2 gating |
| 4 | a callee-only bootstrap is anti-conservative under shared callers; within-event permutation is blind to it | **to be settled by simulation** (the reported 57% was not rerun) | Multiway cluster variance or graph block bootstrap, qualified on a shared-caller null; caller-level permutation |
| 5 | a fix covariate sits in the "label-free" model; O3 cannot pass the label card on fresh repos | **accepted by reading** | No fix labels anywhere; the fix arm becomes a follow-up |
| 6 | reading rules backwards or undefined (S2, omnibus LR, H5 loophole, Holm vs CI) | **accepted by reading** | Omnibus dropped; three directional contrasts under Holm; resolution rule triggers on any disagreement; null C tied to the named kind; full truth table required in `spec.md` and simulated |
| 7 | the reverse control is symmetric on O1 and mismatched on O2, with no numeric rule | **accepted by reading** | O2 only, with callee covariates; decision statistic is log OR(fwd) − log OR(rev) with an interval |
| 8 | null C omits fan-out and leaks activity; matching underspecified | **accepted by reading**; the false pass is **to be settled by simulation** | Caller's directory; exact 0 vs > 0 matching; log2 bins on count, LOC and fan-out; event-author touch; exclusions named; calibrated in sim |
| 9 | O1 conflates signature edits; merge bundling; walk unspecified | **accepted by reading** | Events are body-only; signature events become positive control 2; first-parent walk; O1 read as co-change only |
| 10 | identity drops class and signature; spans underspecified | **reproduced** (no `end_line` in `function_data`; TURN identity result) | Lineage ledger plus (path, class, name, signature); exact spans parsed from parent blobs |
| 11 | H6 underspecified: leakage, metric, TOST overlap | **accepted by reading** | H4: O2, 90-day embargo, within-event c-statistic, a four-way reading with no overlap |
| 12 | skewed covariates entered linearly; event-author ownership omitted | **accepted by reading** | Indicator + log1p terms; event-author touch; file- and function-pair co-change named; S7 |
| 13 | NC4 fails a true study; PC2 incompatible with conditional logit and risks unblinding | **accepted by reading** | NC4 replaced by a keyed hash of the line number; PC2 unconditional, development set only, not split by kind |
| 14 | `.h` rule, TypeScript vs `jsts`, pool exhaustion, τ ignored in power | `laws_units.py` claims **not reproduced** (not opened); the rest **accepted by reading** | Opt-in TypeScript and repo-level `.h` rules; ≥ 4 repos per language to vote; languages taken by a registered order; τ in the power simulation |
| 15 | minor gaps (stray H8, O3 clause, bot rule, seen list, confident set, card leakage, D1 ties) | **accepted by reading** | Each fixed in place: H8 gone, O3 removed, bot rule named, seen list extended, confident set as an explicit tuple, card never split by kind, D1 ties and floor |
| cit. | Law of Demeter authors and venues; Premraj & Herzig missing | **accepted** (still unaudited) | Corrected; Premraj & Herzig 2011 added; Mikhajlov & Sekerinski 1998 added for H3 |
| §2 | census shares, fan-in quote, repair-radius detail, TURN, REG wording | **reproduced** (author errors) | Corrected |

**Changes to the question itself.** Draft 1 asked whether transmission differs by family at all, with six
syntactic families. Draft 2 asks three directional questions about binding: object vs static, chained vs
object, and inherited vs object. Draft 1's families were partly artefacts of a line-regex classifier, and its
omnibus test could pass on opposite-sign language artefacts.
