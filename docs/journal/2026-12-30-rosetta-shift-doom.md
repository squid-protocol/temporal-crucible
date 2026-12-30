---
date: 2026-12-30
title: Do keyword-rosetta language shifts find the same function in translated DOOM ports? (exploratory)
type: exploratory
status: scored
verdict: n/a
theme: fingerprints
ids:
docs: docs/rosetta_shift_doom_exploratory.md
links: gitgalaxy#11155; keyword-rosetta#212
takehome: Name-blind signal vectors put the right function in the top 10 for 32.9% of C DOOM functions across 7 translated ports (chance 1.2%); adding a language shift learned only from keyword-rosetta raises that to just 34.6%, mostly through Scheme, while a shift learned from the port's own pairs reaches 41.9%, because the corpus plants equal counts in every language and so cannot show what translation loses (pointers, macros).
---

## Question

If language shifts are learned only from keyword-rosetta, do they help find the same function in real translated code the corpus has never seen?

## Why we asked

GitGalaxy Claim 14 says learned Rosetta transforms improve cross-language retrieval 3.5x to 5.0x, but gives no plain hit rate and does not say what they were fitted on. The owner's reading was that the shifts found in keyword-rosetta are what let functions be found across languages.

## What we did

Scanned `linuxdoom`, 7 translated ports (Go, Scheme, Crystal, Dart, Java, Kotlin, C#) and the corpus with one engine. Ranked every port function against each C function by signal counts alone, with names used only as the answer key (2,809 pairs). Compared no correction, the corpus shift, the wrong language's corpus shift, and a shift learned from the port's own pairs on held-out files. The plan was written before scoring; there was no outside review.

## What we found

- **Signals alone work across languages:** top-10 32.9%, top-1 10.9% (chance 1.2% and 0.1%; length only 5.2% and 0.6%).
- **The corpus shift adds little:** top-10 34.6% (+1.7 points [+0.9, +2.5]), and it beats the wrong-language shift (+2.5 [+1.5, +3.4]). Top-1 does not move.
- **It is fragile:** 4 of 7 ports improve; without Scheme the gain is +0.8 points.
- **A fixed shift per port does help when learned from real pairs:** top-10 41.9%.
- **Why (post hoc):** the largest real shifts are mostly lost pointers and macros, where the corpus shows about zero.

## Take-home

The signals carry cross-language matching, not the keyword-rosetta shifts. Planting equal counts in every language makes the corpus good at catching engine errors and poor at teaching what translation changes.

## What it changed

Nothing in the engine. Claim 14's 3.5x-5.0x line needs a source or a correction. Next test: learn shifts from real translated code and score them on a different program in the same languages, which would separate a language's shift from DOOM's.
