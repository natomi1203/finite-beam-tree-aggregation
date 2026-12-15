# Finite-Beam Tree Aggregation: Controlled and Falsification Studies

This repository is the public, self-contained release of the second PTD paper:

> **Finite-Beam Tree Aggregation: Controlled and Falsification Studies**

[Read the paper (PDF)](paper/paper.pdf) · [Read the source](paper/paper.tex)

## What this paper establishes

The paper evaluates a narrow, preregistered question: whether adding strictly
earlier session history to an otherwise matched purchase teacher changes the
relative Recall@600 behavior of true-sum-mass and max-descendant aggregation
under finite beam search.

Its evidence is deliberately separated rather than statistically pooled:

- **YOOCHOOSE controlled locked test:** the registered interaction was not
  supported (Recall@600: −0.0218 percentage points; 95% CI
  [−0.0555, +0.0111]; Holm-adjusted *p* = .248).
- **DIGINETICA external locked test:** the independently frozen calendar-split
  replication likewise did not support the interaction (−0.0098 points; 95%
  CI [−0.1052, +0.0817]; Holm-adjusted *p* = 1.0).
- **OTTO adaptive-rule falsification:** the registered frontier-only adaptive
  rule did not demonstrate an advantage over either fixed aggregation rule.
- **Synthetic analyses:** the stipulated generators admit both positive and
  negative contrasts. They are not public-data evidence and do not identify a
  real-data cause.

Accordingly, this release does **not** claim a universal winning aggregation
rule, a causal path-survival mechanism, or an explanation for the earlier
cross-dataset contrast. The YOOCHOOSE locked-label opening was authorized by
the author rather than an independent reviewer; this is an explicit limitation.

## Contents

- `paper/`: the three-page XeLaTeX manuscript, bibliography, Markdown source,
  and rendered PDF.
- `protocols/`: the registered controlled and DIGINETICA execution contracts,
  plus estimands.
- `evidence/`: immutable, aggregate-only reports. They contain no session
  rows, product identifiers, candidate lists, raw labels, or credentials.
- `reference/`: dependency-free reference code for tree aggregation and the
  factorial design.
- `scripts/verify_evidence.py`: recomputes SHA-256 bindings and enforces the
  no-pooling release boundary.

## Verify the aggregate evidence

```bash
python3 scripts/verify_evidence.py
```

Expected output:

```text
finite-beam evidence release: PASS (7 aggregate artifacts; pooling prohibited)
```

The verifier fails if a bound aggregate report changes or if a prohibited
private-location/credential marker appears in a public text file.

## Provenance and scope

This release was curated from the private research source at revision
`644160ff8d22f2296e11a9d4fc708014c9bac426`.

It intentionally excludes raw behavioral data, row-level candidates,
checkpoints, internal storage locations, local paths, identifiers, and
credentials. Public datasets remain subject to their original distribution
terms; this repository provides protocols and aggregate evidence rather than
redistributing them.

## License and AI disclosure

New reference code is Apache-2.0; see [CODE_LICENSE.md](CODE_LICENSE.md).
Narrative text and aggregate evidence retain CC BY 4.0 terms from the research
program. General-purpose language models were used only for adversarial review
questions and identifying passages that needed clarification. The author
checked the reported values and claim boundaries against the aggregate
artifacts; AI did not supply experimental outcomes or decide conclusions.
