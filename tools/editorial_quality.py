#!/usr/bin/env python3
"""Editorial QA: source-anchored reviews, conservative artist attribution, bounded units."""
from __future__ import annotations
import json
import re
from pathlib import Path
from collections import defaultdict

ROOT=Path(__file__).resolve().parents[1]
CONFIG=ROOT/"catalog"/"editorial_validation.json"

def configuration():
    return json.loads(CONFIG.read_text(encoding="utf-8"))

def _normalized(s):
    return " ".join(s.casefold().split())

def reviewed_note(original, text):
    item=configuration()["reviews"].get(original)
    if not item:
        return None
    missing=[a for a in item["evidence"] if _normalized(a) not in _normalized(text)]
    if missing:
        raise ValueError(f"Stale editorial anchors for {original}: {missing}")
    return {
        "status":"source_checked_ai_interpretation",
        "human_approved":False,
        "reviewed_against":"canonical_readable_fulltext",
        "source_evidence":item["evidence"],
        "note":item["interpretation"],
        "themes":item["themes"],
        "focus":item["focus"],
        "figure_or_image":item.get("figure_or_image",""),
    }

def classify_identity(original, title, text):
    """Strictly distinguish performer credits from mentions, and attribution from authorship."""
    head="\n".join(line.strip() for line in text.splitlines() if line.strip())[:550]
    originalname=Path(original).name.casefold()
    lower_title=title.casefold()
    evidence=[]
    rules={
      "daddy-ferma":{
        "title":r"(?:^|\b)(?:daddy\s*ferma|ferma\s*dj)\b",
        "byline":r"(?:^|\n)\s*(?:original\s+)?daddy\s*ferma\s*(?:[-–:]|dubplate|a\s+di\b)",
        "name":r"\b(?:daddy\s*ferma|ferma)\b",
      },
      "lyrical-bonde":{
        "title":r"\blyrical\s*bonde\b",
        "byline":r"(?:^|\n)\s*lyrical\s*bonde\s*[-–:]",
        "name":r"\blyrical\s*bonde\b",
      },
      "hy-the-man":{
        "title":r"\bthe\s+hy\s+the\s+man\b",
        "byline":r"(?:^|\n)\s*the\s+hy\s+the\s+man\s*[-–:]",
        "name":r"\bthe\s+hy\s+the\s+man\b",
      },
      "trubadur-o":{
        "title":r"\btrubadur(?:en)?\s+o\b",
        "byline":r"(?:^|\n)\s*trubadur\s+o\b",
        "name":r"\btrubadur(?:en)?\s+o\b",
      },
    }
    for artist,forms in rules.items():
        name_title=bool(re.search(forms["title"],lower_title,re.I))
        credit=bool(re.search(forms["byline"],head,re.I))
        if artist=="daddy-ferma" and originalname.startswith("ferma dj"):name_title=True
        if artist=="lyrical-bonde" and originalname.startswith("lyrical bonde"):name_title=True
        mention=bool(re.search(forms["name"],text,re.I))
        if name_title:
            evidence.append({"artist":artist,"status":"title_or_collection_credit",
                "confidence":"high","count_in_artist_profile":True,
                "basis":"original_filename_or_document_title"})
        elif credit:
            evidence.append({"artist":artist,"status":"source_header_or_persona_declaration",
                "confidence":"medium","count_in_artist_profile":True,
                "basis":"header_within_first_550_characters"})
        elif mention:
            evidence.append({"artist":artist,"status":"body_mention_only",
                "confidence":"low","count_in_artist_profile":False,
                "basis":"name_occurs_in_text_but_is_not_a_credible_byline"})
    active=sorted({x["artist"] for x in evidence if x["count_in_artist_profile"]})
    tentative=sorted({x["artist"] for x in evidence if not x["count_in_artist_profile"]})
    return {"performer_ids":active, "tentative_performer_ids":tentative,
            "attribution_evidence":evidence,
            "archival_author":"linus-fast",
            "author_verification":"not_independently_verified"}

def extract_units(original, text):
    config=configuration()["segment_rules"].get(original)
    if not config:return [],{"rule_applied":False,"status":"no_explicit_work_boundary_rule"}
    found=[]
    for rule in config["markers"]:
        m=re.search(rule["start_regex"],text)
        if not m:raise ValueError(f"Lost source heading: {original} :: {rule['title']}")
        found.append((m.start(),rule))
    found.sort(key=lambda x:x[0])
    if len(set(pos for pos,_ in found))!=len(found):raise ValueError("Overlapping identical boundaries "+original)
    result=[]
    for i,(start,rule) in enumerate(found):
        end=found[i+1][0] if i+1<len(found) else len(text)
        if end<=start:raise ValueError("Empty segment "+rule["title"])
        content=text[start:end].strip()
        length=len(re.findall(r"[^\W\d_]+",content,re.UNICODE))
        if length<10:raise ValueError("Too short segment "+rule["title"])
        res={k:v for k,v in rule.items() if k!="start_regex"}
        res.update({"text":content,"start":start,"end":end,
            "segment_status":"provisional_source_bounded",
            "independent_work_verified":False,
            "parent_original":original})
        result.append(res)
    prefix=text[:found[0][0]].strip()
    metadata={"rule_applied":True,"status":"partially_source_bounded",
      "description":config.get("description",""),
      "unsegmented_prefix_characters":len(prefix),
      "unsegmented_prefix_sample":prefix[:160],
      "boundaries":len(result),
      "interior_unsegmented_characters":0,
      "note":config.get("prelude_note","")}
    return result,metadata

def validate_overlap(segment, source_text):
    if not segment.get("related_source"):return None
    original=ROOT/segment["related_source"]
    if not original.exists():raise ValueError("Related original absent "+segment["related_source"])
    # The source isn't required to be verbatim identical; that would be incorrect for revisions.
    # Shared 4-grams indicate reused lines, with conservative minimum number of shared phrases.
    def grams(t,n=4):
        words=re.findall(r"[^\W\d_]+",t.casefold(),re.UNICODE)
        return {" ".join(words[i:i+n]) for i in range(len(words)-n+1)}
    # Other source may be binary; locate the readable file using the archive mapping.
    ref=ROOT/"readable"/Path(*Path(segment["related_source"]).parts[1:])
    ref=Path(str(ref)+".txt")
    if not ref.exists():return {"evidence":"related_source_exists","overlap_not_measured":True}
    shared=grams(segment["text"]) & grams(ref.read_text(encoding="utf-8-sig"))
    if len(shared)<6:raise ValueError("Unsubstantiated overlap "+segment["title"])
    return {"related_original":segment["related_source"],"relationship":segment["relationship"],
            "shared_distinct_four_grams":len(shared),"status":"overlap_confirmed_not_identical_work"}
