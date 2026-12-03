#!/usr/bin/env python3
"""Locate extraction differences in document metadata / RTF fields. Read-only."""
import argparse, collections, json, re
from pathlib import Path
import olefile
from final_corrective_audit import ROOT,decode,extract,blob
from extraction_forensics import lex,locate_blocks

def decode_property_string(value,codepage):
    # OLE SummaryInformation PID_CODEPAGE uses 10000 for Macintosh Roman.
    # Python's cp10000 alias is not guaranteed to exist; do not silently decode as Windows-1252.
    enc={10000:"mac_roman",1200:"utf-16le",1201:"utf-16be",65001:"utf-8"}.get(codepage,"cp"+str(codepage))
    return value.decode(enc,errors="strict").rstrip("\0")

def metadata_candidates(path):
    with olefile.OleFileIO(str(path)) as ole:
        md=ole.get_metadata()
        cp=getattr(md,"codepage",None) or 1252
        fields={}
        for name in ("title","subject","comments","keywords","author","last_saved_by","template"):
            x=getattr(md,name,None)
            if isinstance(x,bytes):
                try:x=decode_property_string(x,cp)
                except (UnicodeError,LookupError):continue
            if isinstance(x,str) and x.strip():fields[name]=lex(x)
        return fields

def classify_doc(source,a,b,block):
    i,j=block["derivative_token_range"];tokens=lex(b)[i:j]
    fields=metadata_candidates(source)
    equal=[name for name,value in fields.items() if tokens and value==tokens]
    matches=[name for name,value in fields.items() if tokens and len(tokens)<=len(value) and any(value[k:k+len(tokens)]==tokens for k in range(len(value)-len(tokens)+1))]
    both_agree=block["operation"]=="insert" and block["at_source_start"] and block["at_derivative_start"]
    if both_agree and equal:status="EXACT_METADATA_FIELD_MATCH"
    elif both_agree and matches:status="PARTIAL_METADATA_FIELD_MATCH"
    elif both_agree and block["identical_sequence_occurrences_in_other"]:status="REPEATED_BODY_SEQUENCE_PREFIX"
    else:status="UNRESOLVED_PREFIX"
    return {"disposition":status,"exact_metadata_fields":equal,"partial_metadata_fields":matches,"metadata_fields_available":sorted(fields),"source_body_match":block["identical_sequence_occurrences_in_other"],"token_count":len(tokens)}

def classify_rtf(source,a,b,block):
    raw=source.read_bytes().decode("latin-1")
    # Narrow recognizer for simple hyperlinks: no inference for unsupported fields.
    fields=re.findall(r'\\fldinst\s*\{\s*HYPERLINK\s+"([^"]+)"\s*\}',raw,re.I)
    i,j=block["source_token_range"];tokens=lex(a)[i:j]
    candidates=[]
    for url in fields:
        ut=lex(url)
        if tokens and any(ut[k:k+len(tokens)]==tokens for k in range(len(ut)-len(tokens)+1)):
            candidates.append(url)
    # Check that field results are visibly present in both texts and only the
    # instruction-only URL prefix differs; never remove a matching lyric token.
    matches=0
    for url in candidates:
        display=re.sub(r"^https?://","",url,flags=re.I)
        if display in b and display in a and tokens==lex(url)[:len(lex(url))-len(lex(display))] and len(tokens)==len(lex(url))-len(lex(display)):
            matches+=1
    return {"disposition":"HYPERLINK_INSTRUCTION_PREFIX" if matches==1 and block["operation"]=="delete" else "UNRESOLVED_RTF_FIELD","hyperlink_fields":len(fields),"instruction_only_match_count":matches,"token_count":len(tokens)}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--forensics",type=Path,required=True);p.add_argument("--out",type=Path,required=True);args=p.parse_args()
    evidence=json.loads(args.forensics.read_text(encoding="utf-8"))
    rows=[]
    for r in evidence["versions"]:
        if r["classification"]!="LEXICAL_OR_OTHER_CONTENT_DIFFERENCE":continue
        src=ROOT/r["original"];target=ROOT/r["readable"]
        assert blob(src)==r["original_blob"] and blob(target)==r["derivative_blob"]
        a,method,_=extract(src);b,_=decode(target.read_bytes())
        blocks=locate_blocks(a,b);assert blocks==r["blocks"]
        assert len(blocks)==1
        block=blocks[0]
        if method=="antiword":
            assert r["secondary_doc"]["blocks"]==blocks
            result=classify_doc(src,a,b,block)
        elif method=="unrtf":result=classify_rtf(src,a,b,block)
        else:result={"disposition":"UNSUPPORTED_METHOD"}
        rows.append({"version_id":r["version_id"],"original":r["original"],"readable":r["readable"],"source_blob":r["original_blob"],"readable_blob":r["derivative_blob"],"diagnosis":result,"author_approved":False,"repair_authorized":False,"release":"HOLD"})
    assert len(rows)==24
    summary={"cases":len(rows),"diagnoses":dict(collections.Counter(r["diagnosis"]["disposition"] for r in rows)),"originals_changed":0,"author_approved":0,"release":"HOLD"}
    print(json.dumps(summary,indent=2))
    args.out.write_text(json.dumps({"scope":"metadata/field comparison, not visual fidelity or authority to repair","summary":summary,"cases":rows},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__":main()
