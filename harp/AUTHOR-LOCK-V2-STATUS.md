# Author Lock v2 remediation — proposal status

2026-12-02. Native ruleset active; negative PR #8 closed without merge after GitHub reported blocked/no reviews and diagnostic failure. Exact failure log inaccessible. Connector PR author was Hybrismannen (ID 127762861): separation not achieved. The 236 source files were compared against existing manifest without drift.

| Finding | Implemented proposal | Status |
|---|---|---|
| AL-01 shared identity | Separate proposer ID enforced in trusted review; exact head and base bound; owner-only manual status workflow | HOLD: owner must separate credentials and conduct real positive test |
| AL-02 title manipulation | 749-file byte/mode inventory including all wiki, catalog and docs | Proposed; CI verifies candidate |
| AL-03 registry manipulation | Full file-set equality, source/identity register binding, additions/deletions rejected | Proposed; CI verifies candidate |
| AL-04 simultaneous tampering | Trusted base tree diff, control-path coverage, author-bound approval, no bot direct-push, read-only proposal artifact | Proposed; trusted status and exclusive owner control pending |

Strictly locking display/metadata files is intentional and stricter than minimum text-only protection. The v2 proposal must not be merged using the same account that opened it via AI. No bypass and no rule change. No source or literary content change. Native Wiki controls remain a separate administration task. CI receipt and positive real approval must be recorded before production PASS; unit tests do not prove personal authorship or exclusive human control.
