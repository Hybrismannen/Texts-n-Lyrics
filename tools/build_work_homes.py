#!/usr/bin/env python3
"""Generate one persistent Markdown work home per catalog unit.
Every author-written chat, note or file is a primary source; no separate original document is required.
Title-only references get their own pages without invented fulltext.
Exact title matches attach provisional evidence, not proof of identical authorship.
"""
import hashlib
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path
from repo_ref import REF, BLOB_BASE, TREE_BASE, RAW_BASE
from urllib.parse import quote
from rights_notice import notice

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"wiki"/"hem"
BASE="https://github.com/Hybrismannen/Texts-n-Lyrics/blob/"+REF+"/"

def load(path):
    return json.loads((ROOT/path).read_text(encoding="utf-8"))

def norm(s):
    s=unicodedata.normalize("NFKD",s.casefold())
    s="".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub("[^a-z0-9]+","",s)

def slug(s):
    s=unicodedata.normalize("NFKD",s)
    s="".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub("[^a-zA-Z0-9]+","-",s).strip("-").lower()[:62] or "untitled"

def link(path,label):
    return "["+str(label).replace("|","/")+"]("+BASE+quote(path,safe="/")+")"

def write(path,content):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(content.rstrip()+"\n",encoding="utf-8")

def tbl(columns,rows):
    fmt=lambda vs:"| "+" | ".join(str(x).replace("|","/").replace("\n"," ") for x in vs)+" |"
    return "\n".join([fmt(columns),fmt(["---"]*len(columns)),*[fmt(r) for r in rows]])+"\n"

def home(title,key,kind):
    return {"title":title,"key":key,"id":"W-"+hashlib.sha256(key.encode()).hexdigest()[:12],
            "kind":kind,"source":None,"section":None,"references":[],
            "editorial":[],"screenshots":[],"status":"awaiting_original"}

def fence(body):
    maxrun=max([len(m.group()) for m in re.finditer(r"\x60+",body)] or [0])
    delim=chr(96)*max(4,maxrun+1)
    return delim+"text\n"+body.rstrip()+"\n"+delim

