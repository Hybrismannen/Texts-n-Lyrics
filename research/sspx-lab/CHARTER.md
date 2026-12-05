# Lab charter and execution gates

Separate five questions: (1) Are the constructs coherent and distinguishable? (2) Can independent humans apply them reliably? (3) Can code reproduce those judgements on unseen data? (4) Does the integrated model generalise under perturbation? (5) Does using it improve a concrete task or yield independently confirmed knowledge over existing alternatives?

| Gate | Work | Evidence required to advance |
|---|---|---|
| L0 Source freeze | Trace Pius original; record inconsistencies, claims and unknowns | Exact section/page/hash; HCC/owner scope decision |
| L1 Construct isolation | D1–D10 independent definitions, scope, counterexamples, boundary pairs | Expert critique, construct validity, no unresolved category leakage; merge/split/drop proposal allowed |
| L2 Gold & measurement | Separate pilots, annotation manual, interrater agreement | Independent raters, adjudication, prevalence and uncertainty; per-D acceptance |
| L3 Code | One testable module per dimension, rules and learned variants | Unit, integration, leakage tests; frozen interfaces; independent benchmark |
| L4 Architecture | Compare original 8-, 9-, 10-dimensional variants and layered alternatives | Out-of-sample comparison, ablations and calibration; explicit architecture decision |
| L5 External hard test | Locked model, unseen authors/lemmas/registers, perturbation and adversarial tests | Custodian-held gold, no tuning, per-language/domain failure map |
| L6 Incremental utility | Matched comparison against strongest alternatives and unaided human | Preregistered task outcomes, blinded adjudication, cost and uncertainty; negative results retained |
| L7 Genealogy & release | Reconstruct exact derivation, accepted and rejected claims, code/data lineage | Complete trace, HCC and author decision; RefA separate |

Genealogy begins at L0 and is maintained continuously, then audited at L7. The final gate must not be used to retroactively rewrite failed tests. Gates are sequential for each dimension; independent dimension pilots can run in parallel. No global pass by averaging a failing dimension away. A restricted-scope model may proceed only with explicit exclusion and independent retest. L5 and L6 cannot be satisfied by synthetic data, training data or internal reviews.

Authority: owner Linus Fast; HCC pre-merge consent for changes to SSPx definitions (Codex p.31); lab maintainer proposes only; independent language/semantic reviewers and data custodian roles are UNASSIGNED. Owner merges exact PR head personally; no auto merge, external release, recruitment or rights changes. See [Author Lock](../../../AUTHOR-LOCK.md) and [HARP](../../../harp/README.md).
