#!/usr/bin/env python3
"""Editorial QA gates for source, work granularity, performer evidence and wiki reports."""
import json
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
def load(path):return json.loads((ROOT/path).read_text(encoding="utf-8"))

atlas=load("docs/data/atlas.json")
idx=load("analytics/unique_text_index.json")
cover=load("analytics/deep_analysis_coverage.json")
qa=load("analytics/editorial_quality_audit.json")
config=load("catalog/editorial_validation.json")
docs=atlas["documents"]
assert len(docs)==idx["canonical_unique_texts"]==cover["canonical"]==qa["canonical_sources"]
assert qa["source_checked_interpretations"]+qa["unreviewed"]==len(docs)
assert qa["human_approved"]==0
assert qa["provisional_segments"]==len(atlas["subworks"])
assert qa["bounded_sources"]==len(config["segment_rules"])
assert set(qa["reviewed_sources"])==set(config["reviews"])
assert not set(qa["reviewed_sources"])&set(qa["unreviewed_sources"])
expected=Counter()
tentative=Counter()
for doc in docs:
    source=doc["original"]
    page=ROOT/cover["source_pages"][source]
    assert page.exists(),source
    content=page.read_text(encoding="utf-8")
    assert "## 12. Kronologi" in content,source
    for item in doc.get("attribution_evidence",[]):
        assert item["artist"] in content,source
        if item["count_in_artist_profile"]:expected[item["artist"]]+=1
        else:tentative[item["artist"]]+=1
    assert set(doc.get("performer_ids",[]))=={item["artist"] for item in doc.get("attribution_evidence",[]) if item["count_in_artist_profile"]}
    assert set(doc.get("tentative_performer_ids",[]))=={item["artist"] for item in doc.get("attribution_evidence",[]) if not item["count_in_artist_profile"]}
    if doc.get("editorial"):
        assert not doc["editorial"].get("human_approved",True),source
        assert doc["editorial"].get("source_evidence"),source
        assert "kontrollerbara formuleringar" in content.casefold(),source
        normalized=" ".join(doc["full_text"].casefold().split())
        for anchor in doc["editorial"]["source_evidence"]:
            assert " ".join(anchor.casefold().split()) in normalized,(source,anchor)
for k,n in expected.items():assert qa["artist_confirmed"].get(k)==n,(k,n)
for k,n in tentative.items():assert qa["artist_mentions_only"].get(k)==n,(k,n)
for k,profile in atlas["artists"].items():
    if k!="linus-fast":assert profile["size"]==expected[k],(k,profile["size"],expected[k])
    else:assert profile["size"]==sum(d.get("publication_credit_id")=="linus-fast" for d in docs)
intervals={}
for seg in atlas["subworks"]:
    parent=next(x for x in docs if x["original"]==seg["source"])
    start,end=seg["start_char"],seg["end_char"]
    assert 0<=start<end<=len(parent["full_text"]),(seg["title"],start,end)
    assert parent["full_text"][start:end].strip()==seg["full_text"],seg["title"]
    assert seg["independent_work_verified"] is False
    assert seg["boundary_confidence"] in ("high","medium","low")
    assert (ROOT/cover["section_pages"][seg["id"]]).exists()
    assert "Separat" in (ROOT/cover["section_pages"][seg["id"]]).read_text(encoding="utf-8") or seg.get("boundary_type")
    intervals.setdefault(seg["source"],[]).append((start,end))
    if seg.get("overlap_evidence") and seg["overlap_evidence"].get("related_original"):
        assert seg["overlap_evidence"]["shared_distinct_four_grams"]>=6
for source,ranges in intervals.items():
    ranges.sort()
    assert all(a[1]<=b[0] for a,b in zip(ranges,ranges[1:])),source
assert len(intervals)==qa["bounded_sources"]
for name in ["Quality-Overview.md","Review-Queue.md","Attribution-Review.md","Segmentation-Review.md"]:
    path=ROOT/"wiki"/name
    assert path.exists() and path.stat().st_size>1000,name
assert qa["source_checked_interpretations"]==len(config["reviews"])
assert cover["page_count"]==len(docs)+len(atlas["subworks"])+len(atlas["pending_chat_titles"])+len(atlas["editorial_transcriptions"])
print(json.dumps({"result":"PASS","canonical_sources":len(docs),"reviewed":qa["source_checked_interpretations"],
  "unreviewed":qa["unreviewed"],"segments":len(atlas["subworks"]),"artist_confirmed":dict(expected),
  "mentions_only":dict(tentative),"wiki_unit_pages":cover["page_count"]},ensure_ascii=False))
