# Publication Intelligence 2.0 — user guide

## Local commands
From the repository root:
- python3 tools/publication_intelligence.py validate
- python3 tools/publication_intelligence.py build
- python3 tools/publication_intelligence.py work W-2c1dfb33f0ab
- python3 tools/publication_intelligence.py publication PUB-000001
- python3 tools/publication_intelligence.py queue
- python3 tools/publication_intelligence.py validate-batch /path/to/staged-registry.json

A work suggestion is not editorial fit validation, publication clearance or an acceptance prediction. All initial results are HOLD. For a submission, recheck current official rules and author-confirmed version, rights, AI policy and other eligibility; human approval is required.

## Manual source intake
Use the review queue. Check access/reuse conditions, visit official guidelines, record exact URL/section and field/date, preserve unknowns, distinguish actual calls from recurring windows. Stage a copy of the registry, validate-batch, manually review diff and permission, promote then build and test. No external automatic ingestion. Legacy v1 records are not current rule evidence.

## Privacy
Keep a private tracker outside the public repository. Suggested fields: work_version_id, route_id, call_id, manual gate checks, decision, sent_at, response, contract, payment. Never commit private manuscripts, author eligibility attributes or correspondence. No private tracker provisioned and no submission sent.

The corpus-statistics workflow rebuilds the work bridge and derived dashboard data after source changes. The validation workflow checks for drift; no external source fetch is scheduled.

## Private eligibility contract 1.1
Use `python3 tools/private_submission_gate.py /absolute/private/case.json --as-of YYYY-MM-DD`. Every receipt and author approval must bind the same exact version, route and call ID (null for no call). Unknown exposure is HOLD; publicly exposed or performed work requires specific publisher exception evidence before passing prior-publication. Synthetic READY is only a local contract result, not independent identity or rule verification. No private records in Git. Review cached supplemental evidence and staged route using `python3 tools/check_publication_rechecks.py`; it validates a copy only, never promotes.

## Editorial samples (staged)
`python3 tools/check_publication_round3.py` validates the combined proposed route overlay and sample metadata without promoting. Editorial observations describe individually read samples only; no acceptance probability, representative editorial DNA or author eligibility is inferred. Never store external poem full text; use factual attribution, source locator and original analysis. All source and route approvals remain HOLD.

## Swedish and English route extension (staged)
`python3 tools/check_publication_round4.py` validates ten combined staged routes, including seven from round 4, without promoting. Editorial invitations and age/geographic restrictions are distinct from open calls. Cached deadlines and index extracts do not establish live status. No actual author eligibility inferred.
