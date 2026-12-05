# Engineering workbench

## Architecture candidates (none selected)
A8: D1–D8 semantic multilabel. A9: add D9 as ninth dimension (Codex pp.31,33). A10: add D10 as tenth (p.30). AL: D1–D8 contextual semantic labels; D9 acoustic observation and D10 pragmatic transformation as separate typed operators. Compare these with a classical unstructured WSD/embedding baseline, not assume AL is canonical. Original amplitude formulation is nonnegative/probability candidate only if empirically identifiable; complex amplitude/phase and projection formalism require explicitly falsifiable predictions over classical alternatives. No physical quantum claim.

## Components and contract
- Ingest and rights-gated immutable manifest; split custodian; canonical Unicode offsets, text version, language and modality.
- Per-D candidate adapters (rules, learned and LLM where lawful). Function contract: input target occurrence, context, available modality, model revision; output marginal p∈[0,1] or null, evidence and abstention reason. D9/D10 typed auxiliary outputs in addition to binary target. The `src/contracts.py` registry and output validation enforce independent dimensions, not a semantic classifier. No dummy predictions exported as real results.
- Train-only dictionary/majority baseline, context model, individual D classifiers, then joint and operator architectures; freeze code, hyperparameters, dependencies, training IDs and seed. Test minimal pairs, negative controls, modality missingness, duplicated versions, source drift, context removal and label invariance. Compare on same input modalities.
- `src/evaluate.py` validates exact prediction IDs, explicit all-D labels, computes point metrics and hashes. Gold null means unknown; prediction null means abstain. No external dependencies. `src/contracts.py` validates split groups and evidence requirements for individual prediction records. Synthetic tests only.
- Future modules: gold reliability and cluster CI; train-only lexical/POS and stronger WSD/MIPVU/audio/pragmatic baseline adapters; per-D classifier implementation with evidence; data versioning; calibration; utility evaluator; full trace audit. These are engineering tasks, not claims of implemented functionality.
- CI tests can be run manually with command in README. Existing repository workflows are untouched to preserve author governance. For each run log machine, exact Python version, seed, input hashes, code revision and outputs. No automated full-corpus run.

See [source trace](GENEALOGY.md), [per-D protocols](DIMENSIONS.md), [evaluation](EVALUATION.md).

## Initial technical verification

12/12 unit tests passed on Python 3.13.5 against five files whose Git blob IDs exactly match commit `f5287b3aec4ce51d65f061fd1352334ff34faedc`. [Receipt](verification/2026-12-05.md). This is not a full pipeline, classifier, statistical validity or empirical test. The evaluator's current input contract is intentionally minimal; it does not yet verify all rights, gold provenance, manifest completeness, disjoint lemma challenge, near-duplicate leakage or evidence spans. Implement and independently test those validators before L3/L5. No workflow changes.