def page(h,coverage):
    src=h["source"];sec=h["section"];editorial=h["editorial"];screens=h["screenshots"]
    status=h["status"]
    public=h.get("public_work")
    labels={"source_available":"Verifierad kanonisk källtext",
      "section_available":"Deltext i samlingsdokument; avgränsning preliminär",
      "editorial_only":"Redaktionell transkription; författartext ännu ej inhämtad",
      "awaiting_original":"Titeln belagd; fulltext ännu ej inhämtad",
      "external_text_read":"Fulltext läst i extern källbärare; ej publicerad här",
      "composite_work":"Sammansatt verk; individuella deltexter"}
    tagset=sorted({t for x in screens for t in x.get("visible_tags",[])})
    queries=sorted({q for x in screens for q in x.get("search_queries",["#poesi"])})
    rows=[["Verks-ID",h["id"]],["Källstatus",labels[status]],
       ["Identitet","Titelbaserad katalogpost; inte verifierad självständig verkidentitet"],
       ["Författarskap","Linus Fast enligt egen författardeklaration 2026-12-02; individuell käll- och versionskontroll separat"],
       ["Skrivdatum","Ej fastställt"],["Genre och språk","Ej fastställt utan källbaserad textklassning"]]
    result=["# "+h["title"],"",
       "> Eget verkshem · "+h["id"]+" · **"+labels[status]+"**","",
       "[Alla verkshem]("+BASE+"wiki/Verkshem.md) · [Atlas]("+BASE+"wiki/Home.md)","",
       "## Texten",""]
    if src:
        p=src["readable"] or src["original"]
        rows.append(["Källans titel",h.get("intake_sources",{}).get(src["original"],{}).get("title",src["title"])])
        result+=["**Fulltext från:** "+link(p,"läskopia")+" · "+link(src["original"],"originalfil"),"",
                 fence(src["full_text"]) if src.get("full_text","").strip() else "_Textfilen är tom._",""]
        rows += [["Arkivgrupp",src["genre"]],
                 ["Artist-/författarkreditering",{"daddy-ferma":"Daddy Ferma","lyrical-bonde":"Lyrical Bonde","linus-fast":"Linus Fast","trubadur-o":"Trubadur O","hy-the-man":"The Hy The Man"}.get(src.get("publication_credit_id"),"Ej fastställd")],
                 ["Attribueringsregel",src.get("identity_routing",{}).get("rule") or "Ej tilldelad"],
                 ["Attribueringsstatus",src.get("identity_routing",{}).get("status","Ej fastställd")],
                 ["Språk-/genrebasis",str(src.get("identity_routing",{}).get("language_base"))+" / "+str(src.get("identity_routing",{}).get("form"))],
                 ["Historisk källkreditering",", ".join(src.get("source_credit_ids",[])) or "Ingen"],
                 ["Kontrollflaggor",", ".join(src.get("identity_routing",{}).get("flags",[])) or "Inga"],
                 ["Obestyrkta artistomnämnanden",", ".join(src.get("tentative_performer_ids",[])) or "Inga registrerade"],
                 ["Källtext",link(src["original"],"Original")],
                 ["Detaljerad analys",link(coverage["source_pages"][src["original"]],"Tolvdimensionell analys")]]
    elif sec:
        result+=["_Delverkets text återges från den angivna samlingsfilen. Texten dubbelräknas inte i hela korpusen._","",
                 fence(sec["full_text"]),""]
        rows += [["Samlingsfil",link(sec["source"],"Original")],
                 ["Verkgräns",sec.get("boundary_type","Preliminär")],
                 ["Avgränsningssäkerhet",sec.get("boundary_confidence","Ej bedömd")],
                 ["Individuellt verk slutligt verifierat","Nej"],
                 ["Delverksanalys",link(coverage["section_pages"][sec["id"]],"Analys")],
                 ["Artist-/författarkreditering",sec.get("publication_credit_id") or "Ej fastställd"],
                 ["Historisk källkreditering",", ".join(sec.get("source_credit_ids",[])) or "Ingen"],
                 ["Attribueringsregel",sec.get("identity_routing",{}).get("rule") or "Ej tilldelad"]]
    elif editorial:
        result+=["_En redaktionell transkription finns. Författarens egen formulering i chatten har ännu inte kunnat kontrolleras; inget separat originaldokument krävs._","",
                 "Redaktionellt material: "+", ".join(link(x["path"],x["title"]) for x in editorial),""]
        for item in editorial:
            transcript=ROOT/item["path"]
            if transcript.is_file():
                result += ["**Redaktionell transkription (ej verifierad författartext):**","",fence(transcript.read_text(encoding="utf-8")),""]
    elif public:
        result += ["_Separat författartext har lästs i Google Drive men återpubliceras inte automatiskt i det öppna repot._" if public["kind"]=="part" else "_Sammanhållet verk i fem delar; deltexterna har egna verkshem._",""]
        rows += [["Källbärare",public["source_form"]],["Källtitel",public["source_title"]],["Källstatus","Författarens källa genomgången 2026-12-02"],["Scenbelägg",public["performance_evidence"]]]
        if public.get("version_note"):rows.append(["Version",public["version_note"]])
    else:
        result+=["_Fulltexten har ännu inte inhämtats från sin källbärare. En författarskriven chatttext är en primärkälla i sig; separat originaldokument krävs inte. Ingen text rekonstrueras utifrån titeln._",""]
    if src and src["original"] in h.get("intake_sources",{}):
        item=h["intake_sources"][src["original"]]
        if item.get("source",{}).get("type")=="author_supplied_pdf":
            rows += [["Källbärare","Författarens uppladdade PDF"],["Källtitel",item["title"]],["Källfil",item["source"]["filename"]],["Extraktionsstatus","PDF-textutdrag; typografi och sidbrytningar kan avvika från källan"]]
        if item.get("source",{}).get("type")=="apple_notes_pdf_export":
            rows += [["Källbärare","Apple Anteckningar — PDF-export"],["Källtitel",item["title"]],["Källfil",item["source"]["filename"]],["Extraktionsstatus","PDF-textutdrag; layout och sidbrytningar kan avvika från originalet"]]
    if src and public:
        rows += [["Källbärare",public["source_form"]],["Källtitel",public["source_title"]],["Scenbelägg",public["performance_evidence"]]]
        if public.get("version_note"):rows.append(["Version",public["version_note"]])
    if screens:
        rows.append(["Titel i Anteckningar",", ".join(x["title"] for x in screens)])
        rows.append(["Sökning i Anteckningar",", ".join(queries)])
        for item in screens:
            if item.get("visible_artist_credit"):
                rows.append(["Artistnamn i anteckningstitel",item["visible_artist_credit"]])
        for item in screens:
            if item.get("work_home_title"):
                rows.append(["Titelkoppling",item["title"]+" — preliminär koppling; fulltextjämförelse återstår"])
            if item.get("date_observations"):
                rows.append(["Visade datum/tider per bild",", ".join(o["source_id"]+": "+o["label"] for o in item["date_observations"])])
        dates=[x.get("date_iso") or x.get("date_label") for x in screens if x.get("date_iso") or x.get("date_label")]
        rows += [["Titeln syns i","Apple Anteckningar — iCloud, användarens skärmbild"],
                 ["Bildreferens",", ".join(sorted({sid for x in screens for sid in x["source_ids"]}))],
                 ["Datum såsom visat i appen",", ".join(sorted(set(dates))) if dates else "Ej synligt"],
                 ["Visat datum avser","Anteckningens visning, inte belagt skrivdatum"],
                 ["Titeltexten i skärmbilden","Kan vara förkortad" if any(x["title_visibility"]!="complete" for x in screens) else "Fullständigt synlig"]]
    if h["references"]:
        rows.append(["Källbärare","ChatGPT — författarskriven chatttext är primärkälla"])
        rows.append(["Register","Tidigare dokumenterad titel i chattverkregistret"])
    if editorial:rows.append(["Redaktionellt material","Tillgängligt, men ursprungskälla ej kontrollerad"])
    scope = "editorial" if editorial and not (src or sec) else "text" if (src or sec) else "pending"
    result += [notice(scope), ""]
    result+=["## Metadata","",tbl(["Fält","Uppgift"],rows),"","## Om verket",""]
    if src and src.get("editorial"):
        ed=src["editorial"]
        result += ["**AI-källgranskad arbetsläsning, ännu inte godkänd av författaren:**","",
            ed.get("note",ed.get("focus","")),"",
            "Tematiska förslag: "+", ".join(ed.get("themes",[]))+".",""]
    elif public:
        result += [public["about"],"", "Beskrivning grundad i författarens koncept; ingen författargodkänd litterär närläsning ännu.",""]
    elif src or sec:
        result += ["_Individuell, redaktionellt verifierad litterär närläsning återstår. Automatiska mätningar presenteras separat och ska inte misstolkas som författaravsikt._",""]
    else:
        result += ["Verkets titel är belagd. Utan inhämtad fulltext går det inte att slå fast vad det handlar om, vilket språk det använder eller hur det förhåller sig till andra verk.",""]
    if screens:
        result+=["Skärmbildsbelägg: posten förekommer i sökresultatet för "+", ".join(queries)+" i Apple Anteckningar. "+
             ("Synliga taggar: "+", ".join(tagset)+"." if tagset else "De individuella taggarna är inte säkert läsbara.")+
             " Skärmbilden räcker inte för en analys av textens innehåll.",""]
    result+=["## Analys",""]
    if src:
        result+=["**"+str(src.get("tokens",0))+" ord**, **"+str(src.get("types",0))+" ordformer** i källtexten.",
             "Detta är källfilens mätvärden och inte nödvändigtvis värden för ett enskilt verk i en samlingsfil.","",
             link(coverage["source_pages"][src["original"]],"Öppna fördjupad textanalys"),""]
    elif sec:
        result+=["**"+str(sec["tokens"])+" ord** i det källavgränsade textblocket.","",
                 link(coverage["section_pages"][sec["id"]],"Öppna delverksanalys"),""]
    elif public:result+=["_Ingen korpusstatistik: extern fulltext har lästs men inte importerats till det öppna repot. Tolvdimensionell närläsning återstår._",""]
    else:result+=["_Ej beräkningsbar utan inhämtad författartext: ordstatistik, berättarröst, rim, tematik och metaforik._",""]
    result+=["## Taggar",""]
    if tagset:result.append("- **Direkt avlästa taggar:** "+", ".join(tagset)+".")
    elif screens:result.append("- **Sökresultat:** "+", ".join(queries)+" (taggen kan inte säkert avläsas individuellt).")
    if src and src.get("auto_themes"):
        result.append("- **Automatiskt föreslagna temamarkörer:** "+", ".join(src["auto_themes"])+".")
    if src and src.get("auto_subjects"):
        result.append("- **Automatiska sakområdesindikatorer:** "+", ".join(src["auto_subjects"])+".")
    if not tagset and not screens and not (src and (src.get("auto_themes") or src.get("auto_subjects"))):
        result.append("_Inga verifierade innehållstaggar._")
    result+=["","## Källor och versionsrelationer",""]
    if public:
        for event_page in public["event_pages"]:
            result.append(("- Produktionsanknytning (ej framförd): " if public.get("performance_status")=="not_performed" else "- Publik produktion: ")+link(event_page,Path(event_page).stem.replace("Publikt-",""))+".")
        if public.get("parent"):result.append("- Del av: "+link(public["parent_page"],public["parent"])+".")
        if public.get("children"):
            for title,p in zip(public["children"],public["child_pages"]):result.append("- Delverk: "+link(p,title)+".")
    if src and src["original"] in h.get("intake_sources",{}):
        result.append("- Källspårning: "+link("catalog/fulltext_intake_2026-12-04.json","Importmanifest")+".")
    if src:
        for item in h.get("intake_sources",{}).values():
            if item.get("version_of")==src["original"]:
                result.append("- Separat källversion: "+link(item["path"],item["title"])+" ("+item["source"]["type"]+").")
    if src and h["title"]=="An aboundance of love":
        result.append("- Utvecklingsprojekt och seriearkitektur: "+link("wiki/hem/an-aboundance-of-love.md","An aboundance of love — utvecklingshem")+".")
    if src:result.append("- Originalfil: "+link(src["original"],src["original"])+".")
    if sec:result.append("- Del av: "+link(sec["source"],sec["source"])+".")
    if editorial:result.extend(["- Redaktionell transkription: "+", ".join(link(x["path"],x["title"]) for x in editorial)+"."])
    if h["references"]:result.append("- Primärkälla: författarens chattmeddelande; tidigare inventerat chattverk: "+link("catalog/chat-register-2024-2026.md","källregister")+".")
    if screens:result.append("- Skärmbildens metadata: "+link("catalog/apple_notes_screenshots.json","titelmanifest")+". Skärmbilderna har ännu inte arkiverats binärt i repot.")
    result+=["","**Identitet:** liknande eller identiska titlar ger en preliminär registerkoppling, inte bevis för innehållsligt identiska verk.",""]
    return "\n".join(result)

