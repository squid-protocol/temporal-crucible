# HUBSEC — do security fixes land in files that hold a call hub? (DRAFT, before design review)

**Status:** draft. No position of any security fix in these repositories has been looked at.
**Lead:** curl only. Re-measured with gitgalaxy `9c3dd92235` (`docs/cgr_curl.md`), CVE fixes land in hub-hosting files more
than other fixes of the same file size: OR 2.31 with resolved calls on the same files, 2.12 with all files (v3c label).
CGK-F1, pooled over curl, OpenSSL, nDPI and libxml2-era data with the older engine, was 1.16, not significant.

## Prior work

- Zimmermann, Nagappan and Williams (ICST 2010, Windows Vista): classical metrics predict vulnerable binaries with high
  precision and low recall; actual dependencies give lower precision and substantially higher recall.
- Zimmermann and Nagappan (ICSE 2008, Windows Server 2003): network centrality on dependency graphs marks units likely to have
  defects. Defects, not vulnerabilities.
- Shin, Meneely, Williams and Osborne (TSE 2011, Firefox and the RHEL kernel): complexity, churn and developer activity
  predict vulnerable files. Their network measures describe developers, not calls.
- Li and Paxson (CCS 2017, 682 projects): security patches are smaller and more localized than other bug fixes.

This extends them: fix against fix (not vulnerable against clean), function-level call hubs, equal file size, C libraries.

## Claim

> **HUBSEC-H1.** At equal repository, period and file size, a source file touched by a security fix hosts a call hub more often
> than a source file touched by another fix. Direction: odds ratio above 1.

> **HUBSEC-H2 (only read if H1 is supported).** The same, also at equal recent change activity.

## Data

| repository | security fixes touching source (any label source) | fix x file units |
|---|---|---|
| PostgreSQL | 184 | 728 |
| harfbuzz | 92 | 132 |
| libtiff | 72 | 112 |
| libarchive | 43 | 48 |
| redis | 42 | 99 |
| libpng | 34 | 83 |
| libexif | 32 | 43 |
| file | 29 | 32 |
| expat | 20 | 24 |

- curl, OpenSSL, nDPI and libxml2 are excluded: their security fixes were already scored in this cell.
- libgit2 (28 fixes) is excluded: both of its fix labels are under the 0.70 gate. FreeBSD is excluded for size.
- harfbuzz and libarchive were network-study repositories, and PostgreSQL and redis were CGR repositories. Their networks were
  scored, but none of their security fixes was. Sensitivity S1 leaves these four out.
- **Security fix:** a non-merge commit on the default branch that an OSV advisory names as a fix (dump `osv-20261110`), or the
  repo's `events/<repo>.json` names as `security-fix`, or whose message names a CVE id. It must touch 1 to 50 source files.
- **Other fix:** `tools/xc_harvest.py` class `other-fix` after `fixlike_v2` rules v3c, minus every security fix.
- **Source file:** `.c .h .cc .cpp .hh .hpp`, outside tests, fuzzers, examples, contrib, docs and bundled dependencies.

## Measurement

- Snapshots: the last first-parent commit before each calendar quarter that precedes a security fix or another fix.
- Engine: gitgalaxy `9c3dd92235`, git history off. Calls: resolved `fcall_data`, kind `call`, guessed steps left out.
- Hub: a function in the top 1% by number of distinct callers, as in CGK-F1. Exposure: the file hosts at least one.
- Unit: fix x touched source file, with the file present in the latest snapshot strictly before the fix.

## Test

- Strata: repository x file-size quintile (functions in the file, within repository) x period (terciles of that repository's
  security-fix dates). Mantel-Haenszel log odds ratio per repository.
- Standard error: bootstrap by file and by commit; the larger is used.
- A repository is evaluable with at least 20 security units and at least 3 expected exposed security units.
- Pooling: DerSimonian-Laird random effects over evaluable repositories.
- **H1 is supported** if the 95% interval is wholly above 1 and at least two thirds of evaluable repositories are above 1.
  Wholly below 1 is "contradicted". Including 1 is "not detected". Fewer than 5 evaluable repositories is "not evaluable".
- H2 adds the tercile of commits touching the file in the previous year to the strata, same rule.

## Power

Simulated from curl's exposure rates and the counts above (`tools` not needed; seed 2982): a true pooled odds ratio of 2.0 is
detected 88% of the time, 1.75 72%, 1.5 51%, 1.3 32%. With no effect the lower bound passes 7% of the time, above the nominal
2.5%, before the two-thirds rule. **A null therefore cannot rule out an odds ratio of 1.5 or less.**

## Gates before scoring

1. Scan completeness: source files in the scan / in `git ls-tree` at least 0.90 per repository, or it is dropped by name.
2. Label audit, blind to network position: 25 security fixes and 25 other fixes per repository, judged from message and diff.
   Precision under 0.70 on either label drops the repository to descriptive.
3. Placebo: with the hub flag shuffled within strata, the lower bound must exceed 1 in at most 5% of 1,000 runs.
4. Largest commit's share of each repository's units is reported.

## Sensitivities (reported, do not change the verdict)

S1 without the four repositories seen in earlier network studies. S2 advisory-named fixes only (OSV or events file).
S3 name-matched calls. S4 hubs as the top 2% and top 0.5%. S5 one unit per file and class. S6 security fixes against non-fix
commits.
