# WP01 — data management and source intake

1. Preserve original bytes and source locator. Extract text without silently rewriting. Record title, carrier, hash, and explicit version relationship in `catalog/fulltext_intake_2026-12-04.json` (current intake manifest; subsequent manifests should be versioned or appended with date/provenance).
2. Add proposed hashes to `harp/AUTHOR-LOCK-MANIFEST.json` only in a reviewed proposal. No automatic rebaseline or direct push to main.
3. Apply [artist-routing-policy.json](../catalog/artist-routing-policy.json). Source tags precede screenshot tags; archive families and lexical markers are provisional. Resolve conflicts in the review register, not by altering the text. Linus Fast is both archival author and literary credit, separate roles.
4. Run existing corpus pipeline on proposal branch. The build workflow regenerates derived views only, enforces source hash and display fidelity, and commits derived outputs only to the intake branch. Main never receives a bot direct push. Native wiki and Pages release remain separately gated.
5. Review [WP01 receipt](../reports/WP01-CORPUS-INTEGRITY.md), HARP snapshot drift, source/artist review queues and PR exact head. Author Lock requires a genuine author review by the designated human, not this automation. Do not treat a green build as approval.
6. WP02 uses the accepted corpus; only source-checked AI readings count as literary readings. Automated indicators are not close readings. No external publication decision without RefA clearance.
