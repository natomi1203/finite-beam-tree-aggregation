# Finite-Beam Tree Aggregation: Controlled and Falsification Studies

This repository is the public, self-contained release of the second PTD paper:

> **Finite-Beam Tree Aggregation: Controlled and Falsification Studies**

## Publication status

This public GitHub repository is the intended publication endpoint for the paper, and the author's GitHub profile lists the paper and PDF under Research. No conference or journal submission target is asserted for this release; venue-specific page-limit, anonymity, and submission-policy checks are therefore not applicable unless a future venue submission is separately planned.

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
- **OTTO adaptive-rule falsification:** the frozen frontier-only adaptive
  rule did not demonstrate an advantage over either fixed aggregation rule.
- **Synthetic analyses:** the historical 8/22/2 direction counts reproduce
  byte-for-byte, but their runner changed the target with the aggregation arm.
  The corrected aggregation-matched map yields 5 positive, 16 negative, and 11
  tied Recall directions. The old artifact remains immutable and is superseded
  for inference. Synthetic results are not public-data evidence.

Accordingly, this release does **not** claim a universal winning aggregation
rule, a causal path-survival mechanism, or an explanation for the earlier
cross-dataset contrast. The YOOCHOOSE locked-label opening was authorized by
the author rather than an independent reviewer; this is an explicit limitation.

## Contents

- `paper/`: the canonical LaTeX manuscript, bibliography, synchronized
  Markdown mirror, and rendered PDF.
- `protocols/`: controlled, DIGINETICA, and OTTO execution contracts, estimands,
  and the sampled-target edge-case policy.
- `evidence/`: immutable, aggregate-only reports. They contain no session
  rows, product identifiers, candidate lists, raw labels, or credentials.
- `reference/`: dependency-free reference code for tree aggregation and the
  factorial design.
- `scripts/verify_evidence.py`: recomputes SHA-256 bindings and enforces the
  public release boundary.
- `scripts/audit_synthetic_reference.py`: checks the reproduced historical
  artifact, target-pairing defect, corrected map, and reconciliation record.
- `scripts/run_synthetic_boundary_historical_v1.py`: byte-matched historical
  runner retained for provenance; it must not be used for matched contrasts.
- `scripts/run_synthetic_boundary_paired.py`: corrected paired synthetic runner.
- `scripts/verify_yoochoose_final_execution_proof.py`: verifies the public
  execution proof and, when supplied by an authorized reviewer, the protected
  session log and source Git history.

## Verify the aggregate evidence

```bash
python3 scripts/verify_evidence.py
```

Expected output:

```text
finite-beam evidence release: PASS (25 hash-bound records; ledger and review gates verified)
```

The verifier fails if a bound aggregate report changes or if a prohibited
private-location/credential marker appears in a public text file. It checks
artifact integrity, ledger bindings, review disclosure, and the private-marker
boundary; it does not reproduce protected executions. To audit the historical
and corrected synthetic artifacts, run
`python3 scripts/audit_synthetic_reference.py`.

The YOOCHOOSE final-execution proof publicly binds the archived-log digest,
event-record digests, source commits, audited 48-trace matrix, locked aggregate,
and committed summary. The row-level protected files and the private log are not
redistributed, and the proof is not independent review.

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
