#!/usr/bin/env python3
"""Evaluate an externally stored private submission record; never sends or writes data.
A READY result is only a local evidence contract result, not independent source certification.
"""
import argparse
import json
from datetime import date
from pathlib import Path
from publication_intelligence import REQUIRED
ROOT=Path(__file__).resolve().parents[1]
def evaluate(case, as_of):
    if not case.get("work_version_id") or not case.get("route_id") or "call_id" not in case:
        return "HOLD"
    exposure=case.get("public_exposure")
    if exposure not in ("not_public_confirmed","public_or_performed"):
        return "HOLD"
    approval=case.get("author_approval_receipt") or {}
    approved=(approval.get("work_version_id")==case["work_version_id"] and
              approval.get("route_id")==case["route_id"] and
              "call_id" in approval and approval["call_id"]==case["call_id"] and
              approval.get("decision")=="APPROVED" and bool(approval.get("reference")) and
              bool(approval.get("reviewed_on")))
    try:
        approved=approved and date.fromisoformat(approval["reviewed_on"])<=as_of
    except (ValueError,TypeError,KeyError):
        approved=False
    by={}
    for e in case.get("evidence_receipts",[]):
        k=e.get("field")
        if k not in REQUIRED: continue
        if e.get("work_version_id")!=case["work_version_id"] or e.get("route_id")!=case["route_id"] or "call_id" not in e or e["call_id"]!=case["call_id"]:
            return "HOLD"
        if k in by: return "HOLD"
        if not (e.get("source") and e.get("locator") and e.get("reviewer") and e.get("primary_live") is True):
            continue
        try:
            if not date.fromisoformat(e["observed_at"])<=as_of<=date.fromisoformat(e["valid_until"]): continue
        except (ValueError,TypeError,KeyError): continue
        if k=="prior_publication" and e.get("result")=="pass" and exposure=="public_or_performed" and not e.get("publisher_exception_reference"):
            continue
        if e.get("result") in ("pass","fail","closed","unknown"):
            by[k]=e["result"]
    if by.get("route_open")=="closed": return "NOT_AVAILABLE"
    if any(v=="fail" for v in by.values()): return "INELIGIBLE"
    return "READY" if approved and all(by.get(k)=="pass" for k in REQUIRED) else "HOLD"
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("case",type=Path);p.add_argument("--as-of",type=date.fromisoformat,default=date.today());a=p.parse_args()
    path=a.case.resolve()
    if path==ROOT or ROOT in path.parents:p.error("Private case must remain outside repository")
    case=json.loads(path.read_text(encoding="utf-8"))
    print(evaluate(case,a.as_of))
if __name__=="__main__":main()
