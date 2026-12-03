#!/usr/bin/env python3
"""Read-only registered-inventory audit; no literary text emitted."""
import argparse, collections, difflib, hashlib, json, re, subprocess, unicodedata, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
def blob(p):
    data=p.read_bytes()
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
def decode(raw):
    try:return raw.decode("utf-8-sig"),"utf8"
    except UnicodeDecodeError:return raw.decode("cp1252",errors="replace"),"cp1252_fallback"
def command(argv):
    p=subprocess.run(argv,capture_output=True,timeout=60,check=True)
    return decode(p.stdout)
def extract(path):
    raw=path.read_bytes()
    if path.suffix.lower()==".txt":
        text,enc=decode(raw);return text,"plain_text",enc
    if raw.lstrip().startswith(b"{\\rtf"):
        text,enc=command(["unrtf","--text","--nopict",str(path)])
        lines=text.splitlines(keepends=True)
        if lines and lines[0].startswith("###"):
            for i,line in enumerate(lines):
                if re.fullmatch(r"-{5,}",line.strip()):
                    text="".join(lines[i+1:]);break
        return text,"unrtf",enc
    if raw.startswith(b"PK"):
        with zipfile.ZipFile(path) as z:
            xml=ET.fromstring(z.read("word/document.xml"))
        ns="{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        out=[]
        for p in xml.iter(ns+"p"):
            out.append("".join((x.text or "") if x.tag==ns+"t" else "\t" if x.tag==ns+"tab" else "\n" if x.tag in (ns+"br",ns+"cr") else "" for x in p.iter()))
        return "\n".join(out),"docx_main_document_xml","unicode"
    if raw.startswith(bytes.fromhex("d0cf11e0a1b11ae1")):
        text,enc=command(["antiword","-m","UTF-8.txt",str(path)])
        return text,"antiword",enc
    raise ValueError("unrecognized container")
def whitespace(s):return re.sub(r"\s+"," ",unicodedata.normalize("NFC",s)).strip()
def lf(s):return s.replace("\r\n","\n").replace("\r","\n")
def check_versions():
    idx=read("analytics/unique_text_index.json")["records"]
    versions=read("harp/data/versions.json")
    locked=read("harp/AUTHOR-LOCK-MANIFEST.json")["files"]
    actual={p.relative_to(ROOT).as_posix():blob(p) for d in ("originals","readable") for p in (ROOT/d).rglob("*") if p.is_file()}
    assert actual==locked,"protected source drift"
    assert len({x["original"] for x in idx})==len(idx)
    assert {v["original"] for v in versions}=={x["original"] for x in idx}
    vm={v["original"]:v for v in versions}
    results=[]
    for x in idx:
        v=vm[x["original"]]
        assert (v["readable"],v["status"],v["normalized_text_sha256"])==(x["readable"],x["status"],x["text_hash"])
        src=ROOT/x["original"];target=ROOT/x["readable"] if x.get("readable") else None
        row={"version_id":v["version_id"],"original":x["original"],"readable":x.get("readable"),"human_approved":False,"itr6":"HOLD"}
        if not target or not target.is_file():
            row["result"]="MISSING_DERIVATIVE"
        else:
            assert v["original_git_blob_sha"]==blob(src) and v["readable_git_blob_sha"]==blob(target)
            try:
                raw,method,encoding=extract(src)
                reference,ref_encoding=decode(target.read_bytes())
                row.update(method=method,encoding=encoding,derivative_encoding=ref_encoding,source_chars=len(raw),derivative_chars=len(reference))
                if not raw.strip():row["result"]="EMPTY_EXTRACTION"
                elif "\ufffd" in raw or "\ufffd" in reference:row["result"]="ENCODING_REVIEW"
                elif src==target:row["result"]="SAME_PLAIN_TEXT_FILE"
                elif raw==reference:row["result"]="EXACT_EXTRACTED_TEXT"
                elif lf(raw).rstrip("\n")==lf(reference).rstrip("\n"):row["result"]="LINE_ENDING_ONLY"
                elif whitespace(raw)==whitespace(reference):row["result"]="WHITESPACE_NORMALIZED_MATCH"
                else:
                    row["result"]="EXTRACTED_TEXT_DIFF"
                    row["sequence_similarity"]=round(difflib.SequenceMatcher(None,whitespace(raw).split(),whitespace(reference).split(),autojunk=False).ratio(),4)
            except (OSError,ValueError,subprocess.SubprocessError,zipfile.BadZipFile,ET.ParseError,KeyError) as e:
                row["result"]="EXTRACTION_BLOCKED"
                row["error_type"]=type(e).__name__
        results.append(row)
    return results
def check_claims():
    reg=read("publication-library/registry/registry.json");claims=read("harp/data/claims.json")
    ev={e["id"]:e for e in reg["evidence"]};sources={s["id"]:s for s in reg["sources"]}
    assert len(ev)==len(reg["evidence"]) and len({c["claim_id"] for c in claims})==len(claims)
    assert {c["claim_id"] for c in claims}==set(ev)
    rows=[]
    for c in claims:
        e=ev[c["claim_id"]]
        assert (c["entity_id"],c["field"],c["value"],sorted(c["source_ids"]))==(e["entity_id"],e["field"],e["value"],sorted(e["source_ids"]))
        assert set(c["source_ids"])<=sources.keys()
        assert c["itr6"]=="HOLD"
        rows.append({"claim_id":c["claim_id"],"entity_id":c["entity_id"],"field":c["field"],"source_ids":c["source_ids"],"quality":e["quality"],"locator_present":bool(c["locator"]),"context_review":c["ref3"],"load_bearing":e["load_bearing"],"itr6":"HOLD"})
    return rows,collections.Counter(s["permission"]["automation"] for s in sources.values())
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("--out",type=Path);args=a.parse_args()
    versions=check_versions();claims,permissions=check_claims()
    homes=read("docs/data/work_homes.json")["works"]
    assert len({w["id"] for w in homes})==len(homes)
    q=read("analytics/editorial_quality_audit.json");manifest=read("harp/data/manifest.json")
    result={"scope":"whole registered inventory; machine extraction comparison is not authorial or visual verification","source_files":len(versions),"source_results":dict(collections.Counter(v["result"] for v in versions)),"publication_claims":len(claims),"claim_register_matches":len(claims),"claim_quality":dict(collections.Counter(c["quality"] for c in claims)),"claim_locators":sum(c["locator_present"] for c in claims),"source_automation_permissions":dict(permissions),"work_statuses":dict(collections.Counter(w["status"] for w in homes)),"human_approved_interpretations":q["human_approved"],"historical_refa_snapshot":manifest["source_commit"],"refa":"HOLD","production":"HOLD"}
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if args.out:
        args.out.write_text(json.dumps({"summary":result,"versions":versions,"claims":claims},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__":main()
