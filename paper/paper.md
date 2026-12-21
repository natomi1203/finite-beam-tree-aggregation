# Finite-Beam Tree Aggregation: Controlled and Falsification Studies

> Markdown mirror of the canonical manuscript in `paper.tex`. Public-data results are unchanged; the synthetic pairing correction and expanded public-evidence record are incorporated here.

## Abstract

True-Sum preserves the total utility of eligible descendants, whereas Max preserves only the largest descendant utility. Neither guarantees a finite-beam purchase-retrieval gain. We test whether strictly earlier session history changes the True-Sum-minus-Max purchase Recall@600 contrast at width 1200 and branching factor 8. The author-authorized YOOCHOOSE locked aggregate does not support that interaction: −0.0218 percentage points (95% confidence interval (CI), −0.0555 to 0.0111; Holm p=.248). A separately frozen DIGINETICA execution likewise does not support it: −0.0098 points (95% CI, −0.1052 to 0.0817; Holm p=1.0).

In a distinct OTTO test, a label-blind frontier-only rank mixture did not demonstrate a Recall@600 advantage over either fixed rule: adaptive minus Max was −0.0065 points (95% CI, −0.0396 to 0.0263), and adaptive minus True-Sum was 0.0000 points (95% CI, −0.0102 to 0.0102); both Holm p=1.0. Estimates are not pooled. The release binds aggregates, protocols, runtime revisions, archived final-execution provenance, and review status, but does not redistribute protected rows or enable end-to-end regeneration. A corrected aggregation-matched synthetic map supersedes a historical map whose target selection differed by arm.

## 1. Motivation and question

With bounded fanout, logarithmic tree depth, fixed beam width, and bounded scoring cost, tree retrieval evaluates nodes in proportion to beam width, fanout, and depth. A target cannot be returned after an ancestor path is pruned.

Earlier non-pooled validation studies reported a negative but inconclusive RetailRocket estimate and a positive YOOCHOOSE estimate. They did not isolate teacher construction, tree structure, event density, catalog support, or pruning. We therefore ask whether adding strictly earlier session history to a matched teacher changes the True-Sum-minus-Max contrast under fixed public-data conditions. A separate OTTO study asks whether one frozen, label-blind frontier rule outperforms either fixed aggregation; it is not part of the factorial interaction.

## 2. Targets, student fitting, and retrieval

For request `u`, eligible item `i`, and a child `c` with nonempty eligible-descendant set `D(c)`, the targets are

\[
a_{sum}(u,c)=\sum_{i\in D(c)}q_T(u,i), \qquad
a_{max}(u,c)=\max_{i\in D(c)}q_T(u,i).
\]

True-Sum preserves total eligible-descendant utility. It is not generally a subtree-event probability or proof of better top-K retrieval. The released protocol uses these quantities as sampled student targets: one observed transaction is paired with 63 deterministic train-item negatives. Retrieval uses the fitted student without teacher scoring. Equation (1) therefore defines target construction on sampled support rather than an exhaustive run-time catalog sum. Unsampled items contribute zero; children without sampled descendants receive zero mass; and a zero-total sibling set is normalized uniformly over existing, unpadded children.

Training follows matched teacher context → target construction → student fitting. Inference follows student scores → finite beam → supporting first-prune target-path survival and primary Recall@600 of returned candidates. This is not a causal mediation model.

## 3. Matched public-data design

RetailRocket and YOOCHOOSE use independent chronological partitions. RetailRocket remains a historical validation comparison and its locked test is not reopened. YOOCHOOSE is the controlled-study dataset. Queries require at least five strictly earlier events, and candidates, training targets, and evaluable labels are restricted to train-observed items. Co-timestamped events are all scored using only earlier history and are appended together afterward.

Both teachers receive the same item features. The item-only teacher receives a constant context token and no session-derived value; the contextual teacher additionally receives strictly earlier item identities. The arms share teacher family, feature hashing, examples, optimizer, budget, calibration, student architecture, tree, and candidate universe. The uncalibrated score is click probability times post-click purchase probability. These statements describe the released protocol and reference interface. An archived execution proof binds the audited matrix, source commits, one locked-label aggregate, and its public summary; protected row-level traces are not public.

The design contains 12 teacher fits, 48 student fits, 96 validation cells, and 48 YOOCHOOSE locked-test cells. Factors are two contexts, two aggregations, branching factors 8/32, widths 600/1200, and seeds 16630/16631/16632. The primary cell is branching factor 8 and width 1200.

## 4. Estimand and inference

The primary interaction is

\[
(R_{history,sum}-R_{history,max})-(R_{item,sum}-R_{item,max}).
\]

The supporting endpoint replaces Recall by an indicator that the purchased item's ancestor remains after the first pruned frontier. Distinct purchased items at a shared timestamp remain distinct labels. Labels are averaged within session; the three seed-specific interactions are then averaged within session; sessions receive equal weight.

Inference uses 10,000 paired session-cluster bootstrap draws with seed 16630, percentile 95% intervals, and two-sided bootstrap tail proportions with a plus-one adjustment. Intervals are marginal; Holm correction applies to the two width-1200 endpoint p-values within each study.

Purchase timing determines when a query is issued. Candidate generation does not read or store the target identity, but the cohort is not outcome-independent. The YOOCHOOSE opening followed a technical trace audit and author authorization; independent review was not completed, and no contemporaneous dated decision record is available. A public status manifest distinguishes the audit, waiver, and missing independent approval. It is therefore described as an author-authorized aggregate, not independently decision-eligible confirmation.

## 5. Results

### 5.1 Synthetic reconciliation

