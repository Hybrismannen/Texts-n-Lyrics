#!/usr/bin/env python3
"""WP01 derived inventory, provenance, source-lock and routing receipt. No new literary interpretations."""
import json, csv, hashlib, re
from collections import Counter
from pathlib import Path
from repo_ref import REF, BLOB_BASE, TREE_BASE, RAW_BASE
from urllib.parse import quote
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
def write(p,v):
    p=ROOT/p;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(v.rstrip()+"\n",encoding="utf-8")
def table(head,rows):
    fmt=lambda vs:"| "+" | ".join(str(x).replace("|","/").replace("\n"," ") for x in vs)+" |"
    return "\n".join([fmt(head),fmt(["---"]*len(head)),*[fmt(x) for x in rows]])
def main():
    a=read("docs/data/atlas.json");h=read("docs/data/work_homes.json");u=read("analytics/unique_text_index.json");q=read("analytics/editorial_quality_audit.json")
    intake=read("catalog/fulltext_intake_2026-12-04.json");lock=read("harp/AUTHOR-LOCK-MANIFEST.json");docs=a["documents"];homes=h["works"]
    assert len(docs)==u["canonical_unique_texts"]==h["source_count"]==q["canonical_sources"]
    assert len(set(d["id"] for d in docs))==len(docs)
    assert len(set(w["id"] for w in homes))==len(homes)==h["homes"]
    assert len(set(r["path"] for r in intake["records"]))==len(intake["records"])
    lineage={x["original"]:x for x in u["records"]}
    for x in intake["records"]:
        assert x["path"] in lock["files"] and x["path"] in lineage,x["path"]
        if x.get("version_of"):assert lineage[x["path"]]["canonical"]==x["version_of"],x["path"]
    actual={p.relative_to(ROOT).as_posix():hashlib.sha1(b"blob "+str(len(p.read_bytes())).encode()+b"\0"+p.read_bytes()).hexdigest() for folder in ("originals","readable") for p in (ROOT/folder).rglob("*") if p.is_file()}
    assert actual==lock["files"],"locked source mismatch"
    src_by_path={x["original"]:x for x in docs}
    missing=[w["title"] for w in homes if w["status"]=="awaiting_original"]
    editorial=[w["title"] for w in homes if w["status"]=="editorial_only"]
    credit=Counter(d.get("publication_credit_id") or "unassigned" for d in docs)
    flags=Counter(f for d in docs for f in d["identity_routing"]["flags"])
    rows=[{"source_id":d["id"],"path":d["original"],"title":d["title"],"credit":d.get("publication_credit_id"),"source_credit_ids":d.get("source_credit_ids",[]),**d["identity_routing"]} for d in docs]
    pending=[r for r in rows if r["flags"]]
    report={"schema":"1.0","status":"validated_proposal_not_author_approved","canonical_sources":len(docs),"physical_source_files":u["source_files"],"readable_files":u["readable_files"],"excluded_versions_duplicates":u["excluded_duplicate_or_version"],"unreadable_sources":u["unreadable_or_too_short"],"homes":h["homes"],"home_status":h["status_counts"],"locked_files_verified":len(actual),"intake_files":len(intake["records"]),"credit_distribution":dict(credit),"attribution_flags":dict(flags),"attribution_review_count":len(pending),"segment_credit_distribution":dict(Counter(d.get("publication_credit_id") or "unassigned" for d in a["subworks"])),"source_checked_artist_adjudications":sum(bool(d["identity_routing"].get("manual_review")) for d in docs),"missing_titles":missing,"editorial_only":editorial,"ai_close_readings":q["source_checked_interpretations"],"new_close_readings_required":q["unreviewed"],"author_approved":q["human_approved"],"refa":"HOLD","wp02":"all canonical readings recorded" if not q["unreviewed"] else "machine baseline ready; source approval and qualitative work pending"}
    write("analytics/wp01_integrity.json",json.dumps(report,ensure_ascii=False,indent=2))
    segment_rows=[{"source_id":d["id"],"path":d["source"],"title":d["title"],"credit":d.get("publication_credit_id"),"source_credit_ids":d.get("source_credit_ids",[]),**d["identity_routing"]} for d in a["subworks"]]
    write("analytics/artist-routing.json",json.dumps({"policy":"catalog/artist-routing-policy.json","credits":dict(credit),"review_count":len(pending),"records":rows,"segments":segment_rows},ensure_ascii=False,indent=2))
    write("docs/data/artist-routing.json",json.dumps({"credits":dict(credit),"review_count":len(pending),"records":rows,"segments":segment_rows},ensure_ascii=False))
    credits={"daddy-ferma":"Daddy Ferma","lyrical-bonde":"Lyrical Bonde","linus-fast":"Linus Fast","trubadur-o":"Trubadur O","hy-the-man":"The Hy The Man","unassigned":"Ej tilldelad"}
    write("wiki/Artist-Routing.md","# Artistattribuering — författarregel 2026-12-04\n\n[Regel](../catalog/artist-routing-policy.json) · [Maskinregister](../analytics/artist-routing.json)\n\nKrediteringen skiljer artistpersona från det överordnade författarskapet. Språkmarkörer är preliminära och inte bevis för framförande. Namn i källrubriker bevaras även vid avvikelse.\n\n"+table(["Kreditering","Källtexter"],[(credits.get(k,k),v) for k,v in sorted(credit.items())])+"\n\n## Granskningskö\n\n"+table(["Källa","Tilldelning","Form / språk","Kontrollflaggor"],[(r["title"],credits.get(r["credit"],r["credit"] or "Ej tilldelad"),r["form"]+" / "+r["language_base"],", ".join(r["flags"])) for r in pending])+"\n\n## Samtliga texter\n\n"+table(["Källa","Tilldelning","Regel"],[(r["title"],credits.get(r["credit"],r["credit"] or "Ej tilldelad"),r["rule"] or "Ej avgjord") for r in rows]))
    write("reports/WP01-CORPUS-INTEGRITY.md","# WP01 — Corpus Integrity & Data Management Report v1.0\n\n**Status: validerat förslag; Author Lock och RefA HOLD.**\n\n"+table(["Kontroll","Resultat"],[(k,json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else v) for k,v in report.items()])+"\n\n## Källprincip och avgränsning\n\nKällmanifestet skiljer författarens originalbärare från UTF-8-utdrag, versioner, redaktionella transkriptioner och delverk. Ingen skyddad fil har ändrats under byggkörningen. 132 tilläggsobjekt är tidigare förslagsimporter. PDF-exporternas typografi och bilder finns i författarens levererade underlag, inte återgivna som byteidentiska anteckningar. Titelmatchningar är preliminära när tidigare chattversion inte kunnat läsas.\n\n## Godkännande och WP02\n\nAutomatiska tester verifierar struktur, källtext och register, inte litterär tolkning, upphovsrätt eller slutligt författargodkännande. Läs de två kvarvarande titelposterna och redaktionella transkriptionerna när verklig författartext kan nås. Fullständig Drive-innehållsjämförelse, individuella verkgränser, datum och språkklassning återstår där belägg saknas. Inga nya externa manusinskick eller live-publiceringsbeslut.\n\n## References\n\nFast, L. (2026). Författardirektiv om artistattribuering, 4 december. Privat meddelande; dokumenterat i [regelmanifest](../catalog/artist-routing-policy.json).\n\nFast, L. (2026). Samlad källimport, 4 december. [Käll- och versionsmanifest](../catalog/fulltext_intake_2026-12-04.json).\n\nPius System Codex 5.0 (u.å.), Appendix O, s. 190–191. Projektets uppladdade styrdokument. [HARP-översikt](../harp/README.md) – tidigare RefA-snapshot är historisk, aktuell clearance inte fastställd.\n\n[Maskinell validering](../analytics/wp01_integrity.json) · [Artistattribuering](../wiki/Artist-Routing.md).")
    # Replace static operational counts with this build's authoritative receipt.
    op=ROOT/"REPO_OPERATIONS.md";old=op.read_text(encoding="utf-8")
    a0=old.index("## Aktuell datastatus") if "## Aktuell datastatus" in old else old.index("## Status per");a1=old.index("## WP02 – analysstatus",a0) if "## WP02 – analysstatus" in old[a0:] else old.index("## Kanonisk arkitektur",a0)
    old=old[:a0]+"## Aktuell datastatus\n\n"+table(["Mätetal","Antal"],[("Kanoniska källtexter",len(docs)),("Verkshem",h["homes"]),("Fulltextluckor",len(missing)),("Redaktionella transkriptioner",len(editorial)),("Källfiler och läskopior med verifierad hash",len(actual)),("Källankrade AI-närläsningar",q["source_checked_interpretations"])])+"\n\n[WP01-kontrollrapport](reports/WP01-CORPUS-INTEGRITY.md) · [Datakvitto](analytics/wp01_integrity.json).\n\n"+old[a1:]
    old=re.sub(r"inklusive \d+ verkshem","inklusive samtliga registrerade verkshem",old)
    a0=old.index("## Inhämtning som ännu återstår");a1=old.index("### Auktoritetsprincip",a0)
    old=old[:a0]+"## Inhämtning som ännu återstår\n\n"+ "\n".join("- "+x for x in missing+editorial)+"\n\nÖvriga källversioner och samlingsgränser kan behöva ytterligare kontroll. Se källmanifest och WP01-rapport.\n\n"+old[a1:]
    write("REPO_OPERATIONS.md",old)
    pub=ROOT/"publication-library/README.md";v=pub.read_text(encoding="utf-8");v=re.sub(r"\d+ work homes\.",str(h["homes"])+" work homes.",v);write("publication-library/README.md",v)
    for p in ("README.md","wiki/Home.md","wiki/_Sidebar.md"):
        path=ROOT/p;t=path.read_text(encoding="utf-8")
        for label,link in [("WP01 – korpusintegritet","reports/WP01-CORPUS-INTEGRITY.md"),("Artistattribuering – regel och granskningskö","wiki/Artist-Routing.md"),("Publika verk och medverkanden","wiki/Publika-verk.md")]:
            if link not in t:t=t.split("\n",1)[0]+"\n\n- ["+label+"](https://github.com/Hybrismannen/Texts-n-Lyrics/blob/"+REF+"/"+link+")\n"+t.split("\n",1)[1]
        write(p,t)
    from wp01_metadata import main as build_metadata
    build_metadata()
    print(json.dumps(report,ensure_ascii=False))
if __name__=="__main__":main()
