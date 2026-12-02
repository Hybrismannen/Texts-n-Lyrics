#!/usr/bin/env python3
"""Read-only reconciliation of work-home coverage and source intake queue."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p): return json.loads((ROOT/p).read_text(encoding="utf-8"))
def main():
    homes=read("docs/data/work_homes.json")["works"]
    queue=read("corrective/source-recovery-queue.json")
    rows=queue["records"]
    actual={w["id"]:w for w in homes if w["status"] in ("awaiting_original","editorial_only")}
    planned={w["work_id"]:w for w in rows}
    assert len(planned)==len(rows),"Duplicate queue IDs"
    assert all(w["public_release"]=="HOLD" for w in rows),"Unauthorized release"
    added=sorted(set(actual)-set(planned)); removed=sorted(set(planned)-set(actual))
    changed=sorted(i for i in actual.keys() & planned.keys() if actual[i]["status"]!=planned[i]["source_status"])
    review=read("corrective/literary-review-queue.json")
    expected={w["id"]:w["status"] for w in homes if w["status"]!="awaiting_original"}
    actual_review={w["work_id"]:w["status"] for w in review["work_review"]}
    assert len(actual_review)==len(review["work_review"]),"Duplicate review IDs"
    assert actual_review==expected,"Literary review queue drift"
    assert all(w["release"]=="HOLD" for w in review["work_review"]),"Unauthorized literary release"
    ix=read("analytics/unique_text_index.json")
    assert review["source_records"]==len(ix["records"]) and review["canonical_sources"]==ix["canonical_unique_texts"],"Source inventory drift"
    receipt=read("corrective/drive-recursive-reconciliation-2026-12-02.json")
    assert sum(x["folders"] for x in receipt["depths"])==receipt["folder_pages_complete"]==29
    assert sum(receipt["text_format_candidate_count_by_depth_batch"])==receipt["text_format_candidate_count_sum"]
    assert receipt["raw_blob_matches"]+receipt["raw_blob_nonmatches"]==receipt["raw_files_retrieved"]==receipt["unmatched_filename_candidates"]
    manifest=read("harp/AUTHOR-LOCK-MANIFEST.json")["files"]
    assert all(x["existing_original"] in manifest for x in receipt["unmatched_candidates"] if x["disposition"]=="EXISTING_IDENTICAL_BYTES")
    assert receipt["public_release"]=="HOLD" and receipt["originals_added"]==0 and receipt["work_homes_promoted"]==0
    sections=[w["id"] for w in homes if w["status"]=="section_available"]
    print(json.dumps({"queue_baseline":queue["baseline"],"pending":len(actual),"added":added,"removed":removed,"changed":changed,"provisional_sections":sections,"status":"HOLD"},ensure_ascii=False,indent=2))
    if added or removed or changed: raise SystemExit("Queue drift: reconcile without overwriting historical source evidence")
if __name__=="__main__": main()
