#!/usr/bin/env python3
"""Trusted review verifier. Run only from owner-approved default branch, never PR code."""
import argparse
import json
import os
import re
import subprocess
from author_lock_v2 import SHA,MANIFEST,LEGACY,controlled,tree_map,changes,verify_inventory
OWNER_ID=127762861
OWNER_LOGIN="Hybrismannen"
REPO="Hybrismannen/Texts-n-Lyrics"
CONTEXT="author-lock/trusted-review-v2"
def decision(pr,reviews,current_base):
    if pr.get("state")!="open" or pr.get("base",{}).get("ref")!="main" or pr["base"].get("repo",{}).get("full_name")!=REPO:
        raise ValueError("Not an open PR to the protected repository")
    head=pr["head"]["sha"]
    base=pr["base"]["sha"]
    if not SHA.fullmatch(head) or not SHA.fullmatch(base) or base!=current_base:raise ValueError("Base or head revision not current")
    proposer=pr.get("user") or {}
    if not proposer.get("id") or proposer.get("id")==OWNER_ID:raise ValueError("Proposer must be separate from author")
    decisive=[r for r in reviews if r.get("user",{}).get("id")==OWNER_ID and r.get("user",{}).get("login","").casefold()==OWNER_LOGIN.casefold() and r.get("state") in ("APPROVED","CHANGES_REQUESTED","DISMISSED")]
    if not decisive:raise ValueError("Author approval missing")
    latest=max(decisive,key=lambda r:r["id"])
    expected=f"AUTHOR-APPROVE {head} BASE {base}"
    if latest["state"]!="APPROVED" or latest.get("commit_id")!=head or (latest.get("body") or "").strip()!=expected:
        raise ValueError("Author approval missing, revoked, or not bound to exact head and base")
    return head,base
def gh(*args):
    return subprocess.check_output(["gh","api",*args])
def api(path):
    return json.loads(gh(path))
def all_reviews(n):
    pages=json.loads(gh(f"repos/{REPO}/pulls/{n}/reviews?per_page=100","--paginate","--slurp"))
    return [r for page in pages for r in page]
def git_entries(sha):
    c=api(f"repos/{REPO}/git/commits/{sha}")
    t=api(f"repos/{REPO}/git/trees/{c['tree']['sha']}?recursive=1")
    if t.get("truncated"):raise ValueError("Incomplete tree")
    return t["tree"]
def read_at(path,sha):
    return json.loads(gh(f"repos/{REPO}/contents/{path}?ref={sha}","-H","Accept: application/vnd.github.raw+json"))
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("--pr",type=int,required=True);a.add_argument("--publish-status",action="store_true");args=a.parse_args()
    if args.pr<1:raise SystemExit("Invalid PR number")
    # Manual status publication is from protected main, only by the designated account.
    if args.publish_status and (os.environ.get("GITHUB_REF")!="refs/heads/main" or os.environ.get("GITHUB_ACTOR_ID")!=str(OWNER_ID) or os.environ.get("GITHUB_REPOSITORY")!=REPO):
        raise SystemExit("HOLD: status publication requires author on protected main")
    p=api(f"repos/{REPO}/pulls/{args.pr}")
    head=p.get("head",{}).get("sha","")
    if not SHA.fullmatch(head):raise SystemExit("Invalid head")
    state="failure";message="Author Lock HOLD"
    try:
        current=api(f"repos/{REPO}/branches/main")["commit"]["sha"]
        if args.publish_status and os.environ.get("GITHUB_SHA")!=current:raise ValueError("Trusted workflow checkout is stale")
        h,b=decision(p,all_reviews(args.pr),current)
        candidate=git_entries(h);original=git_entries(b)
        count=verify_inventory(read_at(MANIFEST,h),read_at(LEGACY,h),tree_map(candidate))
        delta=changes(tree_map(original,controlled),tree_map(candidate,controlled))
        # Print path-only audit, never run candidate code or read private secrets.
        print(json.dumps({"protected_count":count,"controlled_delta":delta,"head":h,"base":b},indent=2))
        p2=api(f"repos/{REPO}/pulls/{args.pr}")
        if decision(p2,all_reviews(args.pr),api(f"repos/{REPO}/branches/main")["commit"]["sha"])!=(h,b):raise ValueError("Review or revision changed")
        state="success";message="Exact author review and candidate inventory verified"
    except (ValueError,KeyError,TypeError,OSError,subprocess.CalledProcessError) as e:
        print("HOLD:",e)
    if args.publish_status:
        gh(f"repos/{REPO}/statuses/{head}","-X","POST","-f",f"state={state}","-f",f"context={CONTEXT}","-f",f"description={message}")
    if state!="success":raise SystemExit(1)
    print("PASS: verified account review; exclusive human control requires separate credentials.")
if __name__=="__main__":main()
