#!/usr/bin/env python3
"""Fail closed if protected source bytes drift; verify displayed text fidelity."""
import hashlib
import json
import re
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def data(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
def blob(p):
    b=p.read_bytes()
    return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
# Explicit source bindings; no title punctuation normalization or source rewriting.
EDITORIAL_BINDINGS = {
    "W-c82a4475373b": "readable/chat-poetry/_editorial/Nu är det så här!.txt",
    "W-e56397495026": "readable/chat-poetry/_editorial/Trubadur O - En kastanj faller sällan ensam.txt",
}
def editorial_source(work, atlas, baseline):
    path = EDITORIAL_BINDINGS.get(work["id"])
    if path is None or path not in baseline:
        raise ValueError("Unregistered editorial binding: " + work["id"])
    matches = [e for e in atlas["editorial_transcriptions"] if e["path"] == path]
    if len(matches) != 1:
        raise ValueError("Ambiguous editorial binding: " + work["id"])
    return path

def check():
    baseline=data("harp/AUTHOR-LOCK-MANIFEST.json")["files"]
    actual={p.relative_to(ROOT).as_posix():blob(p) for d in ("originals","readable") for p in (ROOT/d).rglob("*") if p.is_file()}
    changes=[p for p in sorted(set(baseline)|set(actual)) if baseline.get(p)!=actual.get(p)]
    if changes:raise ValueError("AUTHOR LOCK: source addition/deletion/change requires author-approved manifest update: "+", ".join(changes[:20]))
    atlas=data("docs/data/atlas.json")
    docs={d["original"]:d for d in atlas["documents"]}
    for d in docs.values():
        p=d.get("readable")
        expected=(ROOT/p).read_text(encoding="utf-8-sig",errors="replace") if p else ""
        if d["full_text"]!=expected:raise ValueError("Atlas text drift: "+d["original"])
    for s in atlas["subworks"]:
        # Exact source occurrence; boundaries can be separately editorial and must be reviewed.
        if s["full_text"] not in docs[s["source"]]["full_text"]:
            raise ValueError("Segment not a verbatim source excerpt: "+s["id"])
    homes=data("docs/data/work_homes.json")["works"]
    for w in homes:
        raw=(ROOT/w["page"]).read_text(encoding="utf-8")
        # Work-home full text is carried inside fenced blocks; no author text is inferred.
        blocks=[]
        active=None;buf=[]
        for line in raw.splitlines(keepends=True):
            m=re.match(r"^(\x60{3,}|~{3,})(.*)$",line.rstrip("\r\n"))
            if active is not None:
                if m and m[1][0]==active[0] and len(m[1])>=len(active) and not m[2].strip():
                    blocks.append("".join(buf));active=None;buf=[]
                else:buf.append(line)
            elif m and m[2].strip()=="text":active=m[1]
        if active is not None:raise ValueError("Unclosed source fence: "+w["page"])
        status=w["status"]
        if status=="source_available":
            expected=docs[w["original"]]["full_text"].rstrip()
            expected_blocks=[expected+"\n"] if expected.strip() else []
            if blocks!=expected_blocks:raise ValueError("Work-home text drift: "+w["page"])
        elif status=="section_available":
            candidates=[s["full_text"].rstrip()+"\n" for s in atlas["subworks"] if s["source"]==w["segment_source"] and s["title"]==w["title"]]
            if len(blocks)!=1 or blocks[0] not in candidates:raise ValueError("Work-home segment drift: "+w["page"])
        elif status=="editorial_only":
            path=editorial_source(w, atlas, baseline)
            expected=[(ROOT/path).read_text(encoding="utf-8").rstrip()+"\n"]
            if blocks!=expected:raise ValueError("Editorial transcript drift: "+w["page"])
        elif blocks:raise ValueError("Unexpected text in non-source work home: "+w["page"])
    print("AUTHOR LOCK: source byte integrity and full-text view fidelity PASS; not proof of approval or authorship.")
if __name__=="__main__":
    try:check()
    except Exception as e:sys.exit(str(e))
