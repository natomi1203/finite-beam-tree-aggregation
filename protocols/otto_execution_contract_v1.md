# OTTO validation execution contract v1

This document fixes the first confirmatory validation run for the third PTD
study. It is deliberately written before any validation candidate or label is
read. A later locked-test run requires a separately recorded validation freeze.

## Inputs

- Train input: `evidence/otto_train_input_sessionhash32_b0_v1.json`.
  It contains a deterministic one-in-32 complete-session sample of only events
  before the validation boundary.
- Candidate universe: the 1,814,472 items observed before that boundary.
- Query cohort: `evidence/otto_validation_cohort_10000_v1.json`, selected by
  smallest query-key hash from the target-blind purchase-timed contexts.
- No validation purchase item identity, validation statistic, test event, or
  locked-test artifact is an input to fitting or candidate generation.

## Model and condition grid

The public linear PTD implementation in `ptd-controlled-factorial/reference`
is used as an implementation dependency only. No prior checkpoint, trace, or
result is reused.

- Teacher: two-head hashed logistic model, strictly-earlier history context,
  seed-specific deterministic negative sampling, 262,144 features, history 20,
  four negatives per observed event, 500 fixed optimization iterations.
- Teacher fitting input: first 250,000 chronologically ordered rows of the
  already-frozen train-only session sample.
- Student targets: at most 5,000 observed train purchases, 64 candidates per
  target, sampled deterministically from the frozen train universe.
- Student: fixed-depth tree, 262,144 hash features, three epochs, learning
  rate 0.1, L2 1e-6, equal teacher and supervised loss weights.
- Tree: branching factor 32. Seeds: 16630, 16631, 16632.
- Fixed students: one `max_descendant` and one `true_sum_mass` student per
  seed. The adaptive arm combines only their same-seed node outputs with the
  already-registered label-blind rank-mixture gate.
- Beams: 600 and 1200; return depth: 600.

The condition set is therefore the six `(seed, beam_width)` cells crossed with
the three registered arms. No condition, seed, width, model limit, or gate
constant may be changed after candidate generation begins.

## Candidate and evaluation isolation

Candidate generation receives only opaque query keys and histories. It writes
private, immutable candidate and first-prune records, never targets or outcome
flags. Candidate files are checked for exactly 600 unique train-universe items
per query and matching query-sequence hashes.

Only after every validation cell passes candidate audit may a separate label
admission stage reconstruct labels from the source, match them by opaque query
key, and produce aggregate Recall@600 and path-survival reports. The locked
test remains sealed until the validation decision and all validation evidence
are frozen.

## Inference and decision vocabulary

The validation report uses session-cluster bootstrap with 10,000 resamples and
Holm adjustment over the two registered adaptive-versus-fixed comparisons for
the primary width 1200. Width 600 is sensitivity-only. The primary metric is
session-equal-weighted purchase Recall@600; first-prune path survival is a
supporting diagnostic, not a mediation claim. The non-inferiority margin is
-1.0 absolute Recall point relative to the better fixed arm.

Validation can authorize only a sealed locked-test candidate run. It cannot
authorize production deployment or a claim that path survival causes Recall.

## Resource and recovery limits

The initial validation run is CPU-only, with a 72 CPU-hour cap and a fresh,
private no-clobber output namespace. The six fixed student fits and 18
candidate cells may be resumed only from checkpoint files whose input and code
digests match their completion markers. A failed cell is preserved; it is not
overwritten or silently retried under the same identity.
