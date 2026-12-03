#!/usr/bin/env python3
"""Forensic comparison of archived readable text against original extraction.
Never outputs literary text; no repair, promotion or human approval.
"""
import argparse, collections, difflib, json, re, unicodedata as ud
from pathlib import Path
from final_corrective_audit import ROOT,read,blob,decode,extract,command,whitespace,lf,check_versions

def nfc(s):return ud.normalize("NFC",s)
def no_space(s):return "".join(c for c in nfc(s) if not c.isspace())
def lex(s):return re.findall(r"[^\W_]+",nfc(s),re.UNICODE)
def punctuation_only(s):
    return "".join(c for c in nfc(s) if not c.isspace() and not ud.category(c).startswith("P"))
def style(s):
    return nfc(s).translate(str.maketrans({"‘":"'","’":"'","“":'"',"”":'"',"‐":"-","‑":"-","–":"-","—":"-","…":"..."}))
def lines(s):return [whitespace(x) for x in lf(s).split("\n") if x.strip()]
def classify(a,b):
    if a==b:return "EXACT"
    if lf(a).rstrip("\n")==lf(b).rstrip("\n"):return "TERMINAL_OR_LINE_ENDING"
    if lines(a)==lines(b):return "BLANK_LINE_OR_INTRA_LINE_SPACE"
    if whitespace(a)==whitespace(b):return "LINE_STRUCTURE_OR_WRAP"
    if no_space(a)==no_space(b):return "TOKEN_BOUNDARY_WHITESPACE"
    if no_space(style(a))==no_space(style(b)):return "TYPOGRAPHIC_VARIANTS"
    if punctuation_only(a)==punctuation_only(b):return "PUNCTUATION_DIFFERENCE"
    if no_space(a).casefold()==no_space(b).casefold():return "CASE_DIFFERENCE"
    if lex(a)==lex(b):return "LEXEMES_EQUAL_NONLEXICAL_DIFFERENCE"
    return "LEXICAL_OR_OTHER_CONTENT_DIFFERENCE"
def changes(a,b):
    aa,bb=lex(a),lex(b)
    seq=difflib.SequenceMatcher(None,aa,bb,autojunk=False)
    ops=collections.Counter();shapes=collections.Counter()
    for tag,i,j,k,l in seq.get_opcodes():
        if tag=="equal":continue
        ops[tag+"_blocks"]+=1
        ops["source_tokens_affected"]+=j-i
        ops["derivative_tokens_affected"]+=l-k
        x,y=aa[i:j],bb[k:l]
        if "".join(x)=="".join(y):shapes["word_boundary_only"]+=1
        elif "".join(x).casefold()=="".join(y).casefold():shapes["case_or_boundary"]+=1
        elif not x or not y:shapes["insertion_or_deletion"]+=1
        else:shapes["replacement_requires_review"]+=1
    return {"source_lexemes":len(aa),"derivative_lexemes":len(bb),"lexeme_sequence_similarity":round(seq.ratio(),6),"edit_counts":dict(ops),"edit_shapes":dict(shapes)}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--out",type=Path,required=True);args=p.parse_args()
    base=check_versions();lock=read("harp/AUTHOR-LOCK-MANIFEST.json")["files"]
    rows=[]
    for r in base:
        row={k:r[k] for k in ("version_id","original","readable","result")}
        row.update(approval="PENDING",release="HOLD")
        if not r["readable"] or r["result"] in ("MISSING_DERIVATIVE","EXTRACTION_BLOCKED","EMPTY_EXTRACTION"):
            row["classification"]="BLOCKED";rows.append(row);continue
        source=ROOT/r["original"];target=ROOT/r["readable"]
        a,method,enc=extract(source);b,_=decode(target.read_bytes())
        row.update(method=method,classification=classify(a,b),**changes(a,b))
        row["original_blob"]=blob(source);row["derivative_blob"]=blob(target)
        assert lock[r["original"]]==row["original_blob"] and lock[r["readable"]]==row["derivative_blob"]
        if r["result"]=="EXTRACTED_TEXT_DIFF" and method=="antiword":
            try:
                alt,_=command(["antiword","-w","0","-m","UTF-8.txt",str(source)])
                row["alternate_no_wrap"]={"classification":classify(alt,b),**changes(alt,b)}
            except (OSError,ValueError,RuntimeError) as e:
                row["alternate_no_wrap"]={"classification":"BLOCKED","error_type":type(e).__name__}
            except Exception as e:
                row["alternate_no_wrap"]={"classification":"BLOCKED","error_type":type(e).__name__}
        rows.append(row)
    summary={"versions":len(rows),"classes":dict(collections.Counter(r["classification"] for r in rows)),"previous_41_classes":dict(collections.Counter(r["classification"] for r in rows if r["result"]=="EXTRACTED_TEXT_DIFF")),"previous_41_alternate_doc_classes":dict(collections.Counter(r["alternate_no_wrap"]["classification"] for r in rows if "alternate_no_wrap" in r)),"originals_changed":0,"author_approved":0,"release":"HOLD"}
    print(json.dumps(summary,indent=2))
    args.out.write_text(json.dumps({"scope":"machine comparison; line structure and punctuation remain author-controlled; alternate conversion is diagnostic only; no text in report","summary":summary,"versions":rows},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__":main()
