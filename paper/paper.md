# Finite-Beam Tree Aggregation: Controlled and Falsification Studies

## Abstract

Information-preserving descendant aggregation can help purchase-aware tree retrieval in one validation setting and fail to do so in another. Those observations do not identify why the contrasts differ. We preregister a controlled factorial study on RetailRocket and YOOCHOOSE, a separately frozen DIGINETICA feasibility protocol, and an independent adaptive-rule falsification study on OTTO. The primary controlled estimand is the width-1200 interaction between matched teacher context and aggregation: the difference in the true-sum-mass minus max-descendant purchase Recall@600 contrast between an item-only sampled two-head purchase teacher and a teacher receiving strictly earlier session history. The adaptive study has a different estimand: a label-blind frontier-only rank mixture versus each fixed aggregation rule. A 192-cell synthetic mechanism map, a validation-only YOOCHOOSE analysis, one audit-gated YOOCHOOSE locked-test aggregate, and one separately frozen OTTO locked-test aggregate are reported without pooling estimates. The YOOCHOOSE locked-test opening was authorized by the study author after trace audit, not independently reviewed.

## 1. Motivation and prior evidence

The first PTD paper reported two independent, non-pooled validation studies. RetailRocket did not support a width-1200 true-sum superiority contrast, whereas YOOCHOOSE did so on validation data. Neither result identifies the source of their difference. Teacher construction, tree shape, catalog support, event density, and finite-beam pruning differ simultaneously across the studies. We therefore treat finite-beam reachability as a testable hypothesis rather than an established explanation.

## 2. Research question and falsification

The confirmatory question is whether strictly earlier session context in an otherwise matched sampled two-head purchase teacher changes the relative Recall@600 effect of true-sum-mass versus max-descendant at beam width 1200 and branching factor 8. The claim is weakened when the interaction is null or negative in either dataset after the registered Holm correction. It is further weakened if the supporting path-survival interaction is absent, reverses, or separates from Recall. A positive interaction is not evidence that path survival causally mediates Recall.

## 3. Synthetic controlled boundary map

The synthetic experiment holds a 32,768-item catalog fixed and crosses teacher context, tree branching (8 or 32), purchase-signal density (0.02 or 0.10), descendant mass concentration, aggregation, beam width (600 or 1200), and seeds 16630/16631/16632. The resulting 192 cells are a mechanism map. They are not an external validation, do not estimate online effects, and do not determine the public-data analysis choices.

The completed map uses 256 deterministic queries per cell. After averaging the
three fixed seeds, the true-sum minus max Recall contrast is positive in 8,
negative in 22, and zero in 2 of the 32 matched non-seed factor combinations.
Path-survival and Recall contrasts have the same nonzero direction in 24 of 29
comparisons. These counts describe the stipulated score generator only: they
show that it permits condition-dependent signs, not that any real-data factor
has been identified or that path survival mediates Recall.

### Exploratory descendant-mass sweep

After the registered analyses, a separate data-free sweep held the synthetic
8-ary tree and local target bonus fixed while varying extra descendant mass in
the target sibling block from 0.00 to 0.30. At width 600, the mean true-sum
minus max Recall@600 contrast changed from −7.55 points at mass 0.00 to +1.04
at 0.12 and +6.77 at 0.24. At width 1200 it changed from −4.17 to +0.26 over
the first two values; at width 2400 it was near zero across much of the grid.
This is a constructive counterexample to a universal ordering inside the
stipulated generator. It neither identifies descendant mass in public data nor
establishes a causal path-survival mechanism or explains earlier cross-dataset
contrasts.

## 4. Controlled public-data study and external-validation protocol

RetailRocket and YOOCHOOSE are normalized independently with time-ordered partitions. RetailRocket remains validation-only because its historical locked test is not reopened. YOOCHOOSE retains a new locked test that may be opened only after the matched-teacher validation contract is frozen. Every query requires at least five strictly earlier events; candidates, targets, and labels are restricted to train-observed items. Each dataset has matched item-only and contextual sampled two-head teachers for each seed. A frozen teacher is shared across all candidate-stage conditions for that dataset, teacher arm, and seed.

The validation design contains 12 teacher fits, 48 student fits, and 96 inference cells. The YOOCHOOSE locked-test confirmation adds 48 inference cells only after validation freeze. Raw events, row-level candidates, identifiers, internal paths, and credentials are never published. No RetailRocket locked-test artifact is accessed or rerun.

The original DIGINETICA date-disjoint feasibility branch stopped with 618 eligible purchase sessions, below its preregistered 1,877 threshold, before fitting or label admission. We preserve that stop. A separately frozen calendar-split execution bound the same official archive before fitting, used leakage-safe within-session ordering, and passed its prefit gate with 2,003 locked-test purchase sessions. It retained the same two teacher contexts, aggregation arms, tree branching factors 8 and 32, widths 600 and 1200, and seeds 16630/16631/16632; it is not pooled with YOOCHOOSE.

## 5. Estimands and inference

For each dataset, the primary estimand is

\[
 (R_{context,sum}-R_{context,max})-(R_{item,sum}-R_{item,max}),
\]

