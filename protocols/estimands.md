# Registered estimands and identification boundary

Let \(R_{t,a,b}\) denote mean purchase Recall@600 for matched ESMM teacher
context \(t\), aggregation \(a\), and search width \(b\), averaged only
according to the frozen paired analysis. The teacher levels are item-only ESMM
and session-contextual ESMM; architecture, rows, sampling, optimization,
training budget, and train-only calibration are held fixed.

## Primary estimand

At width 1200, the primary difference-in-differences interaction is

\[
\Delta_{T\times A}^{1200}
=
(R_{\mathrm{session\ context},\mathrm{sum},1200}
-R_{\mathrm{session\ context},\mathrm{max},1200})
-(R_{\mathrm{item\ only},\mathrm{sum},1200}
-R_{\mathrm{item\ only},\mathrm{max},1200}).
\]

Within each session and seed, the two aggregation differences are subtracted;
the three seed-specific interactions are then averaged within session. The
mean session interaction and its interval are computed with 10,000 paired
session-cluster bootstrap draws using seed 16630. A positive estimate means
that access to strictly earlier session history increases the relative
advantage of true-sum aggregation at the registered primary width. It does not
prove that path survival causally mediates the effect.

The completed item-rate YOOCHOOSE validation is historical evidence. It is not
an arm of this matched experiment and contributes no row to this estimand.

## Width sensitivity

The same matched interaction at width 600 is a sensitivity estimand. The difference
between the width-600 and width-1200 interactions is descriptive beam
moderation unless a later frozen contract promotes it to a multiplicity-
controlled primary contrast before final outcome access.

## Secondary diagnostics

- first-prune correct-purchase path survival;
- candidate-set overlap;
- finite-beam latency and peak accelerator memory;
- per-seed and predeclared subgroup estimates.

These diagnostics cannot replace the primary Recall@600 interaction. A path-
survival contrast is not causal mediation evidence.

## Evidence rule

The publication decision must separately report collection completeness,
analysis readiness, statistical sufficiency, and decision eligibility. Missing
cells, incomplete seed pairing, changed teacher or student checkpoint identity,
mutable inputs, post-outcome design changes, or absent independent audit
produce evidence rejection rather than a favorable or unfavorable model
conclusion. The primary label is positive only when the 95% interval is above
zero, negative only when it is below zero, and otherwise null or inconclusive.
