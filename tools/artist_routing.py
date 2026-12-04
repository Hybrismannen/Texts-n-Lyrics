#!/usr/bin/env python3
"""Author-directed genre/language attribution; source credits retained independently."""
import json,re,unicodedata
from pathlib import Path
from collections import Counter
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[1]
def norm(s):
    return re.sub("[^a-z0-9]+","", "".join(c for c in unicodedata.normalize("NFKD",s.casefold()) if not unicodedata.combining(c)))
@lru_cache(maxsize=1)
def inputs():
    intake=ROOT/"catalog/fulltext_intake_2026-12-04.json"
    recs=json.loads(intake.read_text(encoding="utf-8"))["records"] if intake.exists() else []
    shots=json.loads((ROOT/"catalog/apple_notes_screenshots.json").read_text(encoding="utf-8"))["entries"]
    tags={}
    for x in shots:
        tags.setdefault(norm(x.get("work_home_title",x["title"])),set()).update(t.casefold() for t in x.get("visible_tags",[]))
    return {x["path"]:x for x in recs},tags
SV=set("och att som är inte jag den ett för det på med vi han hon du dig mig min mitt mina din dina dinna var vad hur när här där till från av om över under skulle vill kan ska har hade heter vara sig oss er de dem dom vår vårt våra mycket alla ingen inget också bara aldrig alltid".split())
EN=set("the and that is are was were have has had with from which where they their there you your would could should this these those what when how who him her she he we our me my mine not never will can been being but because into unto upon all some every each without about against".split())
# Distinctive spellings rather than treating every 'mi', 'di', 'dem', 'pon' as proof.
PAT=set("yuh yuhr nuh seh cyaan cyaa cyah cah caw gwaan likkle inna haffi waan waah wah mek tek fiwi unu uno gyal bwoy bway bwy deh yah weh riddim riddm neva nuff yahso demself ting tingz sumting nuttin bunx dunno juss ahlie wuk wahgwaan".split())
AMB=set("mi di fi dem dat pon wid nah dun seh".split())
LYRIC_FAMILIES={"lyrics","recording","songs","dubplates","grime","lyrical-bonde","misc"}
def route(original,title,text,source_attribution,segment=False):
    recs,shot_tags=inputs()
    rec=recs.get(original,{})
    target=rec.get("work_home_title",title)
    observed=set(re.findall(r"(?<!\w)#(?:lyrics?|poesi|poetry)\b",text.casefold()))
    inherited=shot_tags.get(norm(target),set()) & {"#lyrics","#lyric","#poesi","#poetry"}
    tags=observed or inherited
    lyric=bool(tags & {"#lyrics","#lyric"});poetry=bool(tags & {"#poesi","#poetry"})
    source_group=original.split("/")[1]
    direct=list(source_attribution.get("performer_ids",[]))
    genre_basis="source_text_tag" if observed else "matched_screenshot_tag" if inherited else "archive_family_or_structure"
    if lyric and poetry:form="conflicting_tags"
    elif lyric:form="lyrics"
    elif poetry:form="poetry"
    elif source_group in LYRIC_FAMILIES or re.search(r"(?im)^\s*(chorus|refräng|verse\s*\d+|vers\s*\d+)\s*[:\-]?",text):form="lyrics"
    elif source_group in {"poetry","chat-poetry"}:form="poetry"
    else:form="other_or_unknown"
    body=re.sub(r"(?m)^\s*#.*$","",text.casefold())
    counts=Counter(re.findall(r"[^\W\d_]+",body,re.UNICODE))
    sv=sum(counts[w] for w in SV);en=sum(counts[w] for w in EN)
    distinctive={w:counts[w] for w in PAT if counts[w]}
    ambiguous={w:counts[w] for w in AMB if counts[w] and w not in PAT}
    strong=sum(distinctive.values());weak=sum(ambiguous.values())
    pat=strong>0 or len(ambiguous)>=2 and weak>=3 and en>=sv
    pat_hits=strong+(weak if pat else 0)
    substantial=pat and (len(distinctive)>=3 and pat_hits>=5 or len(distinctive)>=2 and pat_hits>=10)
    if sv>=3 and sv>=1.8*max(1,en):base="sv"
    elif en>=3 and en>=1.8*max(1,sv):base="en"
    elif substantial and sv<=1:base="patwa_or_en"
    else:base="mixed_or_undetermined"
    credit=None;rule=None;flags=[]
    if form=="lyrics" and pat and base in {"en","patwa_or_en"}:
        credit="daddy-ferma";rule="DF-PAT-LYR" if substantial else "DF-EN-PAT-LYR"
    elif form=="lyrics" and lyric and pat and base=="sv" and not substantial:
        credit="lyrical-bonde";rule="LB-SV-PAT-LYR"
    elif form=="poetry" and poetry and not substantial:
        credit="linus-fast";rule="LF-POESI-PAT"
    elif form=="poetry" and not pat and not direct:
        credit="linus-fast";rule="existing_literary_scope"
    elif form=="other_or_unknown" and not direct:
        credit="linus-fast" if source_group=="other" and not pat else None
        rule="existing_literary_scope" if credit else None
    # Source-anchored adjudications can resolve lexical false positives/negatives without altering source.
    review_file=ROOT/"catalog/artist-routing-adjudications.json"
    adjudication=json.loads(review_file.read_text(encoding="utf-8")) if review_file.exists() else {}
    manual=adjudication.get("segment_decisions",{}).get(original+"#"+title) if segment else adjudication.get("source_decisions",{}).get(original)
    if manual:
        folded=" ".join(text.casefold().split())
        if any(" ".join(anchor.casefold().split()) not in folded for anchor in manual["anchors"]):raise ValueError("Stale artist-routing anchor: "+original+" / "+title)
        credit=manual["credit"];rule=manual["rule"];form=manual["form"];base=manual["language"]
        if rule.startswith(("DF-","LB-")):pat=True;substantial=rule=="DF-PAT-LYR"
        elif rule=="LF-POESI-PAT":substantial=False
    if form=="conflicting_tags":flags.append("conflicting_genre_tags")
    if observed and inherited and observed!=inherited:flags.append("source_vs_screenshot_tag_difference")
    if credit and direct and set(direct)!={credit}:flags.append("author_rule_vs_historical_source_credit")
    if not credit and len(direct)==1 and form!="conflicting_tags":
        credit=direct[0];rule="explicit_source_credit"
    if not credit:flags.append("manual_attribution_required")
    if pat and base=="mixed_or_undetermined":flags.append("mixed_language_requires_review")
    if form=="lyrics" and base=="sv" and pat and not lyric:flags.append("swedish_lyric_tag_not_verified")
    # Keep one effective credit, and keep historical/source evidence without promoting mentions.
    evidence=[]
    for e in source_attribution["attribution_evidence"]:
        if not e["count_in_artist_profile"]:evidence.append(dict(e))
    if credit and credit!="linus-fast":
        evidence.append({"artist":credit,"status":"author_rule_applied" if rule.startswith(("DF-","LB-")) else "effective_source_credit","confidence":"provisional" if rule.startswith(("DF-","LB-")) else "source_credit","count_in_artist_profile":True,"basis":rule})
    # One row per artist/status, tentative counts must only count names once per document.
    seen=set();dedup=[]
    for e in evidence:
        k=(e["artist"],e["count_in_artist_profile"])
        if k not in seen:seen.add(k);dedup.append(e)
    tentative=sorted({e["artist"] for e in dedup if not e["count_in_artist_profile"]})
    return dict(source_attribution,performer_ids=[credit] if credit and credit!="linus-fast" else [],tentative_performer_ids=tentative,attribution_evidence=dedup,
      source_credit_ids=direct,historical_attribution_evidence=source_attribution["attribution_evidence"],publication_credit_id=credit,literary_voice="linus-fast" if credit=="linus-fast" else None,
      identity_routing={"rule":rule,"form":form,"form_basis":genre_basis,"tags":sorted(tags),"source_tags":sorted(observed),"screenshot_tags":sorted(inherited),"language_base":base,"patwa_present":pat,"patwa_substantial":substantial,"sv_marker_count":sv,"en_marker_count":en,"patwa_distinctive":distinctive,"patwa_ambiguous":ambiguous,"flags":flags,"manual_review":manual,"status":"review_required" if flags else "source_checked_author_rule" if manual else "author_rule_routed" if rule and rule.startswith(("DF-","LB-","LF-")) else "provisional_source_routed"})
