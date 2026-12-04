#!/usr/bin/env python3
"""Editorial completeness, provenance, responsibility and actionable QA dashboards."""
from __future__ import annotations
import csv
import json
from pathlib import Path
from repo_ref import REF, BLOB_BASE, TREE_BASE, RAW_BASE
from collections import Counter, defaultdict
from urllib.parse import quote

ROOT=Path(__file__).resolve().parents[1]
WIKI=ROOT/"wiki"
OUT=ROOT/"analytics"
REPO="https://github.com/Hybrismannen/Texts-n-Lyrics/blob/"+REF+"/"

def load(path):
    return json.loads((ROOT/path).read_text(encoding="utf-8"))
def link(path,label):
    return "["+label.replace("|","/").replace("[","(").replace("]",")")+"]("+REPO+quote(path,safe="/")+")"
def table(head,rows):
    def row(values):return "| "+" | ".join(str(x).replace("|","/").replace("\n"," ") for x in values)+" |"
    return "\n".join([row(head),row(["---"]*len(head)),*[row(x) for x in rows]])+"\n"
def write(path,s):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(s.rstrip()+"\n",encoding="utf-8")

def main():
    atlas=load("docs/data/atlas.json")
    coverage=load("analytics/deep_analysis_coverage.json")
    config=load("catalog/editorial_validation.json")
    docs=atlas["documents"]
    review=[d for d in docs if d.get("editorial_review_status")=="source_checked_ai_interpretation"]
    unchecked=[d for d in docs if d.get("editorial_review_status")!="source_checked_ai_interpretation"]
    if len(review)!=len(config["reviews"]):
        raise SystemExit("Editorial review count mismatch")
    if coverage["canonical"]!=len(docs) or atlas["summary"]["canonical_unique_texts"]!=len(docs):
        raise SystemExit("Canonical grain unexpected, inspect source before continue")
    for d in review:
        cfg=config["reviews"].get(d["original"])
        if cfg is None:raise SystemExit("Review has no entry "+d["original"])
        normalized=" ".join(d["full_text"].casefold().split())
        for anchor in cfg["evidence"]:
            if " ".join(anchor.casefold().split()) not in normalized:
                raise SystemExit("Review evidence absent "+d["original"]+" → "+anchor)
    confirmed=Counter()
    mention=Counter()
    evidence_rows=[]
    for d in docs:
        for x in d.get("attribution_evidence",[]):
            artist=x["artist"]
            if x["count_in_artist_profile"]:confirmed[artist]+=1
            else:mention[artist]+=1
            evidence_rows.append([link(coverage["source_pages"][d["original"]],d["title"]),
                                  artist,x["status"],x["confidence"],
                                  "Ja" if x["count_in_artist_profile"] else "Nej"])
    for artist,profile in atlas["artists"].items():
        if artist=="linus-fast":continue
        if profile["size"]!=confirmed[artist]:raise SystemExit("Artist profile mismatch "+artist)
    segments=atlas["subworks"]
    segdoc={d["original"] for d in docs if d.get("segment_audit",{}).get("rule_applied")}
    if len(segdoc)!=len(config["segment_rules"]):raise SystemExit("Unreviewed source segmentation")
    parts=[]
    for s in segments:
        source=next(d for d in docs if d["original"]==s["source"])
        target=coverage["section_pages"].get(s["id"])
        if not target:raise SystemExit("Missing segment page "+s["title"])
        parts.append([link(target,s["title"]),link(coverage["source_pages"][s["source"]],source["title"]),
                      s["boundary_type"],s["boundary_confidence"],
                      link(s["overlap_evidence"]["related_original"],"Överlapp") if s.get("overlap_evidence") and s["overlap_evidence"].get("related_original") else "—"])
    def priority(d):
        if d["segment_audit"]["rule_applied"] or d["tentative_performer_ids"]:return "P1: verkgräns/attribution"
        if d["tokens"]>=550:return "P2: längre text / blandad form"
        return "P3: närläsning"
    queue=sorted(unchecked,key=lambda d:(priority(d),-d["tokens"],d["title"].casefold()))
    reviewed=sorted(review,key=lambda d:d["title"].casefold())
    overview="# Kvalitetsdashboard – redaktionell granskningsstatus\n\n"
    overview+="**Datagrund:** "+link("analytics/unique_text_index.json","kanoniskt originalregister")+" · "+link("analytics/deep_analysis_coverage.json","sidtäckning")+".\n\n"
    overview+=table(["Kontrollerbar status","Antal","Innebörd"],[
      ["Unika kanoniska källtexter",len(docs),"Primär analysenhet; original+läskopia räknas en gång"],
      ["Textenheter med source-checked AI-närläsning",len(review),"Belagd mot källtext men inte godkänd av författaren"],
      ["Textenheter som väntar på textspecifik närläsning",len(unchecked),"Enbart regelbaserad analys finns"],
      ["Källfiler med segmenteringsregler",len(segdoc),"Textblock undersökta, inte säkra individuella verk"],
      ["Preliminära deltextblock",len(segments),"Har egna sidor och räknas inte som nya källor"],
      ["Källor med endast osäkra artistnamnsomnämnanden",sum(bool(d["tentative_performer_ids"]) for d in docs),"Inkluderas inte i säkra artisttotaler"],
      ["Historiska chattreferenser",len(atlas["pending_chat_titles"]),"Referensregister, inte antal saknade fulltexter"],
      ["Mänskligt godkända litterära tolkningar",0,"Författarens godkännande har inte dokumenterats"]
    ])+"\n"
    overview+="## Valideringsnivåer\n\n"
    overview+="1. **Maskinkontrollerad fulltext:** för "+str(len(docs))+" källor; frekvens och struktur kan räknas om.\n"
    overview+="2. **Källankrad AI-närläsning:** "+str(len(review))+" specifika texter, med kontrollerade belägg.\n"
    overview+="3. **Provisorisk verksegmentering:** elva textblock ur tre källor; en angiven återanvändning av text.\n"
    overview+="4. **Författarens godkännande:** ännu inte registrerat, får aldrig antas.\n\n"
    overview+="## Granskningsvägar\n\n"
    overview+="- "+link("wiki/Review-Queue.md",str(len(unchecked))+" textenheter att närläsa")+"\n"
    overview+="- "+link("wiki/Attribution-Review.md","Artistattribuering – belägg och osäkerhet")+"\n"
    overview+="- "+link("wiki/Segmentation-Review.md","Verkgränser och textåteranvändning")+"\n"
    overview+="- "+link("wiki/Version-Candidates.md","Möjliga textvarianter och återbruk")+"\n"
    overview+="- "+link("wiki/Texts-Index.md","Alla individuella Markdown-sidor")+"\n"
    overview+="- "+link("wiki/Deep-Method.md","Analysramverk")+"\n\n"
    overview+="**Kvalitetsprincip:** artistnämning ≠ artistkredit, fil ≠ litterärt verk, dokumentversion ≠ nytt verk, ordträff ≠ bevisad tolkning.\n"
    write(WIKI/"Quality-Overview.md",overview)
    queue_text="# Närläsningskö – redaktionell validering\n\n"
    queue_text+="**Status:** "+str(len(review))+" av "+str(len(docs))+" har fått källankrad AI-tolkning; "+str(len(unchecked))+" återstår. Alla "+str(len(docs))+" har redan kvantitativa analyssidor.\n\n"
    queue_text+="Prioritering är en **administrativ heuristik** för kvalitetsarbete, inte en rangordning av verkens litterära värde.\n\n"
    queue_text+="## Källankrade tolkningar som redan finns\n\n"
    queue_text+=table(["Text","Källbelägg","Status"],[
        [link(coverage["source_pages"][d["original"]],d["title"]),
         "; ".join(d["editorial"].get("source_evidence",[])),
         "AI-källkontrollerad / mänskligt ej godkänd"]
         for d in reviewed])+"\n"
    queue_text+="## Resterande textenheter\n\n"
    queue_text+=table(["Text","Ord","Prioritet","Obekräftad artistidentitet"],[
        [link(coverage["source_pages"][d["original"]],d["title"]),d["tokens"],
          priority(d),", ".join(d["tentative_performer_ids"]) or "—"] for d in queue])+"\n"
    queue_text+="Framtida granskning ska dokumentera faktisk rubrik, textrader som evidens, tolkningens status och redaktionell säkerhet. Ingen text bör förses med påhittad upphovsperson eller originaldatering.\n"
    write(WIKI/"Review-Queue.md",queue_text)
    attr="# Artistattribuering – källbevis och osäkra namn\n\n"
    attr+="**Författarnivå:** Författarskapet Linus Fast är överordnat; den litterära kreditprofilen Linus Fast räknas separat från artistprofilerna.\n\n"
    attr+=table(["Artistpersona","Källor med effektiv artistkreditering","Källor med enbart namn i text"],[
        [artist,confirmed[artist],mention[artist]] for artist in sorted(set(confirmed)|set(mention))])+"\n"
    attr+="## Granularitet\n\n- **Titel/samling:** namn i rubrik eller filnamn – hög säkerhet.\n"
    attr+="- **Inledande kreditering eller personadeklaration:** medelhög säkerhet; ingår tills vidare i artistprofil.\n"
    attr+="- **Omnämnande i löptext:** låg säkerhet; räknas inte som artistattribuering.\n"
    attr+="- **Författarupphov och framförande:** dessa är olika relationer och är inte fastställda i samma steg.\n\n"
    attr+="## Hela granskningsregistret\n\n"+table(["Textens analyssida","Namn","Källkoppling","Säkerhet","Räknas i artistprofil"],evidence_rows)
    attr+="\n## Arbetsprincip\n\nFörfattarens direktiv 2026-12-04 styr kreditering via genre, huvudspråk och patoisinslag. Historiska källkrediteringar bevaras, språkmarkörer är preliminära och konfliktfall granskas i WP01:s attribueringsregister. \n"
    write(WIKI/"Attribution-Review.md",attr)
    segment="# Verkgränser och återanvändning – källgranskning\n\n"
    segment+="**Källbas:** "+str(len(segdoc))+" samlings- eller utkastfiler, "+str(len(parts))+" preliminära block. De är inte nya individuellt verifierade original.\n\n"
    segment+=table(["Identifierad deltext","Föräldradokument","Gräns","Säkerhet","Källöverlapp"],parts)+"\n"
    for src in sorted(segdoc):
        d=next(x for x in docs if x["original"]==src)
        audit=d["segment_audit"]
        segment+="### "+d["title"]+"\n\n"
        segment+="- Källa: "+link(d["original"],d["original"])+"\n"
        segment+="- Regel: "+audit.get("description","")+"\n"
        segment+="- Text före första segmentgränsen: "+str(audit.get("unsegmented_prefix_characters",0))+" tecken.\n"
        if audit.get("note"):segment+="- Redaktionsnotering: "+audit["note"]+"\n"
        segment+="\n"
    segment+="## Betydelsen av likhet mellan Draftlyrics och Handbook for mercy\n\n"
    overlap=[x for x in segments if x.get("overlap_evidence") and x["overlap_evidence"].get("related_original")]
    for x in overlap:
        e=x["overlap_evidence"]
        segment+=f'- **{x["title"]}:** {e["shared_distinct_four_grams"]} gemensamma distinkta fyrordsföljder med {e["related_original"]}. Detta är belägg för textåteranvändning, men inte för att filerna är identiska eller samma färdiga verk.\n'
    segment+="\n**Nästa redaktionella kontroll:** avsluta rubrikfria textblock, jämför återkommande refränger och etablera vilka segment som är fullständiga verk kontra utkast/varianter. Källfilerna förblir oförändrade.\n"
    write(WIKI/"Segmentation-Review.md",segment)
    qa={"schema":"1.0","canonical_sources":len(docs),"source_checked_interpretations":len(review),
       "unreviewed":len(unchecked),"human_approved":0,"bounded_sources":len(segdoc),
       "provisional_segments":len(segments),"artist_confirmed":dict(confirmed),"artist_mentions_only":dict(mention),
       "reviewed_sources":[d["original"] for d in reviewed],
       "unreviewed_sources":[d["original"] for d in queue],
       "overlap_candidates":[{"source":x["source"],"segment":x["title"],"evidence":x["overlap_evidence"]}
                             for x in segments if x.get("overlap_evidence")]}
    write(OUT/"editorial_quality_audit.json",json.dumps(qa,ensure_ascii=False,indent=2))
    write(ROOT/"docs"/"data"/"editorial_quality_audit.json",
          json.dumps(qa,ensure_ascii=False,indent=2))
    link_index={
      "source_pages":coverage["source_pages"],
      "section_pages":coverage["section_pages"],
      "pending_pages":coverage["pending_pages"],
      "editorial_pages":coverage["editorial_pages"],
    }
    write(ROOT/"docs"/"data"/"wiki_links.json",
          json.dumps(link_index,ensure_ascii=False,indent=2))
    home=WIKI/"Home.md"
    if home.exists():
        content=home.read_text(encoding="utf-8")
        if "Quality-Overview.md" not in content:
            content=content.replace("\n", "\n\n## Redaktionell kvalitetsstatus\n\n"+
                "- "+link("wiki/Quality-Overview.md","Samlad kvalitetsdashboard")+"\n"+
                "- "+link("wiki/Attribution-Review.md","Artistattribuering och osäkra omnämnanden")+"\n"+
                "- "+link("wiki/Segmentation-Review.md","Granskade textgränser")+"\n"+
                "- "+link("wiki/Review-Queue.md","Källkontrollerade och återstående närläsningar")+"\n\n",1)
            write(home,content)
    sidebar=WIKI/"_Sidebar.md"
    if sidebar.exists():
        content=sidebar.read_text(encoding="utf-8")
        if "Quality-Overview.md" not in content:
            content+="\n- [Kvalitetsdashboard]("+REPO+"wiki/Quality-Overview.md)\n"
            content+="- [Verkfamiljer och textåterbruk]("+REPO+"wiki/Version-Candidates.md)\n"
            content+="- [Verkgränser]("+REPO+"wiki/Segmentation-Review.md)\n"
            content+="- [Artistattribuering]("+REPO+"wiki/Attribution-Review.md)\n"
            content+="- [Närläsningskö]("+REPO+"wiki/Review-Queue.md)\n"
            write(sidebar,content)
    print(json.dumps({k:v for k,v in qa.items() if k not in ("reviewed_sources","unreviewed_sources","overlap_candidates")},ensure_ascii=False))
if __name__=="__main__":main()
