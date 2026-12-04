#!/usr/bin/env python3
"""Build a derived WP01 metadata register and HARP delta. Never change literary source bytes."""
import json, hashlib
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
def write(p,v):
    p=ROOT/p;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def main():
    homes=read("docs/data/work_homes.json")["works"];atlas=read("docs/data/atlas.json")
    idx=read("analytics/unique_text_index.json");lock=read("harp/AUTHOR-LOCK-MANIFEST.json")["files"]
    intake={r["path"]:r for r in read("catalog/fulltext_intake_2026-12-04.json")["records"]}
    screenshots=read("catalog/apple_notes_screenshots.json")["entries"]
    public=read("catalog/public_works.json");pubworks={r["title"]:r for r in public["works"]}
    docs={d["original"]:d for d in atlas["documents"]};segments={(d["source"],d["title"]):d for d in atlas["subworks"]}
    review=read("catalog/artist-routing-adjudications.json")["unresolved_notes"]
    rights=read("harp/AUTHORSHIP-AND-RIGHTS.json")
    versions=[]
    for r in idx["records"]:
        p=r["original"];assert p in lock,p
        source=intake.get(p,{})
        versions.append({"version_id":"V-"+hashlib.sha256(p.encode()).hexdigest()[:20],"source_path":p,"git_blob":lock[p],"text_hash":r.get("text_hash"),"canonical_source_path":r.get("canonical"),"status":r["status"],"relationship_reason":r.get("reason"),"source_title":source.get("title"),"carrier":source.get("source",{}).get("type","existing_archive_file"),"provenance_manifest":"catalog/fulltext_intake_2026-12-04.json" if source else None,"explicit_version_of":source.get("version_of"),"source_format":source.get("format"),"source_date_observations":source.get("source_date_observations",[]),"rights_status":"individual_review_required"})
    rows=[]
    for w in homes:
        d=docs.get(w["original"]) or segments.get((w["segment_source"],w["title"])) or {}
        rt=w.get("identity_routing") or {};p=pubworks.get(w["title"],{})
        matching=[s for s in screenshots if s["title"] in w.get("screenshot_titles",[])]
        observations=[{"source_title":s["title"],"source_ids":s["source_ids"],"date_iso":s.get("date_iso"),"date_label":s.get("date_label"),"additional_observations":s.get("date_observations",[]),"meaning":"app_displayed_date_not_verified_composition_date"} for s in matching]
        lineage_path=w["original"] or w["segment_source"]
        related=[v["version_id"] for v in versions if lineage_path and (v["source_path"]==lineage_path or v["canonical_source_path"]==lineage_path)]
        aliases=list(dict.fromkeys([s["title"] for s in matching]+([intake[w["original"]]["title"]] if w["original"] in intake else [])))
        stage={"An aboundance of love":"unfinished_opening","The lumnious haze is now upon":"unfinished_text","Whirlwind lovin":"unfinished_text"}.get(w["title"])
        rows.append({"work_id":w["id"],"title":w["title"],"source_title_observations":aliases,"work_home":w["page"],"work_identity_status":"catalog_identity_not_independent_work_certification","source_status":w["status"],"source_id":d.get("id"),"source_path":w["original"],"segment_source":w["segment_source"],"version_ids":related,"historical_chat_refs":w["chat_ref_indices"],"editorial_paths":w["editorial_paths"],"archival_author":rights["author"],"authorship_basis":"collection_level_author_declaration; individual verification pending","publication_credit_id":w.get("publication_credit_id"),"historical_source_credit_ids":d.get("source_credit_ids",[]),"credit_review_note":review.get(w["title"]),"genre_family":d.get("genre"),"form":rt.get("form"),"language_base":rt.get("language_base"),"patwa_signal":rt.get("patwa_present"),"routing_rule":rt.get("rule"),"routing_flags":rt.get("flags",[]),"tags":sorted(set(rt.get("tags",[]))|{t for s in matching for t in s.get("visible_tags",[])}),"date_observations":observations,"source_date_observations":intake.get(w["original"],{}).get("source_date_observations",[]),"composition_date":None,"revision_date":None,"publication_date":None,"development_status":stage,"parent_work":p.get("parent"),"child_works":p.get("children",[]),"public_events":w.get("public_events",[]),"performance_status":w.get("performance_status"),"public_exposure":w.get("public_exposure"),"rights_declaration":rights["declaration_id"],"individual_legal_status":"not_independently_verified","editorial_analysis_status":d.get("editorial_review_status"),"author_approval_status":"not_established_for_current_version"})
    assert len(rows)==len(homes)==len({r["work_id"] for r in rows})
    assert len(versions)==idx["source_files"]
    assert len({v["version_id"] for v in versions})==len(versions)
    assert all((ROOT/r["work_home"]).is_file() for r in rows)
    assert all(set(r["version_ids"])<={v["version_id"] for v in versions} for r in rows)
    write("docs/data/work_metadata.json",{"schema_version":"1.0","generated_from":["docs/data/work_homes.json","docs/data/atlas.json","analytics/unique_text_index.json","catalog/fulltext_intake_2026-12-04.json","catalog/apple_notes_screenshots.json","catalog/public_works.json","harp/AUTHORSHIP-AND-RIGHTS.json"],"work_count":len(rows),"version_count":len(versions),"rules":"Null = unknown, not false; source and composition dates remain distinct; no individual rights or author approval inferred.","works":rows,"versions":versions})
    historical=read("harp/data/manifest.json");old=read("harp/data/works.json")
    oldids={w["work_id"] for w in old};current={r["work_id"] for r in rows}
    assert oldids<=current,"Historical work identities disappeared"
    write("analytics/wp01_harp_delta.json",{"historical_snapshot":historical["source_commit"],"historical_work_count":len(oldids),"current_work_count":len(current),"new_work_ids":sorted(current-oldids),"removed_work_ids":sorted(oldids-current),"metadata_coverage":len(rows),"source_version_records":len(versions),"itr1":"inventory reconciled; original carriers and extracted text distinguished","itr2":"current source byte and structural verification; full individual original-carrier review not certified","itr3":"not defined in canonical table","itr4":"source locators and local register references present; substantive reference audit pending","itr5":"AI structural review; human review pending","itr6":"HOLD","scope":"delta only; historic HARP snapshot unchanged"})
    print(f"PASS: {len(rows)} work metadata records and {len(versions)} version records; HARP delta recorded")
if __name__=="__main__":main()
