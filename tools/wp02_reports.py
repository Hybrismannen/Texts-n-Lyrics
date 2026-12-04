#!/usr/bin/env python3
"""WP02: reproducible analytical register, synthesis and conservative publication discovery.
No alteration of authorial source files. Qualitative readings are versioned editorial input.
"""
from pathlib import Path
from repo_ref import REF, BLOB_BASE, TREE_BASE, RAW_BASE
from collections import Counter, defaultdict
from statistics import median, mean
from urllib.parse import quote
from itertools import combinations
import hashlib, json, re
import analyze_archive as A
import deep_analyze as D
import publication_intelligence as P

ROOT=Path(__file__).resolve().parents[1]
BASE="6da64b6b7ad3d3a7a426eb5dd20367408e9eb85a"
REPO="https://github.com/Hybrismannen/Texts-n-Lyrics"
PROPOSAL=REF
REPORT=ROOT/"reports"/"WP02"
def read(path):return json.loads((ROOT/path).read_text(encoding="utf-8"))
def write(path,body):
    p=ROOT/path;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(body,encoding="utf-8")
def js(path,obj):write(path,json.dumps(obj,ensure_ascii=False,indent=2)+"\n")
def url(path,rev=BASE):return REPO+"/blob/"+rev+"/"+quote(str(path),safe="/")
def lnk(title,path,rev=BASE):return "["+str(title).replace("|","/")+"]("+url(path,rev)+")"
def tbl(head,rows):return A.table([head,*rows])
def fmt(n):return f"{n:,}".replace(","," ")
def norm(s):return " ".join(s.casefold().split())
def check(text,anchors):assert anchors and all(norm(a) in norm(text) for a in anchors),anchors
def cite(d,anchor=None):return "(Fast, u.å., "+lnk(d["title"],d["readable"] or d["original"])+(", textställe: "+str(anchor) if anchor else "")+")"
def ref_list(docs):
    return "\n".join("- Fast, L. (u.å.). "+lnk(d["title"],d["readable"] or d["original"])+". Källtext i Texts-n-Lyrics, WP01-revision "+BASE[:12]+", läst 2026-12-04." for d in docs)
def report(name,title,body,refs=""):
    write("reports/WP02/"+name+".md","# "+title+"\n\n**WP02 · 2026-12-04 · Redaktionell analys, ej författargodkänd · RefA HOLD**\n\n[Korpusgrund]("+url("analytics/wp01_integrity.json")+") · [WP02-index](README.md)\n\n"+body.strip()+"\n\n## References / Källor\n\n"+refs+"\n\n- Texts-n-Lyrics (2026). "+lnk("fryst korpusatlas","docs/data/atlas.json")+", WP01-revision "+BASE+", läst 2026-12-04.\n- Pius System Codex 5.0 (u.å.), Appendix O, s. 190–191 (projektets styrdokument; ingen publik käll-URL belagd).\n")
def metrics(rows):
    cs=Counter();forms=Counter();eligible=[];line_lengths=[];rhyme=pair_count=0;qs=bs=neg=0
    for d,info in rows:
        cs.update(info["words"]);forms.update([d.get("identity_routing",{}).get("form") or "unknown"])
        if info["mattr50"] is not None:eligible.append(info["mattr50"])
        line_lengths.extend(len(A.tokens(line)) for line in info["lines"] if A.tokens(line))
        rhyme+=info["suffix_match"];pair_count+=info["suffix_eligible"];qs+=info["question_marks"];bs+=info["exclamations"];neg+=info["negative_words"]
    n=sum(cs.values());lens=[d["tokens"] for d,_ in rows]
    return {"sources":len(rows),"atlas_tokens":sum(lens),"analysis_tokens":n,"analysis_types":len(cs),"hapax_types":sum(v==1 for v in cs.values()),"median_source_tokens":median(lens) if lens else None,
            "mattr50_median":round(median(eligible),3) if eligible else None,"mattr50_eligible":len(eligible),"median_words_per_nonempty_line":median(line_lengths) if line_lengths else None,
            "written_suffix_matches":rhyme,"eligible_suffix_pairs":pair_count,"written_suffix_match_rate":round(rhyme/pair_count,4) if pair_count else None,
            "question_marks":qs,"exclamations":bs,"negation_markers":neg,"questions_per_1000":round(1000*qs/n,2) if n else None,"forms":dict(forms),
            "top_non_stop_forms":[[w,v] for w,v in cs.most_common() if w not in A.STOP and len(w)>2][:20]}
def gtable(groups):
    return tbl(["Grupp","Källor","Atlasord","Median ord/källa","MATTR50 median","MATTR n","Ord/rad median","Ändelsepar %"],[[k,v["sources"],fmt(v["atlas_tokens"]),v["median_source_tokens"],v["mattr50_median"] if v["mattr50_median"] is not None else "—",v["mattr50_eligible"],v["median_words_per_nonempty_line"],round(100*v["written_suffix_match_rate"],1) if v["written_suffix_match_rate"] is not None else "—"] for k,v in groups.items()])
def anchored_block(d,r):
    return "**"+lnk(d["title"],d["readable"] or d["original"])+"** — "+r["interpretation"]+"\n\nBelägg: "+"; ".join("”"+x+"”" for x in r["evidence"])+".\n"
