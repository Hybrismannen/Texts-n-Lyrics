#!/usr/bin/env python3
"""Contract test for stable work homes, screenshot provenance and unfilled text placeholders."""
import json
from pathlib import Path
from build_work_homes import norm
from rights_notice import outside_headings, MARKER

ROOT=Path(__file__).resolve().parents[1]
def data(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
atlas=data("docs/data/atlas.json")
idx=data("docs/data/work_homes.json")
screens=data("catalog/apple_notes_screenshots.json")
rows=idx["works"]
assert len(rows)==idx["homes"],"Work home count invalid"
assert len(rows)==len(set(x["id"] for x in rows)),"Duplicate work IDs"
assert len(rows)==len(set(x["page"] for x in rows)),"Duplicate home paths"
assert idx["source_count"]==len(atlas["documents"])
assert idx["sections"]==len(atlas["subworks"])
assert idx["pending_chat_titles"]==len(atlas["pending_chat_titles"])
assert idx["screenshot_titles"]==len(screens["entries"])
assert sum(1 for x in rows if x["status"]=="source_available")==len(atlas["documents"])
assert sum(1 for x in rows if x["status"]=="section_available")==len(atlas["subworks"])
assert all((ROOT/x["page"]).is_file() for x in rows),"Missing work home"
for doc in atlas["documents"]:
    hits=[x for x in rows if x["original"]==doc["original"]]
    assert len(hits)==1,doc["original"]
    page=(ROOT/hits[0]["page"]).read_text(encoding="utf-8")
    assert doc["full_text"].strip() in page,"Original full text missing: "+doc["title"]
for x in rows:
    raw=(ROOT/x["page"]).read_text(encoding="utf-8")
    for title in ("## Texten","## Metadata","## Om verket","## Analys","## Taggar","## Källor och versionsrelationer"):
        assert title in raw,(x["page"],title)
    heads=[h for _,h in outside_headings(raw)]
    assert heads.count("## Rättighetsdeklaration")==1,(x["page"],"rights notice")
    assert heads.index("## Texten") < heads.index("## Rättighetsdeklaration") < heads.index("## Metadata"),x["page"]
    assert MARKER in raw,x["page"]
    if x["chat_ref_indices"]:
        assert "ChatGPT — författarskriven chatttext är primärkälla" in raw
    if x["status"]=="editorial_only":
        expected=[e["path"] for e in atlas["editorial_transcriptions"] if norm(e["title"])==norm(x["title"])]
        assert expected and x["editorial_paths"]==expected,x["page"]
        for p in expected:assert (ROOT/p).read_text(encoding="utf-8").rstrip() in raw,x["page"]
    if x["status"]=="awaiting_original":
        assert "Fulltexten har ännu inte inhämtats från sin källbärare" in raw
        assert "Ej beräkningsbar utan inhämtad författartext" in raw
for source in screens["entries"]:
    matched=[r for r in rows if source["title"] in r["screenshot_titles"]]
    assert len(matched)==1,(source["title"],len(matched))
    page=(ROOT/matched[0]["page"]).read_text(encoding="utf-8")
    for tag in source["visible_tags"]:
        assert tag in page,(source["title"],tag)
    if source.get("date_iso"):
        assert source["date_iso"] in page,(source["title"],source["date_iso"])
assert len([x for x in rows if "Eventually" in x["screenshot_titles"]])==1
assert len([x for x in rows if "Natten" in x["screenshot_titles"]])==1
pub=data("catalog/public_works.json")
for item in pub["works"]:
    matched=[r for r in rows if r["title"]==item["title"]]
    assert len(matched)==1,item["title"]
    event_pages=[e["page"] for e_id in item["event_ids"] for e in pub["events"] if e["id"]==e_id]
    assert matched[0]["public_events"]==event_pages
    assert all((ROOT/page).exists() for page in event_pages)
assert (ROOT/"wiki"/"Verkshem.md").exists()
assert len(set(norm(x["title"]) for x in screens["entries"]))==len(screens["entries"])
print(json.dumps({"result":"PASS","verkshem":len(rows),"screenshot_titles":len(screens["entries"]),
                  "statuses":idx["status_counts"]},ensure_ascii=False))
