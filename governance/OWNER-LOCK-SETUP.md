# Owner Lock migration — one human account

Directive 2026-12-04. Owner: Hybrismannen (127762861). No second human account. **Proposed, native settings not applied by agent.**

## Preconditions
1. Check Settings → Collaborators: only the author may have admin access. Review Settings → GitHub Apps / account Settings → Applications. The AI connection must be an installation principal without bypass or admin rights; revoke/restrict any integration operating with owner-equivalent credentials before enabling the owner bypass. A GitHub user token carrying owner identity defeats a role-based distinction.
2. Keep the existing ruleset active until changes are ready to save. Do not add a bot or app to its bypass list.
3. Disable auto-merge; no agent may personally merge, and a PR head change invalidates prior owner review.

## Migrate native ruleset
Open [AUTHOR LOCK – LINUS FAST ONLY](https://github.com/Hybrismannen/Texts-n-Lyrics/settings/rules/28596888).
- Enforcement Active; target default branch.
- Bypass list: Repository admin ONLY; mode For pull requests only (never Always allow). Verify sole admin is the author.
- Restrict updates ON; Require a pull request before merging ON; required approving reviews 0; require Code Owner review OFF; require approval of most recent reviewable push OFF. Keep resolve conversations if applicable.
- Restrict deletions and block force pushes ON.
- Save. If the UI does not offer a PR-only bypass for the sole owner role, do not disable the rule; stop and find an equivalent enforceable owner-only setting.

For independent hard enforcement of build checks, create a second active default-branch ruleset without bypass: require PR, block force pushes/deletion, require the actual green corpus, source-integrity and Brand checks from GitHub Actions once available. The owner-only update rule cannot be replaced by zero required approvals alone. The owner bypass in the first ruleset does not override a separate ruleset.

## Acceptance and tests
- Inspect exact head and source/manifest diff. Run required checks, record Brand output review; maintain RefA HOLD where appropriate.
- Verify a non-owner/App cannot update or merge main, cannot change rules, and can prepare proposal branches. Verify direct pushes to main are denied, including the owner, and owner UI merge of a reviewed PR is allowed. Use a harmless test proposal; no source mutation or unauthorized attempt.
- Owner manually merges the reviewed PR. GitHub records merged_by and merge commit. If the head changes before merge, review again. Optional exact-SHA author comment is not a security gate.
- No automatic external submission or publication clearance; Pages/Wiki releases require their own review.

## Sources
GitHub Docs, [Creating rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository), [Available rules](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets), accessed 2026-12-04. Existing ruleset ID 28596888 inspected in GitHub API; administrative writes unavailable to current integration.
