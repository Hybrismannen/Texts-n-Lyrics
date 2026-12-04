#!/usr/bin/env python3
"""Contract tests: each text unit has a unique, source-linked Markdown wiki page."""
import json
import re
from pathlib import Path
from repo_ref import REF, BLOB_BASE, TREE_BASE, RAW_BASE
from unique_texts import build as build_index

ROOT=Path(__file__).resolve().parents[1]
load=lambda p:json.loads((ROOT/p).read_text(encoding="utf-8"))
coverage=load("analytics/deep_analysis_coverage.json")
atlas=load("docs/data/atlas.json")
idx=build_index()
assert len(atlas["documents"])==idx["canonical_unique_texts"]==coverage["canonical"],"Canonical text coverage mismatch"
assert coverage["sections"]==len(atlas["subworks"]),"Segment page mismatch"
assert coverage["references_without_fulltext"]==len(atlas["pending_chat_titles"]),"Reference page mismatch"
assert coverage["editorial_only"]==len(atlas["editorial_transcriptions"]),"Editorial-page mismatch"
paths=coverage["files"]
assert len(paths)==coverage["page_count"]==len(set(paths)),"Count or path duplication"
assert len({Path(p).name for p in paths})==len(paths),"Names conflict for native GitHub Wiki"
for p in paths:
    f=ROOT/p
    assert f.exists(),f"Missing page {p}"
    raw=f.read_text(encoding="utf-8")
    assert raw.startswith("# "),f"Missing title {p}"
    assert len(raw)>250,f"Empty stub {p}"
    for m in re.findall(re.escape(BLOB_BASE)+r"(wiki/(?:verk|delverk|referenser|redaktionella)/[^\)\s]+)",raw):
        from urllib.parse import unquote
        path=unquote(m)
        assert (ROOT/path).exists(),f"Broken generated wiki link {p} -> {path}"
for doc in atlas["documents"]:
    page=coverage["source_pages"].get(doc["original"])
    assert page,doc["original"]
    content=(ROOT/page).read_text(encoding="utf-8")
    assert "## 1. Källidentitet" in content
    assert "## 11. Redaktionell tolkning" in content
    assert doc["original"] in content,doc["original"]
    assert doc["text_status"]=="full_text",f"Source missing fulltext {doc['original']}"
for id,page in coverage["section_pages"].items():
    assert "Delverk från samlingsdokument" in (ROOT/page).read_text(encoding="utf-8")
for id,page in coverage["pending_pages"].items():
    text=(ROOT/page).read_text(encoding="utf-8")
    assert "utan verifierad originalfulltext" in text or "Chattens exakta version är inte verifierad" in text
    assert "Ingen ordstatistik" in text
assert coverage["page_count"]==coverage["canonical"]+coverage["sections"]+coverage["references_without_fulltext"]+coverage["editorial_only"]
for req in ("wiki/Texts-Index.md","wiki/Deep-Method.md","wiki/Deep-Genres.md","wiki/Deep-Artists.md","wiki/_Sidebar.md"):
    assert (ROOT/req).exists(),f"Missing index {req}"
print(json.dumps({"result":"PASS","canonical_pages":coverage["canonical"],"segment_pages":coverage["sections"],
                  "missing_source_pages":coverage["references_without_fulltext"],
                  "editorial_only_pages":coverage["editorial_only"],
                  "all_unit_pages":coverage["page_count"]},ensure_ascii=False))
