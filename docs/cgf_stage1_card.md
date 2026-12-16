# CGF stage-1 feasibility card, 2026-12-15

**Outcome-free.** No commit after a scanned snapshot was read. The only history read before a snapshot was merge
authorship, for the bot-merge share. Nothing is split by whether any function changed. This card answers the
reconciliation's stage-1 questions (`docs/cgf_reviews/reconciliation_2026-12-15.md`) before draft 3 is written.

Inputs:
- **Engine:** GitGalaxy origin/main `d2b9e38975`, history off.
- **Miner:** `tests/tools/graph_shape_miner.py` at the same commit, with tree-sitter-language-pack 1.29.0 (CI's
  pin).
- **Call kinds:** the **provisional prototype** in `tools/cgf_card_strata.py`. It uses the miner's AST shape head,
  the call node's text and regex import tables. gitgalaxy#11136 is the real instrument; the prototype's error
  classes are listed in section 4.
- **Tools:** `tools/cgf_card.py` (draw, summarize) and `tools/cgf_card_strata.py` (per-repo tables).
- **Outputs:** `docs/cgf_card/`: `card_a_draw.md`/`.json`, `card_b_strata.md`, and `strata/<repo>.json`. The per-repo
  `_samples.json` files (call-expression snippets read in section 4) contain third-party source text, so they are
  **not committed** (repo rule: measurements only). They are kept on the box at
  `/srv/storage_16tb/projects/cgf-card-work/samples/`.

## 1. Answer in one paragraph

**The design as drafted is not feasible.** Two of its three contrasts barely exist in real code, and where they
do appear they are mostly instrument artefacts.

- **Object vs static** has both kinds among one callee's callers in 0.4–2% of strata in most languages. In 18
  hand-read cases none was clearly genuine; they were classifier errors or wrong resolver links.
- **Inherited vs object** cannot be separated from descent, and the inheritance check misses most cases. Of the
  "inherited" pairs, 9,092 show no detected descent: Rust `impl` blocks split across files, C# partial classes,
  Python mixins.
- **Chained vs object** is identifiable in about 8–12% of strata in Java, Rust and PHP, 2–3% in TypeScript and
  C#, and about 1% in Python. Even so, roughly a third of a hand-read sample are **wrong links**: the resolver
  confidently links a standard-library method (`List.Reverse`, `HashSet.Remove`, `Command::output`, `.send`,
  `.is_dir`, `ToString`) to an in-repo function with the same name.

The prerequisite is therefore a **per-kind precision audit of the engine's confident edges** (sections 5 and 6),
not a study design.

## 2. Panel (part A, `docs/cgf_card/card_a_draw.md`)

538 git checkouts in the pool were filtered: ≥ 5 years of first-parent history, ≥ 20 authors in 5 years, ≥ 200
unit files of the main language under the opt-in unit rules, and not on any seen list.

| language | qualifying | votes (≥ 4) |
|---|---|---|
| Java | 8 | yes |
| Python | 22 | yes |
| TypeScript | 34 | yes |
| Go | 2 | no |
| C# | 5 | yes (one, capstone, is a C library with C# bindings) |
| Rust | 15 | yes |
| Kotlin | 2 | no |
| C++ | 2 | no |
| PHP | 6 | yes |

The panel by the registered order is Java, Python, TypeScript, C#, Rust and PHP. 200 checkouts were excluded as
**shallow clones**. Deepening them could seat Go, Kotlin or C++; that costs network and scan time and is the
owner's call.

## 3. Structure at HEAD (part B, `docs/cgf_card/card_b_strata.md`)

Sixteen repositories:
- **development set (4):** commons-lang, sphinx, ripgrep, effect;
- **fresh candidates (12):** two per voting language, seeded random (seed 20261215) among those with ≤ 15,000
  unit files.

The generated tables are in `card_b_strata.md`. The findings:

1. **Join.** The share of confident cross-file edges (one row per caller and callee name) with a joined AST site
   is 0.90–1.00 in most repos. It falls below the 0.80 floor in selenium (0.64), cypress (0.57), vscode (0.75),
   alphafold (0.79) and effect (0.77). Those misses were not investigated; they could be JSX, decorators, or the engine's
   regex extraction.
2. **Tests dominate in library repositories.** Test files supply most joined cross-file sites:
   - commons-lang 98%, scikit-learn 81%, kafka 80%, roslyn 74%;
   - applications are low: ripgrep 1%, cakephp 0.2%, cypress 6%.

   With tests excluded (required by checklist item 1), libraries keep few strata: commons-lang 171, scikit-learn
   306, alphafold 140.
