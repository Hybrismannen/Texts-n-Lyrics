#!/usr/bin/env python3
"""Identify text-version/reuse candidates; never merge canonical text sources."""
import csv, json, re
from itertools import combinations
from pathlib import Path
from repo_ref import REF, BLOB_BASE, TREE_BASE, RAW_BASE
from urllib.parse import quote

ROOT=Path(__file__).resolve().parents[1]
BASE="https://github.com/Hybrismannen/Texts-n-Lyrics/blob/"+REF+"/"
def tok(s):
    return re.findall(r"[^\W\d_]+",s.casefold(),re.U)
def ngrams(s,n=5):
    # Identical refrains within one document count only once.
    lines=list(dict.fromkeys(l.strip().casefold() for l in s.splitlines() if l.strip()))
    w=tok("\n".join(lines))
    return {tuple(w[i:i+n]) for i in range(len(w)-n+1)}
def link(label,p):
    return "["+str(label).replace("|","/")+"]("+BASE+quote(p,safe="/")+")"
def table(head,rows):
    fmt=lambda seq:"| "+" | ".join(str(x).replace("|","/") for x in seq)+" |"
    return "\n".join([fmt(head),fmt(["---"]*len(head)),*[fmt(x) for x in rows]])+"\n"
def main():
    atlas=json.loads((ROOT/"docs/data/atlas.json").read_text(encoding="utf-8"))
    pages=json.loads((ROOT/"analytics/deep_analysis_coverage.json").read_text(encoding="utf-8"))["source_pages"]
    docs=atlas["documents"]
    groups={d["original"]:ngrams(d["full_text"]) for d in docs}
    result=[]
    for a,b in combinations(docs,2):
        one,two=groups[a["original"]],groups[b["original"]]
        common=len(one&two)
        if common<20:continue
        coverage=common/max(1,min(len(one),len(two)))
        if coverage<.22:continue
        jaccard=common/max(1,len(one|two))
        x={"first":a["original"],"second":b["original"],
            "title_first":a["title"],"title_second":b["title"],
            "wiki_first":pages[a["original"]],"wiki_second":pages[b["original"]],
            "shared_distinct_5grams":common,"shorter_text_coverage":round(coverage,4),
            "jaccard":round(jaccard,4),
            "interpretation":"candidate_for_editorial_version_or_reuse_review",
            "canonical_count_changed":False}
        result.append(x)
    result.sort(key=lambda d:(-d["shorter_text_coverage"],-d["shared_distinct_5grams"]))
    data={"schema":"1.0","canonical_sources":len(docs),"pairs":result,
          "method":"five-token shingle intersection, min 20 shared, min 22% coverage of shorter source, exact repeated lines counted once",
          "warning":"Text overlap does not establish one unique literary composition; no original is removed or double-counted."}
    out=ROOT/"analytics"
    (out/"version_candidates.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with (out/"version_candidates.csv").open("w",encoding="utf-8",newline="") as fp:
        w=csv.writer(fp)
        w.writerow(["source_a","source_b","5grams_common","shorter_source_coverage","jaccard","status"])
        for c in result:w.writerow([c["first"],c["second"],c["shared_distinct_5grams"],c["shorter_text_coverage"],c["jaccard"],c["interpretation"]])
    markdown="# Versioner och återbruk – kandidatregister\n\n"
    markdown+="**Ingen automatisk sammanslagning görs.** Överlapp kan bero på refräng, textvariant, dubplate-omskrivning eller flera olika verk som delar en musikalisk idé.\n\n"
    markdown+=f"{len(docs)} kanoniska källtexter jämförda; {len(result)} textpar passerar screeningtröskeln. Korpusens antal unika källtexter förblir oförändrat.\n\n"
    markdown+=table(["Text A","Text B","5-gram","Överlapp i kortare","Jaccard"],[
        [link(c["title_first"],c["wiki_first"]),link(c["title_second"],c["wiki_second"]),
         c["shared_distinct_5grams"],f'{100*c["shorter_text_coverage"]:.1f} %',f'{100*c["jaccard"]:.1f} %'] for c in result])
    markdown+="\n**Tolkning:** dessa är kandidater för mänsklig jämförelse av verser, strukturer, titlar och versionsdatum, inte fastställda verkfamiljer. [CSV]("+BASE+"analytics/version_candidates.csv) och [JSON]("+BASE+"analytics/version_candidates.json).\n"
    (ROOT/"wiki/Version-Candidates.md").write_text(markdown,encoding="utf-8")
    print(json.dumps({"canonical_sources":len(docs),"candidate_pairs":len(result),"top_pairs":[[r["title_first"],r["title_second"],r["shared_distinct_5grams"],r["shorter_text_coverage"]] for r in result[:10]]},ensure_ascii=False))
if __name__=="__main__":main()
