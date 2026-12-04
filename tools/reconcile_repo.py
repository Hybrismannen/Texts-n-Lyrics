#!/usr/bin/env python3
"""Reconcile current archive views and validate path/ID coverage without altering source bytes.
Historical HARP receipts and immutable source citations are not rewritten.
"""
import json, hashlib, re, posixpath
from collections import Counter
from pathlib import Path
from urllib.parse import unquote,quote
from repo_ref import ROOT,REF,BLOB_BASE,TREE_BASE,RAW_BASE
def read(p): return json.loads((ROOT/p).read_text(encoding="utf-8"))
def write(p,v): (ROOT/p).write_text(v,encoding="utf-8")
def js(p,v): write(p,json.dumps(v,ensure_ascii=False,indent=2)+"\n")
def req(condition,label):
    if not condition: raise ValueError("Repository reconciliation: "+label)
def main():
    a=read("docs/data/atlas.json");u=read("analytics/unique_text_index.json");h=read("docs/data/work_homes.json")
    c=read("analytics/deep_analysis_coverage.json");q=read("analytics/editorial_quality_audit.json");m=read("docs/data/work_metadata.json")
    b=read("publication-library/registry/work-bridge.json");wp=read("analytics/wp02_summary.json");sm=read("analytics/summary.json")
    lock=read("harp/AUTHOR-LOCK-MANIFEST.json")["files"];i=read("analytics/wp01_integrity.json")
    d=a["documents"];w=h["works"];n=len(d);homes=len(w)
    paths={x["original"] for x in d};ids={x["id"] for x in w}
    req(len(paths)==n==u["canonical_unique_texts"]==a["summary"]["canonical_unique_texts"]==q["canonical_sources"]==c["canonical"]==i["canonical_sources"]==wp["canonical_sources"]==sm["canonical_unique_texts"],"canonical source count")
    req(paths=={x["canonical"] for x in u["records"] if x.get("canonical")}==set(c["source_pages"]),"canonical paths")
    req(len(ids)==homes==h["homes"]==i["homes"]==wp["work_homes"]==m["work_count"]==len(b["works"]),"work count")
    req(ids=={x["work_id"] for x in m["works"]}=={x["work_id"] for x in b["works"]},"work identities")
    req(paths=={x["original"] for x in w if x["status"]=="source_available"},"source homes")
    req(all((ROOT/x["page"]).is_file() for x in w) and all((ROOT/p).is_file() for p in c["files"]),"work or analysis path missing")
    req(len(c["files"])==len(set(c["files"]))==c["page_count"],"analysis page inventory")
    statuses=dict(Counter(x["status"] for x in w))
    req(statuses==h["status_counts"]==i["home_status"],"home status")
    req(len(lock)==i["locked_files_verified"]==u["source_files"]+u["readable_files"],"locked inventory count")
    req(sum(x["tokens"] for x in d)==a["summary"]["word_tokens"]==wp["word_tokens"]==sm["tokens_including_refrains"],"word occurrences")
    req(a["summary"]["distinct_wordforms"]==wp["distinct_wordforms"]==sm["distinct_wordforms"],"distinct word forms")
    req(sum(a["summary"]["source_genres"].values())==n,"genre distribution")
    req(dict(Counter(x.get("publication_credit_id") or "unassigned" for x in d))==i["credit_distribution"]==wp["artist_counts"],"artist credits")
    req(q["source_checked_interpretations"]==i["ai_close_readings"]==wp["new_readings"]+wp["prior_readings_anchor_revalidated"],"AI reading coverage")
    req(wp==read("docs/data/wp02_summary.json"),"dashboard WP02 data differs")
    req(q==read("docs/data/editorial_quality_audit.json"),"dashboard quality data differs")
    req(len(m["versions"])==u["source_files"],"version metadata")
    intake=read("catalog/fulltext_intake_2026-12-04.json")
    receipt=read("catalog/upload_reconciliation_2026-12-04.json")
    pdfrows=[r for r in intake["records"]+intake["additional_pdf_intake"]["duplicate_source_exports"] if r.get("source",{}).get("pdf_sha256")]
    hashes=sorted({r["source"]["pdf_sha256"] for r in pdfrows})
    req(len(hashes)==receipt["unique_pdf_sha256"],"PDF source count")
    req(hashlib.sha256("\n".join(hashes).encode()).hexdigest()==receipt["sorted_sha256_set_digest"],"PDF manifest hash set changed: create a new intake receipt")
    lineage={x["original"] for x in u["records"]}
    req(all((r.get("path") or r["existing_path"]) in lineage and (r.get("path") or r["existing_path"]) in lock for r in pdfrows),"PDF lineage")
    req(len(pdfrows)==receipt["manifest_pdf_mapping_rows"],"PDF mapping rows")
    state={"schema_version":"1.0","source_ref":REF,"status":"proposal_author_lock_refa_hold","reviewed_revision":receipt["reviewed_revision"],"canonical_sources":n,"physical_source_files":u["source_files"],"excluded_versions":u["excluded_duplicate_or_version"],"readable_representations":u["readable_files"],"work_homes":homes,"home_status":statuses,"word_tokens":wp["word_tokens"],"distinct_wordforms":wp["distinct_wordforms"],"source_checked_ai_readings":q["source_checked_interpretations"],"author_approved":q["human_approved"],"historical_chat_references":len(a["pending_chat_titles"]),"protected_source_files":len(lock),"pdf_unique":len(hashes),"pdf_occurrences":receipt["pdf_occurrences"],"pdf_text_comparison":"119/119, whitespace-normalized; one PDF split into two checked versions","publications":wp["publication_registry"]["publications"],"ready":wp["publication_ready"],"refa":"HOLD","missing_titles":i["missing_titles"],"editorial_only":i["editorial_only"]}
    # Current Markdown navigation: same-revision paths, not main or proposal-specific URLs.
    # Only link destinations outside fenced text; never alter any originals/readable file.
    prefixes=(BLOB_BASE,TREE_BASE,RAW_BASE,"https://github.com/Hybrismannen/Texts-n-Lyrics/blob/main/","https://github.com/Hybrismannen/Texts-n-Lyrics/tree/main/","https://raw.githubusercontent.com/Hybrismannen/Texts-n-Lyrics/main/")
    pattern=re.compile(r"\]\(("+"|".join(re.escape(x) for x in dict.fromkeys(prefixes))+r")([^\s)]+)\)")
    changed=0;broken=[]
    pages=[ROOT/"README.md",*sorted((ROOT/"wiki").rglob("*.md")),ROOT/"REPO_OPERATIONS.md",ROOT/"publication-library/README.md",*sorted((ROOT/"reports/WP02").glob("R*.md"))]
    for p in pages:
        old=p.read_text(encoding="utf-8");new=[];fence=None
        def replace(m):
            target,sep,frag=m.group(2).partition("#");dest=unquote(target)
            if not (ROOT/dest).exists():
                broken.append({"page":str(p.relative_to(ROOT)),"target":dest})
                return m.group(0)
            relative=posixpath.relpath(dest,p.parent.relative_to(ROOT).as_posix())
            return "]("+quote(relative,safe="/")+(sep+frag if sep else "")+")"
        for line in old.splitlines(keepends=True):
            f=re.match(r"^\s*(`{3,}|~{3,})",line)
            if f:
                if fence is None:fence=f[1]
                elif f[1][0]==fence[0] and len(f[1])>=len(fence):fence=None
                new.append(line)
            elif fence is None:new.append(pattern.sub(replace,line))
            else:new.append(line)
        text="".join(new)
        if p in (ROOT/"README.md",ROOT/"wiki/Home.md"):
            rel="../" if p.parent.name=="wiki" else ""
            block=("<!-- repo-status:start -->\n> **Aktuell korpus i denna revision:** "+str(n)+" kanoniska källtexter · "+str(homes)+" verkshem · "+str(wp["word_tokens"])+" ordförekomster · "+str(wp["distinct_wordforms"])+" distinkta ordformer. "+str(statuses.get("awaiting_original",0))+" titelposter utan fulltext; "+str(statuses.get("editorial_only",0))+" redaktionella transkriptioner. [Aktuellt register]("+rel+"reports/REPOSITORY-STATUS.md) · [Källavstämning]("+rel+"catalog/upload_reconciliation_2026-12-04.json). Author Lock / RefA HOLD.\n<!-- repo-status:end -->")
            text=re.sub(r"<!-- repo-status:start -->.*?<!-- repo-status:end -->\n*","",text,flags=re.S)
            head,sep,tail=text.partition("\n");text=head+sep+"\n"+block+"\n"+tail
        if text!=old:p.write_text(text,encoding="utf-8");changed+=1
    # Static HTML fallbacks must not lead to the old main archive during candidate review.
    html_pages=sorted((ROOT/"docs").rglob("*.html"));html_changed=0
    for p in html_pages:
        old=p.read_text(encoding="utf-8")
        new=old.replace("https://github.com/Hybrismannen/Texts-n-Lyrics/blob/main/",BLOB_BASE)
        if new!=old:p.write_text(new,encoding="utf-8");html_changed+=1
    # Inspect explicit relative link targets across all non-source Markdown, including historic docs.
    # Historical/pinned external URLs are not asserted live; fenced examples and source text are excluded.
    relbroken=[];allpages=[p for p in ROOT.rglob("*.md") if not set(p.relative_to(ROOT).parts)&{".git","originals","readable","__pycache__"}]
    rp=re.compile(r"\]\(([^\s)]+)\)")
    for p in sorted(allpages):
        fence=None
        for line in p.read_text(encoding="utf-8").splitlines():
            fm=re.match(r"^\s*(`{3,}|~{3,})(.*)$",line)
            if fm:
                if fence is None:fence=fm[1]
                elif fm[1][0]==fence[0] and len(fm[1])>=len(fence) and not fm[2].strip():fence=None
                continue
            if fence is not None:continue
            for match in rp.finditer(line):
                target=match[1].split("#",1)[0].split("?",1)[0]
                if not target or target.startswith(("#","/")) or ":" in target:continue
                dest=unquote(target)
                if not (dest.startswith(("../","./")) or Path(dest).suffix.lower() in {".md",".json",".csv",".svg",".html",".txt",".py",".yml",".rtf",".doc",".docx"}):continue
                if not (p.parent/dest).exists():
                    relbroken.append({"page":str(p.relative_to(ROOT)),"target":dest})
    state["link_review"]={"scanned_markdown_pages":len(pages),"rewritten_pages":changed,"unresolved_same_revision_links":broken,"all_markdown_relative_link_scan_pages":len(allpages),"unresolved_relative_link_targets":relbroken,"html_entrypoints":len(html_pages),"html_fallbacks_rewritten":html_changed}
    js("analytics/repository_status.json",state);js("docs/data/repository_status.json",state)
    # Keep historical execution details immutable; regenerate only current measures.
    p=ROOT/"reports/REPOSITORY-STATUS.md";old=p.read_text(encoding="utf-8")
    first=old.index("| Mått | Antal |");last=old.index("[Maskinell status]",first)
    labels=[("Kanoniska källtexter",n),("Fysiska originalfiler",u["source_files"]),("Exkluderade versioner/dubbletter",u["excluded_duplicate_or_version"]),("Läsrepresentationer",u["readable_files"]),("Verkshem",homes),("Kanoniska källor med fulltext",statuses.get("source_available",0)),("Delverk",statuses.get("section_available",0)),("Titelposter utan fulltext",statuses.get("awaiting_original",0)),("Redaktionella transkriptioner",statuses.get("editorial_only",0)),("Sammansatta verk",statuses.get("composite_work",0)),("Ordförekomster",wp["word_tokens"]),("Distinkta ordformer",wp["distinct_wordforms"]),("Källankrade AI-läsningar",q["source_checked_interpretations"]),("Författargodkända",q["human_approved"]),("Historiska chattreferenser",len(a["pending_chat_titles"])),("Skyddade käll- och läsfilshashar",len(lock)),("Unika PDF-källor i senaste avstämning",len(hashes))]
    table="| Mått | Antal |\n| --- | ---: |\n"+"\n".join("| "+k+" | "+str(v)+" |" for k,v in labels)+"\n\n"
    p.write_text(old[:first]+table+old[last:],encoding="utf-8")
    print(json.dumps({"result":"PASS_STRUCTURE_ONLY","source_ref":REF,"canonical":n,"homes":homes,"pdf":len(hashes),"unresolved_link_count":len(broken),"unresolved_relative_link_count":len(relbroken),"refa":"HOLD"},ensure_ascii=False))
if __name__=="__main__":main()