3. **Step is nearly a function of kind** (single-kind function pairs, all repos):
   - inherited: 20,514 of 22,035 are step `class`;
   - static: `qualified` and `import`;
   - object: 85,384 `typed` and 36,089 `import`;
   - chained: `import` and `typed`.

   A step indicator in the model would carry the kind, as review 2 F6 said.
4. **Descent.** Object callers sitting in a descendant class (needed to hold descent fixed for H3) number 0–443
   per repo. Rust has none, because traits are not classes.
5. **Merge workflow and bots:**
   - rust-lang/rust: merge share 1.0, 10,415 bot merges in 5 years (bors);
   - roslyn: merge share 0.50, 177 bot merges;
   - cakephp 0.68, jellyfin 0.34.

   Review 2 F11 (author rule under merge-as-unit) applies to real panel candidates.
6. **Informative strata, fresh candidates pooled per language:**

   | language | strata (≥ 2 single-kind callers) | object vs static | chained vs object | inherited vs object |
   |---|---|---|---|---|
   | Java | 5,587 | 0.4% | 9.8% | 2.5% |
   | Python | 446 | 0.9% | 1.1% | 2.5% |
   | TypeScript | 4,793 | 2.0% | 2.1% | 3.0% |
   | C# | 5,872 | 9.0% | 3.3% | 4.3% |
   | Rust | 11,482 | 3.3% | 11.9% | 7.1% |
   | PHP | 642 | 2.5% | 7.5% | 5.0% |

   (Per-repository rows, including the development set, are in `card_b_strata.md`.)

## 4. Hand read of informative strata (outcome-free; author, 2026-12-15)

A seeded random sample of strata whose callers hold both kinds, judged from the call text: is it plausibly the
same in-repo target (**Y**), a wrong link or different targets (**N**), or unclear?

| contrast | language | Y | N | unclear | typical N |
|---|---|---|---|---|---|
| chained vs object | Java | 6 | 1 | 1 | a generated data class's setter merged with a domain method |
| | PHP | 5 | 2 | 1 | `Query::execute` vs `Connection::execute` |
| | Python | 4 | 1 | 0 | `fit` across dozens of estimators |
| | TypeScript | 5 | 2 | 1 | `createHash().update()` linked to `workspace.update` |
| | C# | 4 | 4 | 0 | .NET's own `List.Reverse`, `HashSet.Remove`, `ToString`, `List.Insert` |
| | Rust | 2 | 6 | 0 | std `Command::output`, `.send`, `.is_dir`, `.map`, `.as_slice` |
| object vs static | C#, Rust, TypeScript | ~0 | 14 | 4 | C# capitalised properties read as types; C# partial-class bare calls read as static; Rust variable `ty` colliding with an imported module `ty`; `ToImmutable`, `into_boxed_slice`, `Promise.all` wrong links |

One reader, unblinded to the classifier, from call text only. This is a feasibility read, not an audit.
**Prototype error classes it found:**
1. Capitalised properties and fields read as types (C#).
2. An imported constant or module name that collides with a variable read as static (Rust `ty`; `RESET_STYLES`).
3. Bare calls inside C# partial classes read as static.
4. Rust cross-file `self.` calls read as inherited.

**Engine error class it found:** confident links from standard-library methods to same-named in-repo functions.
It concentrates in object and chained calls on common names, worst in Rust and C#.

## 5. What this means for CGF

- H1 (object vs static) should be **dropped**: there is no within-callee variation to speak of.
- H3 (inherited vs object) has no meaning in Rust, rests on a weak inheritance check elsewhere, and is collinear
  with step. **Drop it**, or move it to a between-callee design in a later study.
- H2 (chained vs object) is the only candidate. Its identifiable strata number in the hundreds per language in
  Java, Rust and PHP, before removing wrong links. Draft 3 should not be written until the precision audit
  below says what share of confident object and chained edges are real.
- Repositories with a low join rate (selenium, cypress, vscode, alphafold) fail the 0.80 floor as drafted.
- The hub-composition descriptive (CGF-D1) needs no outcome and can be computed from these scans with the
  real classifier.

## 6. Proposed next step, beyond CGF

**A precision audit of confident call edges by call kind.** For each voting language, hand-label a random
sample of confident cross-file object and chained edges, especially on common method names: is the target the
function actually called? The wrong-link class found here affects every study that uses the engine's call
graph:
- centrality, coupling and blast radius;
- the CGR and fix-radius results, which used confident edges.

It belongs with the ACC programme (step 1, accuracy).

## 7. Not computed (still owed if CGF continues)

- Events per callee and episode definitions (needs history; deferred until the design is reset).
- The ledger's held-out check for TypeScript, C#, Kotlin, C++ and PHP.
- Engine-vs-tree-sitter span disagreement.
- O1/O2 base rates (development set only, after freezing).
- Power (simulator not yet extended).
