#!/usr/bin/env python3
"""Check round 4 publisher observations and combined candidate routes. No promotion."""
import copy
from publication_intelligence import ROOT,REG,TAX,read,validate
def main():
    registry,tax=read(REG),read(TAX)
    pubs={p["id"]:p for p in registry["publications"]}
    records=read(ROOT/"corrective/publication-source-recheck-round4.json")["records"]
    assert len({r["publication_id"] for r in records})==len(records)==8
    for r in records:
        assert r["publication_id"] in pubs and r["name"]==pubs[r["publication_id"]]["name"]
        assert r["url"].startswith("https://") and r["locator"] and r["findings"]
        assert r["load_bearing"] is False and r["itr6"]=="HOLD"
    assert sum(bool(r["conflict"]) for r in records)==2
    proposed=copy.deepcopy(registry)
    for n in (2,3,4):
        stage=read(ROOT/"corrective"/f"staged-publication-route-round{n}.json")
        assert stage["status"]=="HOLD_NOT_PROMOTED"
        for k in ("sources","routes","evidence"):proposed[k].extend(stage[k])
        for a in stage.get("source_attachments") or [stage["source_attachment"]]:
            next(p for p in proposed["publications"] if p["id"]==a["publication_id"])["source_ids"].append(a["source_id"])
        assert all(r["live_status"]=="unknown" for r in stage["routes"])
        assert all(e["load_bearing"] is False and e["quality"]=="official_cached" for e in stage["evidence"])
    validate(proposed,tax)
    assert len(proposed["routes"])==len(registry["routes"])+10
    q=read(ROOT/"corrective/source-recovery-queue.json")
    recovery=read(ROOT/"corrective/HISTORICAL-SOURCE-RECHECK-2026-12-03.json")
    assert len(recovery["cases"])==3 and all(not x["exact_body_retrieved"] for x in recovery["cases"])
    assert {x["work_id"] for x in recovery["cases"]}<={x["work_id"] for x in q["records"]}
    assert recovery["release"]=="HOLD" and recovery["originals_added"]==recovery["work_homes_promoted"]==0
    print("PASS: eight publisher observations, seven new staged routes, ten combined staged routes; no promotion. Three historic source pointers remain unresolved.")
if __name__=="__main__":main()