where (R) is user- or session-cluster-equal-weighted purchase Recall@600 at beam 1200 and branching factor 8. The supporting endpoint substitutes first-prune correct-purchase path survival. Paired cluster bootstrap uses 10,000 draws and seed 16630. YOOCHOOSE locked-test Recall and path survival form the two-member Holm family. RetailRocket remains a separate validation-only comparison. Width 600 and branching factor 32 are registered sensitivities; no cross-dataset effect is pooled.

## 6. Implementation status and results

The public reference now implements the matched teacher, a trainable
local-sibling PTD node scorer, finite-beam tree traversal, target-blind
purchase-timed contexts, packed candidate-trace checks, and aggregate-only
finalization. The 48-cell YOOCHOOSE validation matrix completed and a second
post-admission audit verified every trace's frozen digest, tree, candidate
shape, uniqueness, and prefix validity. The analysis canonicalized 71 raw
duplicate purchase-label rows across 70 exact keys, leaving 238,246 labels in
37,523 session clusters. This post-freeze data-quality amendment is reported
in the protocol and artifact.

This validation analysis was explicitly enabled by an author waiver of the
independent-review gate. It is not a confirmatory result and did not determine
the locked-test specification or model selection. At branching factor 8 and beam width
1200, the seed-averaged, session-cluster paired interaction in Recall@600 was
+0.001 percentage points (95% CI [−0.020, +0.023], Holm-adjusted p = .905).
The supporting first-prune path-survival interaction was −0.150 percentage
points (95% CI [−0.194, −0.106], Holm-adjusted p = .00040). Thus this result
does not support the preregistered teacher-context explanation; its supporting
indicator moves in the opposite direction. Registered sensitivity cells are
descriptive only and do not repair this conclusion.

After candidate generation, the complete 48-trace locked-test matrix was
audited for bound SHA-256 identities, rebuilt trees, 600 unique candidate codes
per query, and valid first-prune prefixes. The author then authorized one
aggregate-only label admission; independent review was not completed. The
locked test contains 189,323 canonical purchase labels in 22,388 session
clusters after removing 72 exact duplicate rows. At the preregistered primary
cell (branching factor 8, width 1200), the Recall@600 interaction was −0.0218
percentage points (95% CI [−0.0555, +0.0111], Holm-adjusted p = .248). The
supporting path-survival interaction was −0.0463 percentage points (95% CI
[−0.1021, +0.0126], Holm-adjusted p = .248). Neither registered endpoint
rejects the null. The locked result therefore does not support the
teacher-context interaction hypothesis; it does not identify why the earlier
cross-dataset validation contrasts differed. Width 600 and branching factor 32
remain registered descriptive sensitivities and were not used for selection.

In the separately frozen calendar-split DIGINETICA execution, all 48 validation
traces were fixed and evaluated before all 48 locked-test traces were fixed and
admitted once. The primary locked Recall@600 interaction was −0.0098 percentage
points (95% CI [−0.1052, +0.0817], Holm-adjusted p = 1.0); the supporting path
survival interaction was +0.0200 points (95% CI [−0.0993, +0.1351], Holm-adjusted
p = 1.0). Neither endpoint supports the interaction. The calendar split was
selected using source coverage and eligible-cluster counts before model fitting,
not arm outcomes; this does not identify the historical cross-dataset contrast.

## 7. Adaptive-rule falsification study

The OTTO study was preregistered independently from the factorial study. It
tests whether a label-blind, structure-and-frontier-only rank mixture of
max-descendant and true-sum-mass can be non-inferior to fixed aggregation while
improving robustness. Its rule, inputs, tree seeds, beams, candidate matrix,
and cluster-bootstrap procedure were frozen before label admission. It is not
a new factorial cell, does not alter the YOOCHOOSE model selection, and does
not pool a p-value, confidence interval, or effect size with the teacher-context
interaction.

OTTO used separate 10,000-query validation and locked-test cohorts. The locked
candidate matrix contained all 18 registered cells (three arms, three seeds,
two beam widths) before one aggregate-only outcome admission. At the primary
beam width 1200, across 9,852 session clusters, adaptive minus max-descendant
Recall@600 was −0.0065 percentage points (95% CI [−0.0396, +0.0263],
Holm-adjusted p=1.0); adaptive minus true-sum-mass was 0.0000 points (95% CI
[−0.0102, +0.0102], Holm-adjusted p=1.0). Beam 600 was sensitivity-only and
also non-significant. The supporting path-survival diagnostic neither proves
mediation nor rescues the null primary result.

Thus the adaptive study falsifies a simple practical resolution of the
boundary problem: the registered frontier-only gate did not demonstrate a
robust advantage over fixed rules. It also does not establish a universal
fixed-rule winner or prove that the same factors explain the historical
RetailRocket/YOOCHOOSE contrast.

## 8. Limits

The controlled design can identify its registered teacher-context interaction within each new public-data implementation. It cannot prove that this interaction explains the historical cross-study difference, that first-prune survival mediates Recall, or that the result transfers to production. The adaptive OTTO result is a falsification of one specified gate, not a test of every possible adaptive policy. The separate DIGINETICA protocol is an external validation, not a causal test: even agreement or disagreement across the studies will not by itself identify why their effects differ.

`evidence/integrated_evidence_ledger_v1.json` binds the six aggregate sources
used across this manuscript and prohibits pooling their effect estimates. The
post-preregistration mass sweep remains generator evidence only.
