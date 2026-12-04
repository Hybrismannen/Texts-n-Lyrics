#!/usr/bin/env python3
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
data=json.loads((root/"analytics/version_candidates.json").read_text(encoding="utf-8"))
atlas=json.loads((root/"docs/data/atlas.json").read_text(encoding="utf-8"))
known={d["original"] for d in atlas["documents"]}
assert data["canonical_sources"]==len(known)
for p in data["pairs"]:
    assert p["first"] in known and p["second"] in known and p["first"]!=p["second"]
    assert 20<=p["shared_distinct_5grams"]
    assert 0<=p["jaccard"]<=p["shorter_text_coverage"]<=1
    assert (root/p["wiki_first"]).exists() and (root/p["wiki_second"]).exists()
    assert p["canonical_count_changed"] is False
assert (root/"wiki/Version-Candidates.md").stat().st_size>500
print(f"PASS: {len(data['pairs'])} evidence-backed version/reuse candidates; {len(known)} primary sources preserved")