def main():
    atlas=load("docs/data/atlas.json")
    coverage=load("analytics/deep_analysis_coverage.json")
    shots=load("catalog/apple_notes_screenshots.json")
    homes={}
    def existing(title,kind):
        key=norm(title)
        if key in homes:return homes[key]
        h=home(title,key,kind);homes[key]=h;return h
    intake_path=ROOT/"catalog/fulltext_intake_2026-12-04.json"
    intake_sources={x["path"]:x for x in load("catalog/fulltext_intake_2026-12-04.json")["records"]} if intake_path.exists() else {}
    for doc in atlas["documents"]:
        source_title=doc["title"]
        home_title=intake_sources.get(doc["original"],{}).get("work_home_title",source_title)
        key=norm(home_title)
        if key in homes and homes[key]["source"]:
            key=key+"--"+hashlib.sha256(doc["original"].encode()).hexdigest()[:10]
        h=homes.setdefault(key,home(home_title,key,"canonical_source"))
        h["source"]=doc;h["status"]="source_available";h["intake_sources"]=intake_sources
    for idx,ref in enumerate(atlas["pending_chat_titles"],1):
        h=existing(ref["title"],"chat_reference")
        h["references"].append({"index":idx,"title":ref["title"]})
    for item in atlas["editorial_transcriptions"]:
        h=existing(item["title"],"editorial_transcription")
        h["editorial"].append(item)
        if not h["source"]:h["status"]="editorial_only"
    for item in shots["entries"]:
        h=existing(item.get("work_home_title",item["title"]),"screenshot_reference")
        h["screenshots"].append(item)
    for section in atlas["subworks"]:
        key=norm(section["title"])+"--segment--"+hashlib.sha256(section["source"].encode()).hexdigest()[:10]
        if key in homes:raise SystemExit("Duplicate segment key "+key)
        h=home(section["title"],key,"section")
        h["section"]=section;h["status"]="section_available"
        homes[key]=h
    public_register=load("catalog/public_works.json")
    def work_path(title):
        return "wiki/hem/"+slug(title)+"-"+hashlib.sha256(norm(title).encode()).hexdigest()[:10]+".md"
    events={event["id"]:event for event in public_register["events"]}
    for item in public_register["works"]:
        h=existing(item["title"],"public_work")
        event_pages=[events[event_id]["page"] for event_id in item["event_ids"]]
        item=dict(item,event_page=event_pages[0],event_pages=event_pages)
        if item.get("parent"):item["parent_page"]=work_path(item["parent"])
        if item.get("children"):item["child_pages"]=[work_path(x) for x in item["children"]]
        h["public_work"]=item
        if not (h["source"] or h["section"] or h["editorial"]):
            h["status"]="composite_work" if item["kind"]=="composite" else "external_text_read"
    rows=[];names=set()
    for key,h in sorted(homes.items(),key=lambda x:x[1]["title"].casefold()):
        filename=slug(h["title"])+"-"+hashlib.sha256(key.encode()).hexdigest()[:10]+".md"
        if filename in names:raise SystemExit("Wiki filename collision "+filename)
        names.add(filename)
        p=OUT/filename
        write(p,page(h,coverage))
        h["path"]=p.relative_to(ROOT).as_posix()
        h["url"]=BASE+quote(h["path"],safe="/")
        rows.append({"id":h["id"],"title":h["title"],"kind":h["kind"],"status":h["status"],
                     "page":h["path"],"url":h["url"],
                     "original":h["source"]["original"] if h["source"] else None,
                     "publication_credit_id":h["source"].get("publication_credit_id") if h["source"] else h["section"].get("publication_credit_id") if h["section"] else None,
                     "identity_routing":h["source"].get("identity_routing") if h["source"] else h["section"].get("identity_routing") if h["section"] else None,
                     "screenshot_titles":[x["title"] for x in h["screenshots"]],
                     "screenshot_source_ids":sorted({v for x in h["screenshots"] for v in x["source_ids"]}),
                     "chat_ref_indices":[x["index"] for x in h["references"]],
                     "editorial_paths":[x["path"] for x in h["editorial"]],
                     "segment_source":h["section"]["source"] if h["section"] else None,
                     "public_event":h.get("public_work",{}).get("event_page"),
                     "public_events":h.get("public_work",{}).get("event_pages",[]),
                     "public_exposure":h.get("public_work",{}).get("public_exposure"),
                     **({"performance_status":h["public_work"]["performance_status"]} if h.get("public_work",{}).get("performance_status") else {})})
    counts=Counter(x["status"] for x in rows)
    screenshot_rows=[]
    for item in shots["entries"]:
        h=homes[norm(item.get("work_home_title",item["title"]))]
        screenshot_rows.append(["["+item["title"]+"]("+h["url"]+")",
                ", ".join(item["visible_tags"]) or "Ej synligt",
                item.get("date_iso") or item.get("date_label") or "Ej synligt",
                h["status"]])
    listing=[
       "# Varje verk har ett eget hem","",
       "> En författarskriven chatttext är en primärkälla, precis som en anteckning eller fil; separat originaldokument krävs inte. Även när fulltext saknas får en verifierad titel ett eget hem med textstatus, metadata, Om verket, analysläge och taggar. En sididentitet är inte ett bevis för att verket är unikt efter fulltextjämförelse.","",
       "## Täckning","",
       tbl(["Sidtyp","Antal"],[
           ["Kanoniska källtexter med fulltext",counts["source_available"]],
           ["Deltexter i samlingsfiler",counts["section_available"]],
           ["Endast redaktionell transkription",counts["editorial_only"]],
           ["Titel belagd, fulltext saknas",counts["awaiting_original"]],
           ["Fulltext läst i extern källa",counts["external_text_read"]],
           ["Sammansatta verk",counts["composite_work"]],
           ["**Samtliga verkshem**",len(rows)]]),"",
       "**Viktigt:** detta är katalogposter, inte ett verifierat totalantal individuella litterära verk. Samma verk kan finnas i Apple Anteckningar, Drive och en äldre chatt.","",
       "[Publika verk och medverkanden]("+BASE+"wiki/Publika-verk.md)","",
       "## Litterära utvecklingsprojekt (utanför korpusstatistiken)","",
       "[An aboundance of love — litterär miniserie]("+BASE+"wiki/hem/an-aboundance-of-love.md) – eget utvecklingshem; fulltextpublicering separat.","",
       "## Apple Anteckningar – skärmbildstitlar","",
       tbl(["Titel","Synliga taggar","Visat datum","Fulltextstatus"],screenshot_rows),"",
       "## Hela registret","",
       tbl(["Verkshem","Textstatus","Källbärare"],[
           ["["+h["title"]+"]("+h["url"]+")",h["status"],h["original"] or h["segment_source"] or ("Google Drive / publik produktion" if h.get("public_event") else "Titel-/screenshotreferens")]
           for h in rows]),"",
       "## Import av kommande bilder","",
       "Lägg till nya skärmbildsposter i "+link("catalog/apple_notes_screenshots.json","titelmanifestet")+
       " och kör generatorn på nytt. Texten tas in direkt från sin källbärare när författartexten kan läsas. Separat originaldokument krävs inte.","",
       "Fullständigt maskinregister: "+link("docs/data/work_homes.json","JSON")+"."
    ]
    write(ROOT/"wiki"/"Verkshem.md","\n".join(listing))
    result={"schema_version":"1.0","homes":len(rows),"status_counts":dict(counts),
      "source_count":len(atlas["documents"]),"sections":len(atlas["subworks"]),
      "pending_chat_titles":len(atlas["pending_chat_titles"]),
      "screenshot_titles":len(shots["entries"]),
      "distinct_screenshot_placed":len({norm(x["title"]) for x in shots["entries"]}),
      "identity_warning":"homes are catalog identities, not verified unique literary works",
      "works":rows}
    write(ROOT/"docs"/"data"/"work_homes.json",json.dumps(result,ensure_ascii=False,indent=2))
    linkline="- [Verkshem för varje textenhet]("+BASE+"wiki/Verkshem.md) – text, metadata, om verket, analys och taggar."
    for p in (ROOT/"README.md",ROOT/"wiki"/"Home.md",ROOT/"wiki"/"_Sidebar.md"):
        if not p.exists():continue
        txt=p.read_text(encoding="utf-8")
        if "wiki/Verkshem.md" not in txt:
            title,sep,rest=txt.partition("\n")
            write(p,title+"\n\n"+linkline+"\n\n"+rest if sep else txt+"\n"+linkline)
    operations_line="- [Drift, uppdatering och publiceringsstatus]("+BASE+"REPO_OPERATIONS.md) – realtidskontroller, källluckor och aktivering av GitHub Pages/Wiki."
    for target_path in (ROOT/"README.md",ROOT/"wiki"/"Home.md",ROOT/"wiki"/"_Sidebar.md"):
        if not target_path.exists():continue
        txt=target_path.read_text(encoding="utf-8")
        if "REPO_OPERATIONS.md" not in txt:
            title,sep,rest=txt.partition("\n")
            write(target_path,title+"\n\n"+operations_line+"\n\n"+rest if sep else txt+"\n"+operations_line)
    print(json.dumps({"homes":len(rows),"statuses":dict(counts),"screen_titles":len(shots["entries"]),
       "screen_title_matches_existing":sum(bool(h["screenshots"] and (h["references"] or h["source"] or h["editorial"])) for h in homes.values())},ensure_ascii=False))

if __name__=="__main__":
    main()
