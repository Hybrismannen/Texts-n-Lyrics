#!/usr/bin/env python3
"""Verify HARP snapshot consistency; report inventory drift, never certify RefA."""
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p): return json.loads((ROOT/p).read_text(encoding="utf-8"))
def main():
    m=read("harp/data/manifest.json")
    refs=read("harp/data/references.json")
    works=read("harp/data/works.json")
    pubs=read("harp/data/publications.json")
    claims=read("harp/data/claims.json")
    src=read("harp/data/sources.json")
    versions=read("harp/data/versions.json")
    ed=read("harp/data/editorial.json")
    refids={r["id"] for r in refs}
    assert len(refids)==len(refs),"duplicate reference"
    for rows,key in [(works,"work_id"),(pubs,"publication_id"),(claims,"claim_id"),(src,"source_id"),(versions,"version_id")]:
        assert len({r[key] for r in rows})==len(rows),"duplicate "+key
    for row in works+pubs+claims:
        assert set(row["reference_ids"])<=refids,"unresolved reference"
        assert row["itr6"]=="HOLD","unexpected clearance; human receipt required"
    for row in versions:
        assert row["source_ref"] in refids
        assert row["readable_ref"] is None or row["readable_ref"] in refids
    sourceids={r["source_id"] for r in src}
    assert all(set(c["source_ids"])<=sourceids for c in claims)
    totals=m["totals"]
    for k,v in {"work_homes":len(works),"source_versions":len(versions),"publications":len(pubs),"publication_claims":len(claims),"external_source_records":len(src),"reference_records":len(refs),"context_checked_cached":sum(c["ref3"]=="consistent_with_cached_section_limited_scope" for c in claims)}.items():
        assert totals[k]==v,"manifest mismatch "+k
    assert totals["exact_excerpt_anchors"]==sum(sum(a["match"]=="exact_text_match" for a in e["checks"]) for e in ed)
    current=read("docs/data/work_homes.json")["works"]
    current_pubs=read("publication-library/registry/registry.json")
    drift={"work_ids_added":sorted({w["id"] for w in current}-{w["work_id"] for w in works}),
           "work_ids_removed":sorted({w["work_id"] for w in works}-{w["id"] for w in current}),
           "publication_ids_added":sorted({p["id"] for p in current_pubs["publications"]}-{p["publication_id"] for p in pubs}),
           "claim_ids_added":sorted({c["id"] for c in current_pubs["evidence"]}-{c["claim_id"] for c in claims})}
    drift["publication_ids_removed"]=sorted({p["publication_id"] for p in pubs}-{p["id"] for p in current_pubs["publications"]})
    drift["claim_ids_removed"]=sorted({c["claim_id"] for c in claims}-{c["id"] for c in current_pubs["evidence"]})
    drift["source_blob_changes"]=[]
    for item in m["source_inputs"]:
        p=ROOT/item["path"]
        actual=None
        if p.is_file():
            b=p.read_bytes()
            actual=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
        if actual!=item["blob_sha"]:
            drift["source_blob_changes"].append({"path":item["path"],"expected":item["blob_sha"],"actual":actual})
    print(json.dumps({"snapshot":m["source_commit"],"structure":"PASS","drift":drift,"snapshot_status":"DRIFT" if any(drift.values()) else "UNCHANGED","refa":"HOLD"},ensure_ascii=False,indent=2))
if __name__=="__main__":main()
