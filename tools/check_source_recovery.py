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
    sections=[w["id"] for w in homes if w["status"]=="section_available"]
    print(json.dumps({"queue_baseline":queue["baseline"],"pending":len(actual),"added":added,"removed":removed,"changed":changed,"provisional_sections":sections,"status":"HOLD"},ensure_ascii=False,indent=2))
    if added or removed or changed: raise SystemExit("Queue drift: reconcile without overwriting historical source evidence")
if __name__=="__main__": main()
