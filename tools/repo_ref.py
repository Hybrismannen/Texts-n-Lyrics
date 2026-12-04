"""Revision-aware links for a local checkout, proposal CI, or main.
Immutable historical evidence URLs remain separately pinned in their own registers.
"""
import os
import subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def current_ref():
    for key in ("TEXTS_N_LYRICS_REF","GITHUB_HEAD_REF","GITHUB_REF_NAME"):
        value=os.environ.get(key)
        if value and not value.endswith("/merge"):
            return value
    def git(*args):
        return subprocess.check_output(["git",*args],cwd=ROOT,text=True,stderr=subprocess.DEVNULL).strip()
    try:
        branch=git("rev-parse","--abbrev-ref","HEAD")
        return branch if branch!="HEAD" else git("rev-parse","HEAD")
    except (OSError,subprocess.CalledProcessError):
        raise RuntimeError("Set TEXTS_N_LYRICS_REF to the checkout revision; refusing to guess main")
REF=current_ref()
REPO="https://github.com/Hybrismannen/Texts-n-Lyrics"
BLOB_BASE=REPO+"/blob/"+REF+"/"
TREE_BASE=REPO+"/tree/"+REF+"/"
RAW_BASE="https://raw.githubusercontent.com/Hybrismannen/Texts-n-Lyrics/"+REF+"/"
