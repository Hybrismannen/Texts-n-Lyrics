#!/usr/bin/env python3
"""Check corrective cached observations and staged route without promoting registry."""
import copy
from publication_intelligence import ROOT, REG, TAX, read, validate
def main():
    registry,tax=read(REG),read(TAX)
    obs=read(ROOT/"corrective/publication-source-recheck-round2.json")
    pubs={p["id"]:p for p in registry["publications"]}
    routes={r["id"]:r["publication_id"] for r in registry["routes"]}
    assert len({r["publication_id"] for r in obs["records"]})==len(obs["records"])
    for r in obs["records"]:
        assert r["publication_id"] in pubs and r["name"]==pubs[r["publication_id"]]["name"]
        assert r["route_id"] is None or routes.get(r["route_id"])==r["publication_id"]
        assert r["url"].startswith("https://") and r["locator"] and r["findings"]
        assert r["status"]=="HOLD" and r["load_bearing"] is False
    stage=read(ROOT/"corrective/staged-publication-route-round2.json")
    assert stage["status"]=="HOLD_NOT_PROMOTED"
    proposed=copy.deepcopy(registry)
    for k in ("sources","routes","evidence"): proposed[k].extend(stage[k])
    a=stage["source_attachment"]
    next(p for p in proposed["publications"] if p["id"]==a["publication_id"])["source_ids"].append(a["source_id"])
    assert all(r["live_status"]=="unknown" for r in stage["routes"])
    assert all(e["load_bearing"] is False and e["quality"]=="official_cached" for e in stage["evidence"])
    validate(proposed,tax)
    print("PASS: cached observations and staged registry overlay; no promotion, no live clearance")
if __name__=="__main__":main()
