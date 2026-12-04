#!/usr/bin/env python3
"""Local publication discovery, validation and derived views. No network or submissions."""
import argparse
import csv
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LIB=ROOT/"publication-library"
REG=LIB/"registry/registry.json"
BRIDGE=LIB/"registry/work-bridge.json"
TAX=LIB/"taxonomy/literary-taxonomy.json"
VIEW=ROOT/"docs/data/publication_intelligence.json"
def read(path):
    return json.loads(path.read_text(encoding="utf-8"))
def write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def require(value,message):
    if not value: raise ValueError(message)
def validate(r,tax):
    require(r["schema_version"]=="2.0","schema")
    ids=set()
    for field in ("sources","publications","publishers","profiles","routes","calls","evidence","samples"):
        v=[x["id"] for x in r[field]]
        require(len(set(v))==len(v) and not ids.intersection(v),"duplicate "+field)
        ids.update(v)
    src={x["id"]:x for x in r["sources"]}
    pubs={x["id"] for x in r["publications"]}
    routes={x["id"] for x in r["routes"]}
    ev={x["id"]:x for x in r["evidence"]}
    forms={x["id"] for x in tax["forms"]}
    for s in src.values():
        require(s["permission"]["automation"] in ("blocked","blocked_pending_review","approved"),"permission")
        if s["permission"]["automation"]=="approved":
            require(s.get("last_reviewed") and s["permission"].get("terms_url"),"automation permission evidence")
    for p in r["publications"]:
        require(set(p["source_ids"])<=set(src),"publication source")
    for e in ev.values():
        require(e["entity_id"] in ids and e["source_ids"] and set(e["source_ids"])<=set(src),"evidence reference "+e["id"])
        if e["load_bearing"]:
            require(e["quality"]=="official_live" and e.get("locator") and e.get("observed_at") and e.get("valid_until"),"unsupported live evidence")
    for field in ("profiles","routes","calls"):
        for x in r[field]:
            require(set(x["evidence_ids"])<=set(ev),"evidence link "+x["id"])
            if field!="calls":
                require(x["publication_id"] in pubs,"publication link")
                require(set(x.get("genres",x.get("forms",[])))<=forms,"form "+x["id"])
            else:
                require(x["route_id"] in routes,"call route")
                if x["status"]=="live_verified":
                    require(any(ev[i]["load_bearing"] for i in x["evidence_ids"]),"unsupported live call")
            if field=="routes":
                for k,v in x["rules"].items():
                    require(any(ev[i]["entity_id"]==x["id"] and ev[i]["field"]==k and ev[i]["value"]==v for i in x["evidence_ids"]),"route evidence "+x["id"]+" "+k)
                if x["live_status"]=="live_verified":
                    require(any(ev[i]["field"]=="live_status" and ev[i]["value"]=="live_verified" and ev[i]["load_bearing"] for i in x["evidence_ids"]),"unsupported live route")
    require(len(r["profiles"])==len(pubs) and {x["publication_id"] for x in r["profiles"]}==pubs,"profile coverage")
    return True
def build_bridge(tax):
    homes=read(ROOT/"docs/data/work_homes.json")["works"]
    def csv_rows(name):
        with (ROOT/"analytics"/name).open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
    lookup={}
    for t in csv_rows("document_tags.csv"):lookup.setdefault(t["source"],[]).append(t)
    docs={d["path"]:d for d in csv_rows("documents.csv")}
    index={x["original"]:x["readable"] for x in csv_rows("unique_text_index.csv") if x["status"]=="canonical"}
    themes={t["sv"]:t["id"] for t in tax["themes"]}
    works=[]
    for w in homes:
        original=w.get("original")
        p=index.get(original,original) if original else None
        doc=docs.get(p)
        t=lookup.get(p,[])
        group=(doc.get("form_source") if doc else None) or (t[0]["genre_or_form"] if t else None)
        works.append({"work_id":w["id"],"title":w["title"],"source_status":w["status"],
                      "form_suggestions":tax["mapping_rules"].get(group,[]),
                      "theme_suggestions":list(dict.fromkeys(themes[x["tag"]] for x in t if x["dimension"]=="theme" and x["tag"] in themes)),
                      "author_confirmed":False,"version_id":None,"language":(w.get("identity_routing") or {}).get("language_base"),
                      "publication_credit_id":w.get("publication_credit_id"),
                      "public_exposure":w.get("public_exposure") or ("potentially_public" if w["status"] in ("source_available","section_available") else None),"source_page":w["page"],
                      "classification_basis":{"path":p,"form_source":group,"scope":"source_file_not_work_confirmed"} if doc else None})
    return {"generated_from":"work_homes.json + unique_text_index.csv + documents.csv + document_tags.csv","status":"discovery_only","works":works}
