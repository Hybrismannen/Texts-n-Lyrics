# AUTHOR LOCK v2 — Linus Fast only

**AUTHOR LOCK · LINUS FAST ONLY · ORIGINALTEXT LÅST**

Inga ändringar av mina egna litterära texter, titlar, stavning, interpunktion, radbrytningar, struktur eller formuleringar får införas utan mitt uttryckliga, versionsspecifika godkännande. AI och andra personer får lämna separata förslag men saknar eget ändringsmandat. Lagstadgade undantag, gällande avtal och tredje mans rättigheter påverkas inte.

## Status
Security-hardening proposal; not activated. Ruleset 28596888 remains active with no bypass. No literary source change authorized. Baseline 5cd7b853cb93ca1c0e060a0555554d6ad8bafd3a; 236 original/readable files and 749 protected files total. Negative-control PR #8, initiated by the assistant, was attributed to Hybrismannen. Critical identity-separation failure; no human-only approval inferred.

## Controls
- Full byte and mode inventory covers originals/, readable/, wiki/, catalog/, docs/, analytics/unique_text_index.*, harp/data/works.json, harp/data/versions.json and publication-library/registry/work-bridge.json. Strict scope deliberately includes metadata and rendering files, so even benign metadata rebuilds in these surfaces need review. Protected inventory: harp/AUTHOR-LOCK-PROTECTED.json. Legacy source manifest independently cross-checked. No automatic rebaseline.
- Trusted-base comparison covers protected surfaces, .github/, tools/, rights declarations and lock manifests. An edited manifest cannot hide a change relative to the prior Git tree. Candidate inventory equality is NOT authorization. Code owners and active ruleset protect the control files themselves.
- tools/author_lock_v2.py validates candidate inventory; --against <base SHA> compares against trusted Git tree; --propose-manifest prints a review candidate without altering the canonical file.
- tools/author_lock_review.py verifies fixed author GitHub user ID 127762861 and login Hybrismannen, rejects proposals created under that identity, requires latest decisive APPROVED review with exact head and base, checks candidate inventory through the API and reports controlled changes. No candidate code executes in the trusted manual review job. GitHub account control must be exclusive to the human author; this is not cryptographic proof of a human action. PR diagnostics are not trusted authority and must not be used as sole gate.
- Corpus job read-only, producing patch and candidate manifest artifact; no direct push, auto merge or native wiki write. Wiki mirror disabled until separately protected; disable the public Wiki or restrict editing yourself. Dashboard publishing requires valid protected inventory and all rights stamps.
- Existing historical copies, external files and forks are outside this lock. GitHub admins can change settings; this is not DRM.

## Required personal activation
1. Keep ruleset 28596888 active; never add a bypass. Do not approve/merge PRs authored by Hybrismannen through AI. Separate proposal identity: an independently authenticated proposer (prefer separate GitHub account/fork with no upstream write or review rights), or narrowly scoped distinct integration. Revoke assistant access under Hybrismannen before final approval. Do not share personal credentials, tokens, signing keys or approval access.
2. Transfer security proposal diff to separate proposer and open fresh PR; latest push also from separate identity. Confirm native code owner remains only @Hybrismannen. Review exact changes; merge only if personally approved. Current v2 proposal is bootstrap; trusted status cannot be required before it is on main. Native protection remains in force.
3. For each later PR personally submit Approve review with body `AUTHOR-APPROVE <full head SHA> BASE <full base SHA>`. Any change to either revision requires renewed review. Run "Author Lock trusted review" workflow on main with PR number; it posts `author-lock/trusted-review-v2` to exact head. No candidate checkout/execution. If status cannot be posted, remain HOLD.
4. After successful positive and negative test, require trusted status context in ruleset, select expected GitHub Actions source if offered, and require up-to-date branch. Preserve native sole code owner review, stale dismissal and last-push approval. A same-app workflow can potentially publish a status; trust only in combination with exclusive author account, no write/bypass for untrusted proposer and personally reviewed control changes. Independently controlled signing key/verifier would be stronger; none exists yet.
5. Test benign proposal from separate identity. Verify missing/incorrect approval blocked, real exact owner approval accepted, changed revision requires new approval. Negative tests must not merge. No author approval produced by assistant.

## Approved revisions
Preserve older versions, list work IDs and exact changes, update protected inventory and legacy source manifest where applicable. Candidate manifest is never approval. Keep proof in Git history, exact PR review and trusted status. Separate proposal branch; no automatic publication before authorization.

## References
GitHub (n.d.). Available rules for rulesets. https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets (Accessed 2 December 2026).
GitHub (n.d.). Securely using pull_request_target. https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target (Accessed 2 December 2026).
GitHub (n.d.). Troubleshooting required status checks. https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks (Accessed 2 December 2026).

[Copyright](COPYRIGHT.md) · [Author declaration](harp/AUTHORSHIP-AND-RIGHTS.json) · [Protected inventory](harp/AUTHOR-LOCK-PROTECTED.json)
