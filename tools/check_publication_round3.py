#!/usr/bin/env python3
"""Verify supplemental publisher evidence and sample metadata; never promotes."""
import copy
from publication_intelligence import ROOT,REG,TAX,read,validate
def main():
    registry,tax=read(REG),read(TAX)
    pubs={p["id"]:p for p in registry["publications"]}
    records=read(ROOT/"corrective/publication-source-recheck-round3.json")["records"]
    assert len({r["publication_id"] for r in records})==len(records)==5
    for r in records:
        assert r["publication_id"] in pubs and r["name"]==pubs[r["publication_id"]]["name"]
        assert r["url"].startswith("https://") and r["locator"] and r["findings"]
        assert r["load_bearing"] is False and r["itr6"]=="HOLD"
    samples=read(ROOT/"corrective/editorial-samples-round3.json")
    assert samples["status"]=="HOLD_NOT_PROMOTED"
    assert len({s["sample_id"] for s in samples["samples"]})==len(samples["samples"])==3
    assert sum(s["text_units"] for s in samples["samples"])==7
    for s in samples["samples"]:
        assert s["publication_id"] in pubs and s["url"].startswith("https://")
        assert s["itr6"]=="HOLD" and s["representativeness"]=="NOT_ESTABLISHED"
        assert not any(k in s for k in ("full_text","excerpt","lyrics"))
    proposed=copy.deepcopy(registry)
    for name in ("staged-publication-route-round2.json","staged-publication-route-round3.json"):
        stage=read(ROOT/"corrective"/name)
        assert stage["status"]=="HOLD_NOT_PROMOTED"
        for k in ("sources","routes","evidence"): proposed[k].extend(stage[k])
        attachments=stage.get("source_attachments") or [stage["source_attachment"]]
        for a in attachments:
            next(p for p in proposed["publications"] if p["id"]==a["publication_id"])["source_ids"].append(a["source_id"])
        assert all(r["live_status"]=="unknown" for r in stage["routes"])
        assert all(e["load_bearing"] is False and e["quality"]=="official_cached" for e in stage["evidence"])
    validate(proposed,tax)
    assert len(proposed["routes"])==len(registry["routes"])+3
    print("PASS: combined staged route overlay, five cached guideline rechecks and three editorial sample pages; no promotion")
if __name__=="__main__":main()