The historical synthetic summary records seed-averaged Recall directions of 8 positive, 22 negative, and 2 tied. The recovered runner reproduces those cells but reveals that target selection hashed the aggregation label, so Sum and Max evaluated different targets and score vectors. A corrected runner holds target and scores fixed within each pair and yields 5 positive, 16 negative, and 11 tied Recall directions; first-prune directions are 12 positive, 11 negative, and 9 tied. With branching factor 32 and width 1200, all 24 corrected seed-level pairs tie because pruning first occurs on singleton leaves.

The historical artifact remains immutable but is superseded for synthetic inference by the corrected paired map. `evidence/synthetic_reference_reconciliation_v2.json` and `scripts/audit_synthetic_reference.py` document the correction. Neither map tests the public-data aggregates.

### 5.2 Validation and exploratory sweep

The author-waived YOOCHOOSE validation analysis reported a Recall interaction of +0.001 percentage points (95% CI, −0.020 to 0.023; Holm p=.905) and a path-survival interaction of −0.150 points (95% CI, −0.194 to −0.106; Holm p=.00040). The released validation summary binds its source revision, aggregate, trace audit, cohort counts, and review waiver; it supports aggregate-integrity checks but not regeneration from protected rows.

The separate data-free sweep used three seeds, 128 paired queries per cell, a 32,768-leaf 8-ary tree, target bonus 0.3, and a per-eligible-leaf increment in the target sibling block from 0.00 to 0.30. At width 600, mean Recall contrast changed from −7.55 points at 0.00 to +1.04 at 0.12 and +6.77 at 0.24. At width 1200 it changed from −4.17 to +0.26 over the first two values. At width 2400 the grid ranged from −1.30 to +0.78 points. This is a simulator counterexample, not public-data mechanism evidence.

### 5.3 YOOCHOOSE locked aggregate

After removing 72 exact duplicate rows, the locked aggregate contains 189,323 labels across 22,388 sessions. The primary Recall@600 interaction is −0.0218 percentage points (95% CI, −0.0555 to 0.0111; Holm p=.248). The supporting first-prune path-survival interaction is −0.0463 points (95% CI, −0.1021 to 0.0126; Holm p=.248). Neither endpoint supports the registered interaction. Sensitivity interactions are −0.0206 at (branching factor 8, width 600), +0.0238 at (32, 600), and +0.0081 at (32, 1200); they are descriptive and not pooled.

### 5.4 DIGINETICA execution

The original date-disjoint branch stopped with 618 eligible purchase sessions, below its 1,877-session threshold. A later frozen calendar split passed with 2,003 locked-test purchase sessions. The source preflight's 78,061 train-observed items and the fitting input's 18,995 events (16,350 views and 2,645 transactions) use different units. The public count-flow record distinguishes items, events, queries, sessions, and labels; row-level membership remains private.

Of 8,591 canonical locked purchase rows, 2,911 train-eligible labels were admitted across 2,003 sessions. Recall interaction was −0.0098 percentage points (95% CI, −0.1052 to 0.0817; Holm p=1.0); path survival was +0.0200 points (95% CI, −0.0993 to 0.1351; Holm p=1.0). Neither supports the interaction. DIGINETICA is not pooled with YOOCHOOSE.

### 5.5 OTTO adaptive rule

OTTO was preregistered separately from the factorial study. The release includes its frozen protocol, execution contract, validation and locked runtime bindings, and a commit-dated chronology. The protocol fixes the label-blind rank mixture and permitted frontier inputs before the locked evidence. No public independent-review record is available, and protected candidate rows remain unreleased. The aggregate records three arms, three seeds, two beam widths, separate 10,000-query validation/locked cohorts, and 9,852 locked session clusters at width 1200.

Adaptive minus Max Recall@600 was −0.0065 percentage points (95% CI, −0.0396 to 0.0263; Holm p=1.0). Adaptive minus True-Sum was 0.0000 points (95% CI, −0.0102 to 0.0102; Holm p=1.0). The test did not demonstrate an advantage over either fixed rule. The intervals remain compatible with small gains and losses, so this is nondetection rather than proof of no benefit. No noninferiority claim is made.

## 6. Limitations and reproducibility

The controlled results apply only to registered interactions in purchase-timed, train-item-eligible cohorts. They do not explain the historical dataset difference, establish causal mediation, demonstrate online lift, or transfer to arbitrary requests or catalogs. The corrected synthetic map and post-analysis sweep cannot strengthen those claims.

YOOCHOOSE and DIGINETICA used disclosed review waivers, and OTTO has no public independent-review record. The release now includes the validation summary, review status, count flow, runtime lineage, integrated ledger, OTTO protocol and bindings, historical and corrected synthetic records, and a YOOCHOOSE final-execution proof. That proof verifies the archived execution log, Git lineage, aggregate digest, and aggregate-to-summary mapping. The protected row-level files were not retained for live rehash, and the separate pending production-adapter binding does not bind this outcome. The verifier binds claim-bearing records and scans text for private markers; it verifies integrity, not statistical no-pooling or end-to-end regeneration.

## 7. AI-assisted review disclosure

General-purpose language models generated adversarial review questions and identified passages needing clarification. The author remains responsible for experimental values, citations, and conclusions. AI systems did not supply experimental outcomes.

## 8. Conclusion

Preserving total eligible-descendant utility does not by itself guarantee a finite-beam retrieval gain; the released simulator provides a counterexample. The YOOCHOOSE and DIGINETICA aggregates do not support the teacher-context interaction, and OTTO does not demonstrate an advantage for the frozen frontier-only rule. These unpooled results do not rule out either aggregation method, and the earlier cross-dataset difference remains unresolved. A future study could preregister one candidate-tree or search-budget manipulation and evaluate it on fresh held-out data without reopening existing locked tests.
