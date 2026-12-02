# AUTHOR LOCK — Linus Fast only

**AUTHOR LOCK · LINUS FAST ONLY · ORIGINALTEXT LÅST**

Ingen ändring av ord, stavning, interpunktion, radbrytning, struktur, titel eller litterär formulering, genom AI eller människa, får införas som auktoriserad text utan Linus Fasts uttryckliga, versionsspecifika godkännande. Analys och ändringsförslag hålls åtskilda från originalet. Låset är en styrregel; teknisk verkställighet beror på aktiverad granskningsgrind och branch protection.

## Scope
All own literary source texts, title, words, punctuation, spelling, spacing, stanza boundaries, ordering, translations and adapted versions. AI and human editors may only create separately labelled proposals; no substitution, cleanup, normalization, rewriting, deletion, or addition of authoritative text without explicit approval. Metadata, copyright notices and analysis may be updated without altering the literary text. Third-party rights and existing legal agreements remain unaffected.

## Approval contract
Only Linus Fast may approve. Proposed owner account: @Hybrismannen (repository owner; author must confirm personal exclusive control). The author examines before/after diff, work/version IDs, exact source and changed bytes. For a PR approve the exact head revision using review type Approve and body `AUTHOR-APPROVE <full head SHA>`. Any later revision invalidates approval. No AI or agent may impersonate author, submit this review, use owner's credentials to approve, or infer approval from silence or generic instruction. Owner-authored PRs cannot be self-approved using GitHub review; use a distinct proposing account or personally controlled alternative with an auditable approval mechanism. Do not share the owner account or token with automation.

## Implementation and limits
- Baseline records Git blob hashes for all 236 source/readable files at 1c98579307c243ce9d0be189307ca3485ebd114e. It is an inventory baseline, not validation of authorship or original-versus-derivative equivalence.
- `python3 tools/author_lock.py` rejects source drift and checks atlas / work-home text fidelity. Author-approved changes must include explicit manifest update in the reviewed PR. No automatic rebaseline.
- GitHub Action Author Lock / Author-only approval checks the exact PR head and approval text from the designated account. CODEOWNERS binds every path to that one account. Neither is a branch lock until enforced by repository rules. The source guard runs before generated corpus commits and website/wiki publication.
- Native activation: Settings > Branches or Rules > Rulesets, protect main; require pull request, 1 approval, code owner review, dismiss stale approvals, require status check Author-only approval, no bypass (including admins), block force pushes and deletion. Require the exact check from GitHub Actions if available. Use a separate proposing identity. Confirm owner account and revoke AI write access or any shared credentials. Review available plan/settings. Never grant bot bypass.
- Existing direct-push corpus generation will be blocked once PR protection is activated. Run generation on a proposal branch and review/merge through PR; no automatic main merge. Native GitHub Wiki is a separate editable repository; restrict its editing separately or disable it and use the protected Markdown source. Outside the repository copies/forks remain outside this control. GitHub admin can change rules; this is not an immutable cryptographic signature or an absolute external DRM.
- Current status: source code and baseline implemented; branch protection API unavailable, no rulesets returned at inspection. CI tests, actual required-check behavior and native enforcement not yet verified. HOLD for claiming technical prevention.

[Copyright](COPYRIGHT.md) · [Author declaration](harp/AUTHORSHIP-AND-RIGHTS.json) · [Baseline](harp/AUTHOR-LOCK-MANIFEST.json)

## References
GitHub (n.d.). About protected branches. https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches (Accessed 2 December 2026).
GitHub (n.d.). About code owners. https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners (Accessed 2 December 2026).
GitHub (n.d.). Reviewing proposed changes in a pull request. https://docs.github.com/en/pull-requests/how-tos/review-pull-requests/reviewing-proposed-changes-in-a-pull-request (Accessed 2 December 2026).
