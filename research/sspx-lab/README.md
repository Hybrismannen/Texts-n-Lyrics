# SSPx Lab v1.0 — research instrument development & independent verification

**2026-12-05 · LAB ESTABLISHMENT · Model and empirical validity NOT ESTABLISHED · HCC/RefA HOLD**

A self-contained laboratory inside Texts-n-Lyrics Research Hub; not a new canonical Pius model. Goal: determine whether SSPx can become a reliable, implementable instrument and, separately, whether it produces demonstrably useful additional knowledge. The model may fail, require revision or be rejected. No favourable result is a prerequisite for completing the research.

| Stage | State |
|---|---|
| Original specification and contradiction register | Source inspected; candidate trace recorded |
| Ten separate dimension protocols | PROPOSED |
| Annotation, dataset population and preregistration | PLANNED; no gold data |
| Runnable evaluation scaffold and synthetic fixtures | Implemented; 12/12 synthetic unit tests passed (see [receipt](verification/2026-12-05.md)) |
| Classifier/architecture selection | NOT IMPLEMENTED / NOT VALIDATED |
| Genealogy and version ledger | Initial trace established |
| Blind external hard test | BLOCKED pending frozen model, licensed data and independent custodian |
| Incremental scientific utility | NOT TESTED |

## Navigation

| Workbench | Entry |
|---|---|
| Lab charter & gates | [CHARTER](CHARTER.md), [execution roadmap](ROADMAP.md) |
| Original source & genealogy | [GENEALOGY](GENEALOGY.md), [machine trace](registry/genealogy.json) |
| Dimension verification | [DIMENSIONS](DIMENSIONS.md), [ten individual protocols](dimensions/), [registry](registry/dimensions.json) |
| Hypotheses & preregistration | [HYPOTHESES](HYPOTHESES.md), [design template](templates/PREREGISTRATION.md) |
| Test populations | [POPULATION](POPULATION.md), [source registry](registry/sources.json), [manifest template](templates/corpus-manifest.json) |
| Gold standard & annotation | [ANNOTATION](ANNOTATION.md) |
| Code and experiments | [IMPLEMENTATION](IMPLEMENTATION.md), [src](src/), [tests](tests/), [technical test receipt](verification/2026-12-05.md) |
| Statistical gates | [EVALUATION](EVALUATION.md) |
| Hard conditions & incremental utility | [STRESS-UTILITY](STRESS-UTILITY.md) |
| Evidence and results | [RUNS](runs/README.md), [gate ledger](registry/gates.json), [REFERENCES](REFERENCES.md) |

Use the [Research Hub](../README.md) for literary research. SSPx Lab owns method validation; C04 and other studies may only consume versioned validated outputs within their proven scope. No circular validation using WP02 interpretations as gold.

Run locally from repository root:
```sh
python3 -m unittest discover -s research/sspx-lab/tests -v
python3 research/sspx-lab/src/evaluate.py research/sspx-lab/fixtures/gold.json research/sspx-lab/fixtures/predictions.json
```
Fixtures are invented code checks, not empirical observations. The evaluator does not implement a semantic classifier. Real runs require a locked preregistration, gold provenance, independent labels and signed review. No original text or Pius Codex is modified.