def build_view(r,wb,tax):
    profiles={p["publication_id"]:p for p in r["profiles"]}
    rows=[]
    for p in r["publications"]:
        prof=profiles[p["id"]]
        primary=prof["level"]=="declared_primary"
        routes=[{k:x[k] for k in ("id","forms","kind","rules","live_status","review_status","evidence_ids")} for x in r["routes"] if x["publication_id"]==p["id"]]
        rows.append({"id":p["id"],"name":p["name"],"region":p["region"],"url":p["official_url"] if primary else None,"level":prof["level"],"genres":prof["genres"],"focus":prof["focus"] if primary else None,"tags":prof["tags"] if primary else [],"routes":routes,"evidence_ids":prof["evidence_ids"]})
    summary={"publications":len(rows),"declared_profiles":sum(p["level"]=="declared_primary" for p in rows),"routes":len(r["routes"]),"calls":len(r["calls"]),"live_calls":sum(x["status"]=="live_verified" for x in r["calls"]),"sources":len(r["sources"]),"field_observations":len(r["evidence"]),"work_homes":len(wb["works"])}
    return {"schema_version":"2.0","baseline_date":r["baseline_date"],"summary":summary,"publications":rows,"works":wb["works"],"taxonomy":tax,"calls":r["calls"]}
def related_form(form,accepted,tax):
    if form in accepted:return True
    if form in ("song_lyric","spoken_word","performance"):return False
    parent={x["id"]:x["broader"] for x in tax["forms"]}
    seen=set()
    while parent.get(form) and form not in seen:
        seen.add(form);form=parent[form]
        if form in accepted:return True
    return False
def suggestions(work,pubs,tax):
    if work["source_status"] not in ("source_available","section_available","editorial_only"):return []
    out=[]
    for p in pubs:
        forms=[f for f in work["form_suggestions"] if related_form(f,p["genres"],tax)]
        if forms:
            out.append({"publication_id":p["id"],"name":p["name"],"forms":forms,"theme_signals":sorted(set(work["theme_suggestions"])&set(p["tags"])),"profile_level":p["level"],"status":"HOLD","reason":"Discovery only; author/version and current route rules not confirmed"})
    return sorted(out,key=lambda x:(x["profile_level"]!="declared_primary",-len(x["theme_signals"]),x["name"].casefold()))
REQUIRED=("form","language","length","author_eligibility","prior_publication","ai_policy","rights","fee","simultaneous","route_open")
def clearance(checks,fresh_primary=False,author_confirmed=False,human_approved=False):
    """Private manual review helper; booleans alone are not verified evidence."""
    if any(checks.get(k)=="fail" for k in REQUIRED):return "INELIGIBLE"
    if checks.get("route_open")=="closed":return "NOT_AVAILABLE"
    if not(fresh_primary and author_confirmed and human_approved):return "HOLD"
    return "READY" if all(checks.get(k)=="pass" for k in REQUIRED) else "HOLD"
def queue(r):
    prof={p["publication_id"]:p for p in r["profiles"]}
    return sorted([{"publication_id":p["id"],"name":p["name"],"action":"recheck official guidelines and source permissions" if prof[p["id"]]["level"]=="declared_primary" else "independently identify official publisher","priority":0 if prof[p["id"]]["level"]=="declared_primary" else 1,"automation":"BLOCKED_PENDING_REVIEW"} for p in r["publications"]],key=lambda x:(x["priority"],x["name"].casefold()))
def main():
    a=argparse.ArgumentParser(description=__doc__);sub=a.add_subparsers(dest="cmd",required=True)
    for name in ("validate","build","queue"):sub.add_parser(name)
    for name in ("work","publication"):
        p=sub.add_parser(name);p.add_argument("id");p.add_argument("--limit",type=int,default=20)
    p=sub.add_parser("validate-batch");p.add_argument("file",type=Path)
    args=a.parse_args();r,tax=read(REG),read(TAX);validate(r,tax)
    if args.cmd=="validate-batch":
        candidate=read(args.file);validate(candidate,tax)
        old={p["id"]:p["legacy_id"] for p in r["publications"]};new={p["id"]:p["legacy_id"] for p in candidate["publications"]}
        require(all(k in new and new[k]==v for k,v in old.items()),"identity preservation")
        print("PASS structure only. Source permission and human diff review required. No import performed.");return
    if args.cmd=="validate":print("PASS registry references, forms, evidence and fail-closed live flags");return
    if args.cmd=="queue":print(json.dumps(queue(r),ensure_ascii=False,indent=2));return
    wb=build_bridge(tax);data=build_view(r,wb,tax)
    if args.cmd=="build":
        write(BRIDGE,wb);write(VIEW,data);print(json.dumps(data["summary"]));return
    if args.cmd=="work":
        w=next((x for x in wb["works"] if x["work_id"]==args.id),None)
        if w is None:a.error("unknown work ID")
        result=suggestions(w,data["publications"],tax)
    else:
        p=next((x for x in data["publications"] if x["id"]==args.id),None)
        if p is None:a.error("unknown publication ID")
        result=[{"work_id":w["work_id"],"title":w["title"],**m} for w in wb["works"] for m in suggestions(w,[p],tax)]
    print(json.dumps(result[:max(0,args.limit)],ensure_ascii=False,indent=2))
if __name__=="__main__":main()