def main():
    atlas=read("docs/data/atlas.json");docs=atlas["documents"];by_path={d["original"]:d for d in docs}
    cfg=read("catalog/editorial_validation.json")["reviews"];extra=read("catalog/wp02_additional_readings.json")
    cov=read("analytics/deep_analysis_coverage.json");meta=read("docs/data/work_metadata.json");homes=read("docs/data/work_homes.json")["works"]
    idx=read("analytics/unique_text_index.json");quality=read("analytics/editorial_quality_audit.json");lock=read("harp/AUTHOR-LOCK-MANIFEST.json")
    assert set(cfg)==set(by_path) and len(docs)==242 and len(homes)==258
    assert quality["source_checked_interpretations"]==242 and quality["unreviewed"]==0
    assert extra["baseline"]==BASE
    locked=lock.get("files",lock.get("protected_files"))
    # Author Lock itself verifies protected Git blob hashes; this check verifies reading anchors.
    counts=Counter();theme_docs=defaultdict(list);pairs=Counter();source_rows=[];grouped=defaultdict(list);lang=defaultdict(list);genre=defaultdict(list)
    for d in docs:
        r=cfg[d["original"]];check(d["full_text"],r["evidence"]);info=D.source_details(d)
        cohort="new_close_reading" if r.get("wp02_batch") else "prior_reading_anchor_revalidated"
        counts[cohort]+=1;counts["canonical_anchors"]+=len(r["evidence"])
        themes=sorted(set(r["themes"]));pairs.update(combinations(themes,2))
        for t in themes:theme_docs[t].append(d["original"])
        key=d.get("publication_credit_id") or "unassigned";rt=d.get("identity_routing",{})
        grouped[key].append((d,info));lang[rt.get("language_base") or "undetermined"].append((d,info));genre[d["genre"]].append((d,info))
        source_rows.append({"source_id":d["id"],"path":d["original"],"title":d["title"],"analysis_page":cov["source_pages"][d["original"]],"cohort":cohort,"evidence":r["evidence"],"themes":r["themes"],"focus":r["focus"],"image":r["figure_or_image"],"interpretation":r["interpretation"],"artist_credit":key,"language_base":rt.get("language_base"),"form":rt.get("form"),"genre":d["genre"],"tokens":info["tokens"],"types":info["types"],"mattr50":info["mattr50"],"hapax":info["hapax"],"lines":info["line_count"],"median_line_words":info["median_line_words"],"questions":info["question_marks"],"exclamations":info["exclamations"],"repeated_line_count":len(info["repeated_lines"]),"suffix_matches":info["suffix_match"],"suffix_pairs":info["suffix_eligible"],"semantic_domains":info["semantic_domains"],"voice_markers":info["voice_markers"],"language_markers":info["language_markers"],"emotive_markers":info["emotive_markers"],"status":"source_checked_ai_interpretation","human_approved":False,"dimension_status":{"form_composition":"source_specific_reading_and_line_metrics","language_style":"markers_and_source_reading","rhetoric":"repetition_question_indicators_and_reading","voice_perspective":"pronoun_markers_and_reading","theme":"editorial_multi_label","motif_symbol":"editorial_image_and_domain_candidates","semantics":"lexicon_and_qualitative_focus","affect":"word_markers_not_emotional_diagnosis","ideas":"source_specific_interpretation","aesthetics_rhythm":"written_proxies_no_audio","intertextuality":"lexical_candidates_and_selected_source_anchors","chronology":"metadata_observations_not_verified_composition"}})
    assert counts["new_close_reading"]==125 and counts["prior_reading_anchor_revalidated"]==117 and counts["canonical_anchors"]==379
    segs={s["id"]:s for s in atlas["subworks"]}
    for r in extra["sections"]:
        check(segs[r["id"]]["full_text"],r["evidence"]);counts["supplementary_anchors"]+=len(r["evidence"])
    for r in extra["editorial_transcriptions"]+extra["versions"]:
        path=r.get("readable") or r["path"];check((ROOT/path).read_text(encoding="utf-8"),r["evidence"]);counts["supplementary_anchors"]+=len(r["evidence"])
    allrows=[(d,D.source_details(d)) for d in docs]
    stats={"all":metrics(allrows),"artists":{k:metrics(v) for k,v in sorted(grouped.items())},"language":{k:metrics(v) for k,v in sorted(lang.items())},"genres":{k:metrics(v) for k,v in sorted(genre.items())}}
    js("analytics/wp02_source_analysis.json",{"baseline":BASE,"counts":dict(counts),"sources":source_rows,"additional":extra})
    js("analytics/wp02_metrics.json",stats)
    theme_counts={t:len(v) for t,v in sorted(theme_docs.items(),key=lambda x:(-len(x[1]),x[0]))}
    js("analytics/wp02_theme_atlas.json",{"method":"Exact editorial tags; multi-label, unharmonized, not population prevalence.","document_frequency":theme_counts,"sources":dict(theme_docs),"cooccurrence":[{"tags":list(k),"sources":v} for k,v in pairs.most_common()]})
    hmeta={w["work_id"]:w for w in meta["works"]};hby_path={h["original"]:h for h in homes if h.get("original")}
    date_groups=defaultdict(list);ambiguous=[];no_dates=[]
    for w in meta["works"]:
        dates=sorted({x["date_iso"] for x in w.get("date_observations",[]) if x.get("date_iso")})
        yrs=sorted({x[:4] for x in dates})
        item={"work_id":w["work_id"],"title":w["title"],"source_path":w.get("source_path"),"dates":dates,"composition_date":w.get("composition_date")}
        if len(yrs)==1:date_groups[yrs[0]].append(item)
        elif yrs:ambiguous.append(item)
        else:no_dates.append(item)
    chronology={"app_year_cohorts":dict(sorted(date_groups.items())),"multiple_year_observations":ambiguous,"no_exact_app_date":no_dates,"verified_composition_date_count":sum(bool(w.get("composition_date")) for w in meta["works"])}
    js("analytics/wp02_chronology.json",chronology)
    # Publication discovery: existing local registry, no network/eligibility inference.
    pub=read("docs/data/publication_intelligence.json");publications=pub["publications"];tax=pub["taxonomy"]
    tagmap={
       "existence":{"Existens","Identitet","Självbild","Självreflektion","Liv","Frihet","Sårbarhet"},
       "time":{"Tid","Historia","Förändring","Minne","Framtid","Årstider"},
       "language":{"Språk","Kunskap","Ordlek","Metapoetik","Begreppsbildning","Osäkerhet","Mätbarhet"},
       "music":{"Musik","Dans","Soundclash","Battlelyrik","Scenpersona","Musikhistoria"},
       "daily_life":{"Vardag","Mat","Hantverk","Barn","Föräldraskap"},
       "conflict":{"Krig","Våld","Hämnd","Konflikt","Motstånd","Rasism"},
       "nature":{"Natur","Ekologi","Miljö","Kropp","Kosmos"},
       "relationships":{"Kärlek","Relationer","Begär","Tillit","Längtan","Vänskap","Ömsesidighet","Ensamhet"},
       "community":{"Gemenskap","Solidaritet","Kollektiv handling","Inkludering","Omsorg"},
       "power":{"Makt","Politik","Ojämlikhet","Rasism","Ekonomi","Konsumtion","Civilisationskritik","Medansvar"}}
    form_overrides={"originals/other/An aboundance of love.txt":["speculative_fiction"],"originals/other/Dukat för längtan.txt":["fiction","satire"],"originals/other/Etiqutour and the Empriciation Manifesto.txt":["essay","hybrid"],"originals/poetry/Pappa Panda Pilot.txt":["children","verse"],"originals/poetry/The Death of the Golden Tooth Fairy  -  The Dental Plague.txt":["verse","satire"],"originals/poetry/Bromsmedicinen som försvann.txt":["prose_poem","satire"],"originals/poetry/Hämden röda tråd.txt":["poetry","hybrid"]}
    workmatches=[];matched=0;candidate_pairs=0;declared_pairs=0
    for w in pub["works"]:
        mw=hmeta[w["work_id"]];p=mw.get("source_path");d=by_path.get(p);r=cfg.get(p,{})
        forms=list(w.get("form_suggestions",[]));reason="existing_registry_form"
        if d:
            f=d.get("identity_routing",{}).get("form")
            if f=="lyrics":forms=["song_lyric"];reason="author_routing_or_source_form"
            elif f=="poetry":forms=["poetry"];reason="author_routing_or_source_form"
            if p in form_overrides:forms=form_overrides[p];reason="source_reading_provisional"
        if w["source_status"]=="section_available":forms=["song_lyric"];reason="bounded_segment_not_independent_work"
        tags=set(w.get("theme_suggestions",[]))
        tags.update(k for k,v in tagmap.items() if v&set(r.get("themes",[])))
        candidate=P.suggestions({**w,"form_suggestions":forms,"theme_suggestions":sorted(tags)},publications,tax)
        # Exclude uncertified transcriptions and sections from manuscript suggestions even if genre fits.
        if w["source_status"]!="source_available":candidate=[]
        matched+=bool(candidate);candidate_pairs+=len(candidate);declared_pairs+=sum(c["profile_level"]=="declared_primary" for c in candidate)
        workmatches.append({"work_id":w["work_id"],"title":w["title"],"source_status":w["source_status"],"source_page":w["source_page"],"forms":forms,"form_basis":reason,"theme_signals":sorted(tags),"candidate_count":len(candidate),"candidates":candidate,"status":"HOLD","eligibility":"unverified; no live call, version or human approval","quality_rank":None})
    js("analytics/wp02_publication_matches.json",{"baseline":BASE,"registry":pub["summary"],"method":"Form and theme discovery only; no score or editorial quality ranking; no live verification.","works":workmatches,"matched_works":matched,"candidate_pairs":candidate_pairs,"declared_profile_pairs":declared_pairs,"ready":0})
    # R08 per-source rubric records what evidence is available, not invented acceptance scores.
    assess=[]
    for row in source_rows:
        d=by_path[row["path"]];r=cfg[row["path"]];m=hmeta[hby_path[row["path"]]["id"]]
        flags=[]
        if m.get("development_status"):flags.append("development_status:"+m["development_status"])
        if row["path"] in ("originals/lyrics/Lyrics till Wolverine dans.txt","originals/poetry/The Grace of it all.txt"):flags.append("possible_internal_work_boundary")
        if row["path"]=="originals/poetry/Pappa Panda Pilot.txt":flags.append("additional_source_byline_Pan_de_Mi_Mucho_review")
        if row["path"] in ("originals/poetry/Hämden röda tråd.txt","originals/poetry/Bakom orden intet nytt.txt","originals/other/Etiqutour and the Empriciation Manifesto.txt"):flags.append("distinguish_poetic_model_from_factual_claims")
        assess.append({"path":row["path"],"title":row["title"],"form":row["form"],"evidence":r["evidence"],"editorial_comment":r["interpretation"],"layers":{"0":"version_locked_readable_source","I":"form_candidate_not_VTP_certified","II":"source_specific_reading_plus_structure_indicators","III":"source_anchor_pass_external_reference_audit_pending","IV":"lexical_rhythm_indicators_no_audio_or_human_calibration","V":"HOLD_rights_author_version_and_destination_review"},"flags":flags,"tci":None,"dgm":None,"beast_seal":False})
    js("analytics/wp02_editorial_assessment.json",{"protocol":"The Writer and the Beast v2.0, Appendix L; local application; no calibrated TCI/DGM or Beast Seal","records":assess})
    # Additional analysis goes into derived wiki pages and the corresponding verkshem, idempotently.
    marker="<!-- WP02-ADDITIONAL -->"
    def append(path,body):
        p=ROOT/path
        if not p.exists():raise ValueError(path)
        v=p.read_text(encoding="utf-8").split(marker,1)[0].rstrip()
        p.write_text(v+"\n\n"+marker+"\n\n"+body.strip()+"\n",encoding="utf-8")
    def addtext(r):
        return "## WP02 – separat litterär närläsning\n\n**"+r["status"]+" · ej författargodkänd**\n\n"+r["interpretation"]+"\n\nTextankare: "+"; ".join("”"+x+"”" for x in r.get("evidence",[]))+"."
    for r in extra["sections"]:
        append(cov["section_pages"][r["id"]],addtext(r))
        hits=[h for h in homes if h["status"]=="section_available" and h["title"]==r["title"]]
        assert len(hits)==1,r["id"];append(hits[0]["page"],addtext(r))
    for r in extra["editorial_transcriptions"]:
        append(cov["editorial_pages"][r["path"]],addtext(r))
        hits=[h for h in homes if r["path"] in h.get("editorial_paths",[])]
        assert len(hits)==1,r["path"];append(hits[0]["page"],addtext(r))
    comp=next(h for h in homes if h["title"]=="[Pre-Sens]")
    append(comp["page"],"## WP02 – sammansatt litterär komposition\n\n"+extra["composite"]["interpretation"]+"\n\n[Källa: publik- och kompositionsregister]("+url("catalog/public_works.json")+")")
    bytitle={d["title"]:d for d in docs}
    def focus_titles(titles):
        ds=[bytitle[t] for t in titles];return "\n".join(anchored_block(d,cfg[d["original"]]) for d in ds),ref_list(ds)
    # Reports R01–R10, with quantitative data and explicit qualitative limitations.
    sm=atlas["summary"];allm=stats["all"]
    report("R01-Corpus-Analysis","R01 — Complete Corpus Analysis",
    "## Räkneenhet och validering\n\n"+tbl(["Mått","Resultat"],[["Kanoniska källor",len(docs)],["Fysiska originalfiler",sm["physical_original_files"]],["Läskopior (ej dubbelräknade)",sm["readable_copies"]],["Exkluderade versioner",sm["excluded_duplicate_or_version"]],["Ord i atlas",fmt(sm["word_tokens"])],["Distinkta ordformer i atlas",fmt(sm["distinct_wordforms"])],["Analysord efter fristående formrubriker",fmt(allm["analysis_tokens"])],["Analysordformer",fmt(allm["analysis_types"])],["Engångsformer",fmt(allm["hapax_types"])],["MATTR50 median",allm["mattr50_median"]],["MATTR50 giltiga texter",allm["mattr50_eligible"]],["Frågetecken per 1 000 analysord",allm["questions_per_1000"]],["Skrivna ändelsepar",str(allm["written_suffix_matches"])+" / "+str(allm["eligible_suffix_pairs"])]])+
    "\n## Mätning efter källfamilj\n\n"+gtable(stats["genres"])+"\n## Metod\n\nTokenisering: repoets Unicode-regex för bokstavsord, intern apostrof och bindestreck, casefold; separata formrubriker filtreras i den djupanalytiska serien. Atlasens totalsiffra och djupanalysens filterbaserade mått är inte samma nämnare. MATTR50 är glidande 50-ordsfönster, medianen över behöriga källor; kortare texter exkluderas. Hapax är ordformer, inte lemma. Radmått påverkas av export, och tre teckens likhet i slutord är inte fonetiskt rim. Ingen automatisk ljudanalys, syntaxparsning, säker morfemsegmentering eller MTLD införs utan validerat instrument. Samtliga individuella tolvdimensionella mått och sammanhang finns i [källanalysregistret](../../analytics/wp02_source_analysis.json) och [textindex](../../wiki/Texts-Index.md).\n\nDen utökade korpusen gör jämförelsen mellan musiklyrik och poesi möjlig utan att låtsas att arkivet är ett slumpmässigt eller komplett urval av författarskapet.\n\n## Vanliga icke-stoppord (analysserie)\n\n"+tbl(["Ordform","Förekomst"],allm["top_non_stop_forms"]),
    "- Texts-n-Lyrics (2026). "+lnk("Tokeniserare","tools/analyze_archive.py")+" och "+lnk("djupanalytiskt instrument","tools/deep_analyze.py")+", lästa 2026-12-04.")
    report("R02-Individual-Analysis","R02 — Individual Literary Analysis",
    "## Täckning\n\n242 kanoniska källor med individuell tolkning, 125 nya och 117 tidigare poster med förnyad maskinell ankarkontroll. Samtliga 379 kanoniska ankare återfinns i lästexten. Det innebär inte 117 nya oberoende helhetsnärläsningar eller en fullständig litteraturhistorisk verifiering.\n\n"+tbl(["Källtext","Lässtatus","Ankare","Tolkning"],[[lnk(r["title"],r["analysis_page"],PROPOSAL),r["cohort"],len(r["evidence"]),r["focus"]] for r in source_rows])+
    "\n## Övriga källobjekt (ej nya korpusposter)\n\n"+tbl(["Delverk","Källnära tolkning"],[[lnk(r["title"],cov["section_pages"][r["id"]],PROPOSAL),r["interpretation"]] for r in extra["sections"]])+
    "\n"+tbl(["Redaktionell text","Tolkning"],[[lnk(r["path"],r["path"]),r["interpretation"]] for r in extra["editorial_transcriptions"]])+
    "\n### [Pre-Sens]\n\n"+extra["composite"]["interpretation"]+"\n\nTvå titelposter utan fulltext kan inte närläsas. Ingen gissning görs. Varje kanonisk analys har tolv metodområden; vissa är indikatorer eller explicita kunskapsluckor, inte tolv fristående kvalitativa essäer.",
    "- Texts-n-Lyrics (2026). [Editorial validation](../../catalog/editorial_validation.json), [kompletterande läsningar](../../catalog/wp02_additional_readings.json), [källanalysregister](../../analytics/wp02_source_analysis.json).")
    texts,refs=focus_titles(["Gemener","Glitch","Kärlekens plasticitet - i en tid av åderl","Drift","Love Algebra","Bakom orden intet nytt","We are the Fungi","Dukat för längtan","Lyrical Bonde – Brand ny stil"])
    report("R03-Thematic-Atlas","R03 — Thematic and Semantic Atlas",
    "## Tematisk täckning och räckvidd\n\nDe redaktionella etiketterna beskriver läsningar, inte objektiva uttömmande temakategorier. "+str(len(theme_counts))+" olika exakta etiketter; flera kan förekomma i en text. Närliggande etiketter (t.ex. Kärlek/Relationer) har inte tyst slagits samman. De 30 vanligaste visas nedan; alla etiketter, källkopplingar och samförekomster finns i [maskinregistret](../../analytics/wp02_theme_atlas.json).\n\n"+tbl(["Etikett","Källtexter"],list(theme_counts.items())[:30])+
    "\n## Temafamiljer – kvalitativ syntes\n\nSpråklig skaparkraft, socialt erkännande, relationell frihet, kritik av förtryck och musikens kollektiva rum möts över genrerna. Metaforer om hantverk, kropp, ekologi och system fungerar som broar. En sådan bro är en tolkningshypotes, inte ett automatiskt ämnesmått.\n\n"+texts+
    "\n## Temasamförekomst\n\n"+tbl(["Etikett A","Etikett B","Gemensamma källor"],[[*k,v] for k,v in pairs.most_common(20)])+"\nSamförekomst är inte kausalitet eller betydelselikhet.",refs)
    report("R04-Stylistics-Linguistic-Identity","R04 — Authorial Stylistics & Linguistic Identity",
    "## Artistprofiler (effektiv kredit enligt WP01)\n\n"+gtable(stats["artists"])+"\n## Språkklass, preliminär\n\n"+gtable(stats["language"])+
    "\nArtistfördelning följer den uttryckliga författarregeln; den är inte ett bevis för framförande, upphov till varje enskild textrad eller en uttömmande språklig klassning. Särskilt små grupper (två Lyrical Bonde-källor och en The Hy The Man-källa) ger ingen säker statistisk populationsjämförelse.\n\n### Stilistiska observationsnivåer\n\nDaddy Ferma: musiklyrikens upprepade hooks, tilltal, kompetitiva persona, kroppslig närvaro och Patwa/engelsk kodväxling bör förstås i relation till textens funktion som möjlig scenhandling. Skriftens stavning är inte ett säkert mått på uttal, flow eller autenticitet. Linus Fast: återkommande begreppslek, språkligt formexperiment, satir, politisk poesi och metapoetik; det svenska språket är inte ett villkor för denna kredit. Lyrical Bonde: explicit hybridisering av svenska och dancehallens vokabulär, exemplifierad i Brand ny stil. Det finns stilistiska övergångar mellan personae; de ska inte göras till stela författartyper.\n\n"+focus_titles(["Lyrical Bonde – Brand ny stil","Love Algebra","Natten","Rund smak & Tvärs kast"])[0]+
    "\n**Begränsning:** tio ej tilldelade källor lämnas oavgjorda. Inga nya artistregler har införts i WP02. Se [artistkredit](../../wiki/Artist-Routing.md).",focus_titles(["Lyrical Bonde – Brand ny stil","Love Algebra","Natten","Rund smak & Tvärs kast"])[1])
    texts,refs=focus_titles(["Etiqutour and the Empriciation Manifesto","Kärlekens plasticitet - i en tid av åderl","Det bästa är  -  Blodigeln distanslöpning","Hantverket: Nervlåtning","Hrämndeologi","Ohm","Gemener","Bakom orden intet nytt","Love Algebra","Dukat för längtan","An aboundance of love"])
    report("R05-Philosophical-Universe","R05 — Philosophical and Conceptual Universe",
    "## Tolkningsram: relationell handlingsförmåga\n\nEn möjlig samlande tes i arkivets texter är att människans frihet inte endast är individuell frånvaro av hinder, utan en förmåga att skapa, läsa, omförhandla och bära relationer. Språket gör social verklighet synlig men kan samtidigt fixera och utesluta. Systembilderna (kätting, fråga, hantverk, marknad, algebra och kemisk förening) gör det abstrakta handgripligt. Begreppen är litterära och i vissa fall explicit författarutvecklade, inte etablerade vetenskapliga teorier.\n\n## Interna spänningar\n\n1. Suveränitet och ömsesidighet kontra kontroll och skrytsam persona.\n2. Systemkritik kontra fascination för mätning, matematik och tekniskt språk.\n3. Öppenhet i språk och betydelse kontra behov av skarpa normativa gränser.\n4. Kroppsligt och emotionellt erkännande kontra den distans som abstrakta begrepp kan skapa.\n\nDessa är analytiska motsättningar mellan textfunktioner och röster, inte en psykologisk diagnos av personen bakom dem.\n\n"+texts+"\n## Konceptregister\n\nManifestet använder en egen begreppsapparat; läs det som en självdefinierad normativ modell, inte som en extern faktakälla. För en begreppsutgåva behöver varje term särskiljas från sin senare tolkning, och författaren bekräfta definition och räckvidd.",refs)
    constRows=[]
    for yr,rs in sorted(date_groups.items()):
        canon=[by_path[r["source_path"]] for r in rs if r["source_path"] in by_path];cc=Counter(t for d in canon for t in set(cfg[d["original"]]["themes"]))
        constRows.append([yr,len(rs),len(canon),", ".join(t+" ("+str(n)+")" for t,n in cc.most_common(5)) or "—"])
    report("R06-Chronological-Development","R06 — Chronological Development of Authorship",
    "## Dateringsprincip\n\nInget kompositionsdatum skapas från filimport, modifieringsdatum, skärmbild eller publiceringsdatum. Följande tabell gäller **observerat appdatum per verkshem**, inte året då verket skrevs.\n\n"+tbl(["Observerat år","Verkshem","Kanoniska källor","Vanliga redaktionella etiketter i urvalet"],constRows)+
    "\nFlerårsfall: "+str(len(ambiguous))+". Utan exakt appdatum: "+str(len(no_dates))+". Belagda kompositionsdatum i strukturerad metadata: "+str(chronology["verified_composition_date_count"])+".\n\n## Daterade hållpunkter\n\n- BLÄCK: institutionens register anger 6–8 december 2024, tre evenemang och 227 besökare. Det belägger medverkan, inte exakt framförd version av varje del. Författaren bekräftar att Hrämndeologi utgick.\n- Vårätt, alternativ version: explicit dateringsrad 2025-05-09; datumets funktion oklar.\n- Önskar vitt och brett, alternativ version: daterad textbyline 2026-05-28 och separat AI-bildmarkering; detta är en källobservation.\n\n## Analytisk slutsats\n\nDet går att beskriva stilistiska och tematiska skillnader mellan arkivets dokumenterade grupper och observerade årgångar. Det går inte ännu att fastställa robusta tidiga/sena författarperioder eller en kausal utvecklingslinje. Det skulle kräva säkrare skapandedatum, kontroll av arkivets selektion och jämförelser inom samma genre. [Samtliga dateringsobservationer](../../analytics/wp02_chronology.json).",
    "- Texts-n-Lyrics (2026). "+lnk("WP01-metadata","docs/data/work_metadata.json")+", läst 2026-12-04.\n- Kulturhuset Stadsteatern (2024). [BLÄCK – arkivpost](https://arkiv.kulturhusetstadsteatern.se/khst_produktion/12320), tidigare registrerat i "+lnk("publikregistret","catalog/public_works.json")+". Ingen ny extern kontroll i WP02.\n- [Versionsläsningar](../../catalog/wp02_additional_readings.json).")
    texts,refs=focus_titles(["Travers -","She made it  -  A girl and a boy","The Death of the Golden Tooth Fairy  -  The Dental Plague","Bromsmedicinen som försvann","Lyrical Bonde – Brand ny stil","Gemener","Rund smak & Tvärs kast","Drift","Ashe: Hem"])
    report("R07-Intertextuality-Versions","R07 — Intertextuality, Motifs and Literary Networks",
    "## Intertextuell skala\n\nSkilj explicit hänvisning eller hommage från motivlikhet, genretradition och ordöverlapp. De nedan utvalda exemplen är källankrade läsningar, inte oberoende verifierade påverkanstraditioner. Travers namnger Pendelparanoia; She made it för in konst och moralfilosofi; Golden Tooth Fairy anger en Hameln-omskrivning; Bromsmedicinen skapar en kulturreferentiell scen.\n\n"+texts+
    "\n## Versionsjämförelse – alla tio exkluderade filer\n\n"+tbl(["Källversion","Kanonisk förlaga","Registrerad likhet","Kvalitativ skillnad"],[[lnk(r["title"],r["path"]),lnk(Path(r["parent"]).name,r["parent"]),r["similarity"],r["interpretation"]] for r in extra["versions"]])+
    "\nLikhet är befintligt versionsindexmått, inte litterär likvärdighet. Den låga likheten för Golden Tooth Fairy v2 föranleder proveniensgranskning och får inte tyst skriva över v1.\n\n## Vidare gränsgranskning\n\nLyrics till Wolverine dans och The Grace of it all innehåller möjliga interna verkgränser. De flaggas för fortsatt författarvalidering, utan ändring av källtext, artistregel eller korpusantal. Samlingsblockens 11 närläsningar finns i R02. Befintliga TF–IDF-länkar på textsidorna är endast lexikala kandidater.",refs+"\n- [Vers- och versionsregister](../../catalog/wp02_additional_readings.json).")
    texts,refs=focus_titles(["Natten","Gemener","Drift","Ohm","Ashe: Hem","Dukat för längtan","Rund smak & Tvärs kast","Lyrical Bonde – Brand ny stil","Glitch","Hämden röda tråd","The Grace of it all","Pappa Panda Pilot","Etiqutour and the Empriciation Manifesto"])
    report("R08-Editorial-Assessment","R08 — Literary Quality & Editorial Assessment",
    "## Protocol application\n\nThe Writer and the Beast v2.0: Layer Zero (källidentitet), I (form/funktion), II (struktur), III (referens), IV (stil/affekt), V (deployment). För samtliga kanoniska källor finns ett redaktionellt granskningsobjekt i [R08-register](../../analytics/wp02_editorial_assessment.json). Form- och strukturindikatorer kombineras med närläsning, men VTP, TCI, DGM, mänsklig läsarvalidering och Beast Seal är inte certifierade. Inga påhittade kvalitetsbetyg.\n\n## Kvaliteter och utvecklingsbehov\n\n- Formmässig precision: Natten har seriell regel och tydliga variationer; Gemener sammanför metapoetik och cirkulerande socialt språk.\n- Dramaturgisk potential: Drift, Ohm och Ashe: Hem erbjuder starka konkreta bilder och tydliga övergångar; helheten bedöms separat från det faktiskt framförda.\n- Genreöverskridande: Dukat för längtan använder personifikation och konsultspråk; Brand ny stil för samman två geografiskt och historiskt skilda referensvärldar.\n- Abstraktionsrisk: konceptuella verk kan behöva skarpare åtskillnad mellan metaforisk modell, argument och verifierbara sakpåståenden. En text ska inte normaliseras bort från sin avsiktliga genre.\n- Gränser och krediter: de två nämnda möjliga samlingsverken och Pappa Panda Pilots byline är kontrollärenden, inte författarbeslut.\n\n## Textnära exempel\n\n"+texts+
    "\n## Deployment\n\nAlla verk HOLD för inskickning eller extern publiceringscertifiering. Tidigare publicering i öppet repository, externa rättigheter, version, genrematchning, eventuella innehållsvillkor och författarens val måste granskas individuellt. Denna rapport är inte ett omdöme om författarens person eller kliniska tillstånd.",
    refs+"\n- Fast, L. (u.å.). The Writer and the Beast – A Pius Editorial Protocol, v2.0, Layer Zero–V (projektets uppladdade styrdokument; läst 2026-12-04; ingen publik käll-URL belagd).")
    top=sorted(workmatches,key=lambda r:-r["candidate_count"])[:20]
    report("R09-Publication-Matching","R09 — Publication Potential & Matching",
    "## Lokal matchning, inte live-clearance\n\n"+tbl(["Mått","Resultat"],[["Publikationer",len(publications)],["Deklarerade primärprofiler",pub["summary"]["declared_profiles"]],["Registrerade rutter",pub["summary"]["routes"]],["Verifierat öppna calls",pub["summary"]["live_calls"]],["Verkshem screenade",len(workmatches)],["Källverk med formkandidater",matched],["Kandidatpar",candidate_pairs],["Par med deklarerad primärprofil",declared_pairs],["READY",0]])+
    "\nKandidater hämtas ur det lokala registret, med exakt form/överordnad form och tematiska signaler. Sju källnära provisoriska formförslag prövas; de ersätter inte användarens genretagg eller WP01-metadata. Redaktionella transkriptioner och preliminära delverk får inga självständiga inskickningsförslag. Ingen kandidat har kvalitetsrang, sannolikhet för acceptans eller aktuell behörighetscertifiering.\n\n## Exempel på upptäcktslistor\n\n"+tbl(["Text","Antal kandidatkanaler","Exempel (högst tre; inte rekommendationsranking)"],[[r["title"],r["candidate_count"],", ".join(c["name"] for c in r["candidates"][:3]) or "—"] for r in top])+
    "\n## Kanalstrategi\n\nSvensk och engelsk poesi: undersök språk, form och tidigare publicering. Lyrics: musikaliska kanaler, scen och spoken-word endast där faktiska villkor accepterar denna form; tillskriv inte en poetisk tidskrift en lyric-rutt. Manifest och spekulativ prosa: separata genrer, olika längd- och innehållsvillkor. [Pre-Sens] kräver särskild dramaturgisk/utgivningsmässig versionsgranskning.\n\n## Återstående HARP-grind\n\nPrimärkälla för aktuell rutt, deadline, arvode/avgift, rättigheter, tidigare publicering, språk, längd, samtidiga inskick, AI-policy, målgrupp och faktisk utgiven textpalett behöver kontrolleras. Ingen ny extern call-verifiering eller systematisk läsning av tre till fem publicerade exempel per kanal har gjorts. [Full kandidatmatris](../../analytics/wp02_publication_matches.json).",
    "- Texts-n-Lyrics (2026). "+lnk("Publication Intelligence, registry","publication-library/registry/registry.json")+" och "+lnk("taxonomi","publication-library/taxonomy/literary-taxonomy.json")+", lokalt underlag läst 2026-12-04.")
    texts,refs=focus_titles(["Drift","Ohm","Ashe: Hem","Gemener","Bakom orden intet nytt","Love Algebra","Lyrical Bonde – Brand ny stil","Dukat för längtan","Kärlekens plasticitet - i en tid av åderl","Etiqutour and the Empriciation Manifesto","An aboundance of love"])
    report("R10-Complete-Authorial-Profile","R10 — The Complete Authorial Profile",
    "## Syntetisk huvudtes\n\nArkivets mest karakteristiska gemensamma drag kan beskrivas som **språk som aktivt relations- och samhällsformande material**. Texterna arbetar med betydelse på flera skalor: ordet, kroppen, relationen, kollektivet, historien och systemet. Denna syntes är en källnära läsning av arkivet, inte ett påstående om en enhetlig personlig filosofi i varje text.\n\n### Fem bärande uttryckssätt\n\n1. **Rytmisk agens:** musiklyrikens röst gör närvaro, konkurrens och gemenskap till handling.\n2. **Metapoetisk formlek:** språket vänds mot sig självt genom rim, homonymer, ljud och begreppsliga överföringar.\n3. **Systemkritisk konkretisering:** makt, ansvar och våld blir kätting, konsultuppdrag, gräns, verkstad eller marknadsmetafor.\n4. **Relationell etik:** kärlek, tillit, samvaro och frihet prövas både som sårbarhet och som möjlighet till erkännande.\n5. **Konceptuellt och spekulativt skrivande:** egna modeller, fiktiva apparater och överföringar mellan domäner används för att ompröva vardagens premisser.\n\n### En heterogen, inte homogen, författarprofil\n\nArtistpersonae och textgenrer fungerar som olika handlingsrum. Den skrytsamma MC-rösten, den satiriska diktjagen och den normativa manifestförfattaren behöver inte sägas uttrycka samma anspråk. I spänningen mellan självets suveränitet och ömsesidighet, kontroll och öppenhet, ligger en viktig läsmöjlighet. Musikens kollektiva dimension kan återfinnas i poesins gemenskapsbilder men ska inte reduceras till samma uttryck.\n\n## Bärande belägg\n\n"+texts+
    "\n## Utvecklingsstrategi\n\nBevara en tydlig uppdelning mellan konstnärliga personae, genre och verkstatus. Utveckla scenkompositionen som helhet, metapoetiska och relationella dikter som egna urvalsportföljer, samt längre fiktion och manifest inom separata produktionshem. Förtydliga källkritik i sakargumenterande avsnitt utan att ta bort poetisk lek. Prioritera källsäkrade skrivdatum före periodisering. Dokumentera verkgränser, uttryckliga citat och versioner före extern utgivning.\n\n## Slutsats\n\nWP02 ger ett heltäckande första analytiskt lager över den faktiskt tillgängliga kanoniska korpusen, inte en slutgiltig värdering av ett fullständigt livsverk. 242 individuella källanalyser, 11 delverksläsningar, två transkriptionsläsningar, tio versionsläsningar och en sammansatt kompositionsläsning är olika evidensnivåer. Två texter utan fulltext förblir obeskrivna. Före extern publicering krävs mänsklig litterär och rättslig kontroll, giltiga dateringar där relevanta, och RefA.",refs)
    summary={"schema_version":"1.0","baseline":BASE,"status":"analytical_proposal_author_lock_hold","canonical_sources":len(docs),"work_homes":len(homes),"new_readings":counts["new_close_reading"],"prior_readings_anchor_revalidated":counts["prior_reading_anchor_revalidated"],"canonical_anchor_count":counts["canonical_anchors"],"supplementary_anchor_count":counts["supplementary_anchors"],"versions_read":len(extra["versions"]),"segment_readings":len(extra["sections"]),"editorial_readings":len(extra["editorial_transcriptions"]),"composite_readings":1,"missing_fulltext":sum(h["status"]=="awaiting_original" for h in homes),"author_approved":0,"word_tokens":sm["word_tokens"],"distinct_wordforms":sm["distinct_wordforms"],"themes":len(theme_counts),"artist_counts":{k:v["sources"] for k,v in stats["artists"].items()},"observed_date_cohorts":{k:len(v) for k,v in date_groups.items()},"without_exact_app_date":len(no_dates),"publication_registry":pub["summary"],"matched_work_count":matched,"candidate_pairs":candidate_pairs,"publication_ready":0,"report_count":10,"refa":"HOLD","limitations":["Prior 117 readings revalidated at source anchor level, not newly independently reread.","Qualitative interpretations are AI-generated and not author-approved; twelve dimensions contain proxies and explicit unknowns.","No audio analysis, calibrated TCI/DGM, verified composition chronology or complete live publication audit.","Two missing fulltexts and two editorial transcriptions lacking verified original sources.","External publication and main merge remain held."]}
    js("analytics/wp02_summary.json",summary);js("docs/data/wp02_summary.json",summary)
    report_names=["R01-Corpus-Analysis","R02-Individual-Analysis","R03-Thematic-Atlas","R04-Stylistics-Linguistic-Identity","R05-Philosophical-Universe","R06-Chronological-Development","R07-Intertextuality-Versions","R08-Editorial-Assessment","R09-Publication-Matching","R10-Complete-Authorial-Profile"]
    index="# WP02 — Complete Literary Analysis & Authorial Intelligence\n\n**Analysförslag; Author Lock och RefA HOLD.**\n\n"+tbl(["Kontroll","Resultat"],[[k,json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v] for k,v in summary.items() if k not in ("limitations","publication_registry")])+"\n## R01–R10\n\n"+"\n".join("- ["+n+"]("+n+".md)" for n in report_names)+"\n\n## Avgränsningar\n\n"+"\n".join("- "+x for x in summary["limitations"])+"\n\n[Maskinellt kontrollkvitto](../../analytics/wp02_summary.json) · [Källanalysregister](../../analytics/wp02_source_analysis.json) · [Temaatlas](../../analytics/wp02_theme_atlas.json) · [Publiceringsmatris](../../analytics/wp02_publication_matches.json).\n"
    write("reports/WP02/README.md",index)
    for p in ["README.md","wiki/Home.md"]:
        f=ROOT/p;t=f.read_text(encoding="utf-8")
        line="- [WP02 – författarskapsanalys och tio rapporter]("+url("reports/WP02/README.md",PROPOSAL)+")"
        if line not in t:
            first,sep,rest=t.partition("\n");write(p,first+"\n\n"+line+"\n"+rest)
    # Recheck source provenance and generated objects with explicit receipts.
    assert len(source_rows)==242 and len(workmatches)==258 and len(assess)==242
    assert all(r["status"]=="HOLD" for r in workmatches)
    assert all((REPORT/(n+".md")).exists() for n in report_names)
    print(json.dumps({"result":"PASS",**summary},ensure_ascii=False))
if __name__=="__main__":main()
