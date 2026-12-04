# AUTHOR LOCK — Linus Fast only · Owner-controlled merge v3

**AUTHOR LOCK · LINUS FAST ONLY · ORIGINALTEXT LÅST**

Owner directive 2026-12-04: no second human account is required. The purpose is to protect the author's text against AI and external modification, not to prevent the author from acting. This supersedes the earlier requirement for a separate PR proposer and GitHub Approve review. It does not approve any proposed literary text, manifest change, analytical claim or release.

## Scope
All own literary source texts, title, words, punctuation, spelling, spacing, stanza boundaries, ordering, translations and adapted versions. AI and human editors may only create separately labelled proposals; no substitution, cleanup, normalization, rewriting, deletion, or addition of authoritative text without the author's explicit approval. Metadata, copyright notices and analysis may be proposed without altering the literary text. Third-party rights and existing legal agreements remain unaffected.

## Owner-controlled acceptance
Only Linus Fast, personally operating the owner account @Hybrismannen (GitHub ID 127762861), may authorize an exact PR head for incorporation. Review the diff, exact head SHA, source/manifest changes, work IDs and current validation results in GitHub. Personally merge via the GitHub UI after review. Optional personal PR comment: `AUTHOR-APPROVE <full head SHA>` is an audit note only, not an authentication mechanism or a substitute for the personal merge. A changed head requires renewed review. A merge of the reviewed head is the owner acceptance event; it does not mean every AI analysis is independently verified, nor does it grant RefA or external publication clearance.

AI, plugins, scripts and external people may prepare proposal branches and PRs but may not merge into main, approve as the author, impersonate the author, alter the protection rules, or use the author's personal token/session to execute protected operations. No account duplication requirement. Use a distinct GitHub App installation principal without admin/bypass privileges; a user-scoped integration acting as the owner cannot be technically distinguished from the owner by an owner-role bypass. Do not activate that bypass while such access remains. Remove or restrict such access before owner activation. No other administrator may have bypass rights.

## Native enforcement — owner setup required
See [Owner-lock setup](governance/OWNER-LOCK-SETUP.md). The existing active ruleset currently requires a self-impossible code-owner review; migrate it to an owner-only update gate. Keep it Active, target default branch, require PR, restrict updates, and add only Repository admin to bypass list in For pull requests only mode (only if the sole admin is the author, and no integration inherits this identity). Set required approving reviews to zero, disable code-owner and last-push approval requirements. No bot bypass. Preserve deletion/force-push restrictions, and preferably maintain an independent no-bypass integrity ruleset requiring PR and technical checks. Do not use a blanket rule disable or an Always allow bypass. Native setup and negative permission tests remain mandatory. If PR-only bypass is unavailable, stop and retain current protection pending an equivalent owner-only design.

## Source guard and evidence
- `python3 tools/author_lock.py` compares current source and readable bytes to the locked manifest, and checks atlas / work-home text fidelity. Author-approved changes must include explicit manifest update in the reviewed PR. No automatic rebaseline.
- Author Lock CI checks the candidate's source integrity, not the identity or consent of a human reviewer. CI cannot independently validate author approval or a changed manifest. Compare source/manifest diff against the trusted base before accepting.
- A merged PR audit records the actual merger ID and merged head; a matching ID alone is insufficient if an integration can use the owner's credentials.
- No automatic main merge; do not enable auto-merge. Native Wiki is a separate editable repository; restrict editing separately or retain protected Markdown source.
- Prior approval-model history remains in [the previous revision](https://github.com/Hybrismannen/Texts-n-Lyrics/blob/24c1f61e402e77b9344e29c9431eb57778c2fd82/AUTHOR-LOCK.md). PR #9 hardening must be reconciled with this revised owner contract before integration; do not blindly merge conflicting approval workflows.

## State
Candidate implementation only. Native ruleset remains unchanged until owner completes setup. Author acceptance, Brand output review and RefA remain HOLD; no approval or publication is inferred.

[Copyright](COPYRIGHT.md) · [Author declaration](harp/AUTHORSHIP-AND-RIGHTS.json) · [Baseline](harp/AUTHOR-LOCK-MANIFEST.json).
