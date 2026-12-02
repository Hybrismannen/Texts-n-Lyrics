# Corrective WP01 — Author Lock remediation

Date: 2026-12-02. Baseline: 5cd7b853cb93ca1c0e060a0555554d6ad8bafd3a. Status: PATCH_PREPARED / CI_AND_AUTHOR_REVIEW_PENDING.

## Root cause and evidence
The previous corpus and wiki executions failed at Editorial transcript drift for W-e56397495026. Work-home display title uses an en dash; the atlas transcript title uses a hyphen. The join used exact title equality. Both registered editorial home blocks were independently compared with their locked transcript files using the existing fence-rendering rule (terminal whitespace trim and LF). Both matched. All 236 protected original/readable Git blob hashes match the existing manifest, with no extras. No claim of author-approved original equivalence is made.

## Delivered change
- Explicit work-ID / source-path bindings, with complete coverage and uniqueness checks against the current atlas and protected manifest.
- Fail-closed validation of missing, duplicated or unprotected bindings; source bytes and displayed transcript checks remain intact.
- Regression tests and a read-only integrity workflow. No publication or automatic approval.
- No changes to original/readable files, literary wording, manifest, title or existing provenance ledgers.

## Acceptance
Requires actual CI success and an exact-revision human review under AUTHOR-LOCK.md. The branch protection configuration and identity/approval workflow still need owner verification. WP02 remains separate: rights notice reconciliation, generated-output isolation and deployment controls. Production HOLD is unchanged. No promotion to main is authorized by this report.
