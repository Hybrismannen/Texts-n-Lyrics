# Annotation and gold standard

## Units and records
Store source ID, exact text version/hash, language/variety, genre, author group, document/family and lemma cluster, occurrence offsets (Unicode codepoint start inclusive/end exclusive), context window ID, modality and optional audio timecode, split, source rights, evidence pointers. Distinguish:
1. lexical potential inventory per lemma + language/variety (dictionary/corpus evidence);
2. actual contextual activation per target occurrence (D1–D8 independently);
3. D9 acoustic cue, position, contour, contrast and semantic effect;
4. D10 cue, candidate set before/after, resolution class (unique/multiple retained/indeterminate/no cue), irony/idiom/genre and speaker intention only when evidenced;
5. relations and transitions over occurrences as derived, separately validated claims.

Each dimension label: 1 evidence for activation; 0 applicable and evidence for absence; null unknown/not applicable, with reason. Unknown must never become negative. Store alternative readings, evidence for and against, confidence separately from gold, provenance (human adjudicated, individual rater, synthetic, or external weak label). Gold uses contextual evidence, not dictionary availability or WP02 AI interpretations. Annotate literal/metaphoric/symbolic/ metonymic relation separately. D9 text-only unavailable; D10 missing paired context unresolved vs unknown not conflated. D9/D10 binary endpoints: evidenced interpretation-changing cue vs applicable absent, and separately score contour/position and resolution class. Record modality equality in comparisons.

## Process
Three independent trained annotators per gold panel, at least two with appropriate language/variety competence plus separate adjudicator (roles unassigned). Blind author identity when possible, baseline predictions, hypotheses direction and each other's labels. Calibrate on pilot only; preserve pre-adjudication labels and disagreements, adjudication justification. No LLM-generated gold. Controlled stimuli: verify native-language naturalness, randomise pair order and foil; same pair grouped. Human participant experiments require separate decision, consent, data protection and assessment of ethics review obligations. No identifiable data in repo.

Use [run template](templates/PREREGISTRATION.md). Gold lives with authorised custodian; repository stores hashes and permitted derived aggregates, never hidden test labels. If raters disagree systematically, revise or retire construct; do not force consensus. Report applicability, prevalence, missingness and agreement per dimension and language.
