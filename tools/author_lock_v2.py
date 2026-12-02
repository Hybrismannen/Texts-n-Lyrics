#!/usr/bin/env python3
"""Author Lock v2. Inventory equality is integrity, not author approval."""
import argparse
import hashlib
import json
import re
import stat
import subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MANIFEST="harp/AUTHOR-LOCK-PROTECTED.json"
LEGACY="harp/AUTHOR-LOCK-MANIFEST.json"
PREFIX=("originals/","readable/","wiki/","catalog/","docs/","analytics/unique_text_index.")
EXACT={"harp/data/works.json","harp/data/versions.json","publication-library/registry/work-bridge.json"}
CONTROL={"AUTHOR-LOCK.md","COPYRIGHT.md","RIGHTS-PER-WORK.md",MANIFEST,LEGACY,"harp/AUTHORSHIP-AND-RIGHTS.json"}
SHA=re.compile(r"^[0-9a-f]{40}$")
def protected(path):
    return path.startswith(PREFIX) or path in EXACT
def source(path):
    return path.startswith(("originals/","readable/"))
def controlled(path):
    return protected(path) or path.startswith((".github/","tools/","harp/AUTHOR-LOCK-")) or path in CONTROL
def git(root,*args):
    return subprocess.check_output(["git","-C",str(root),*args])
def blob(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def validate_entry(path,mode,sha):
    if not isinstance(path,str) or not path or path.startswith("/") or ".." in path.split("/") or mode not in ("100644","100755") or not isinstance(sha,str) or not SHA.fullmatch(sha):
        raise ValueError("Invalid protected entry: "+str(path))
def manifest_map(obj):
    if obj.get("schema_version")!="2.0" or obj.get("git_object_format")!="sha1" or not SHA.fullmatch(obj.get("baseline_commit","")):
        raise ValueError("Invalid manifest version or origin")
    out={}
    for path,mode,sha in obj["entries"]:
        validate_entry(path,mode,sha)
        if path in out or not protected(path):raise ValueError("Duplicate or unexpected manifest path: "+path)
        out[path]=(mode,sha)
    if not out or not any(source(p) for p in out):raise ValueError("Empty protected corpus")
    return out
def tree_map(records,predicate=protected):
    out={}
    for item in records:
        p=item["path"]
        if item["type"]=="tree" or not predicate(p):continue
        if p in out:raise ValueError("Duplicate tree path: "+p)
        # Controlled git objects must be regular files; new links/submodules fail closed.
        validate_entry(p,item["mode"],item["sha"])
        out[p]=(item["mode"],item["sha"])
    return out
def git_tree(root,ref,predicate=protected):
    if not SHA.fullmatch(ref):raise ValueError("Use exact 40-character commit SHA")
    records=[]
    for row in git(root,"ls-tree","-r","-z",ref).split(b"\0"):
        if not row:continue
        meta,path=row.split(b"\t",1)
        mode,kind,sha=meta.decode("ascii").split()
        records.append(dict(path=path.decode("utf-8"),type=kind,mode=mode,sha=sha))
    return tree_map(records,predicate)
def worktree(root,predicate=protected):
    paths={p.decode("utf-8") for p in git(root,"ls-files","-z","--cached","--others","--exclude-standard").split(b"\0") if p}
    out={}
    for name in sorted(paths):
        if not predicate(name):continue
        p=root/name
        # Reject symlinks in path or leaf, including links out of the repository.
        if any((root.joinpath(*Path(name).parts[:i])).is_symlink() for i in range(1,len(Path(name).parts)+1)):
            raise ValueError("Symlink in protected path: "+name)
        if not p.exists():continue
        st=p.stat()
        if not stat.S_ISREG(st.st_mode):raise ValueError("Not a regular protected file: "+name)
        mode="100755" if st.st_mode & stat.S_IXUSR else "100644"
        out[name]=(mode,blob(p.read_bytes()))
    return out
def changes(old,new):
    return [{"path":p,"kind":"added" if p not in old else "deleted" if p not in new else "modified","before":old.get(p),"after":new.get(p)} for p in sorted(set(old)|set(new)) if old.get(p)!=new.get(p)]
def require_equal(expected,actual,context):
    delta=changes(expected,actual)
    if delta:raise ValueError(context+": "+str(len(delta))+" change(s): "+", ".join(x["path"] for x in delta[:12]))
def verify_inventory(manifest,legacy,actual,source_only=False):
    expected=manifest_map(manifest)
    prior=legacy.get("files")
    if not isinstance(prior,dict):raise ValueError("Missing original source manifest")
    if {p:v[1] for p,v in expected.items() if source(p)}!=prior:
        raise ValueError("Source manifests disagree")
    if source_only:
        expected={p:v for p,v in expected.items() if source(p)}
        actual={p:v for p,v in actual.items() if source(p)}
    require_equal(expected,actual,"AUTHOR LOCK HOLD")
    return len(expected)
def read_json(root,path):
    return json.loads((root/path).read_text(encoding="utf-8"))
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--source-only",action="store_true")
    a.add_argument("--propose-manifest",action="store_true",help="Print a candidate inventory to stdout only; never authorize or overwrite")
    a.add_argument("--against",help="Trusted base commit SHA (independent of candidate manifests)")
    a.add_argument("--report",action="store_true",help="Report baseline diff without exit failure; NOT authorization")
    args=a.parse_args()
    if args.propose_manifest:
        actual=worktree(ROOT)
        proposed={"schema_version":"2.0","baseline_commit":git(ROOT,"rev-parse","HEAD").decode().strip(),"git_object_format":"sha1","status":"proposed_pending_author_approval","scope":"candidate byte inventory; no approval","entries":[[p,*v] for p,v in sorted(actual.items())]}
        manifest_map(proposed)
        print(json.dumps(proposed,ensure_ascii=False,indent=2))
        return
    if args.against:
        delta=changes(git_tree(ROOT,args.against,controlled),worktree(ROOT,controlled))
        print(json.dumps({"status":"HOLD" if delta else "UNCHANGED","changes":delta},ensure_ascii=False,indent=2))
        if delta and not args.report:raise SystemExit(1)
        return
    n=verify_inventory(read_json(ROOT,MANIFEST),read_json(ROOT,LEGACY),worktree(ROOT,source if args.source_only else protected),args.source_only)
    print(f"PASS: {n} protected regular files equal the candidate inventory. NOT author approval.")
if __name__=="__main__":
    try:main()
    except (ValueError,KeyError,TypeError,OSError,subprocess.CalledProcessError) as e:raise SystemExit(str(e))
