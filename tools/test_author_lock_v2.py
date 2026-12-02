import copy,json,subprocess,tempfile,unittest
from pathlib import Path
from author_lock_v2 import blob,changes,controlled,git_tree,manifest_map,tree_map,verify_inventory,worktree,MANIFEST
from author_lock_review import decision,OWNER_ID,OWNER_LOGIN,REPO
H="a"*40;B="b"*40
def item(path,text):return [path,"100644",blob(text.encode())]
def fixture():
    entries=[item("originals/poem.txt","a\nb\n"),item("readable/poem.txt","a\nb\n"),item("wiki/hem/poem.md","# Titel\n\ntext\n"),item("docs/data/work_homes.json",'{"works":[{"id":"W-1","title":"Titel"}]}')]
    return {"schema_version":"2.0","git_object_format":"sha1","baseline_commit":B,"entries":entries},{"files":{p:h for p,m,h in entries if p.startswith(("originals/","readable/"))}}
class Inventory(unittest.TestCase):
    def setUp(self):
        self.m,self.l=fixture();self.actual=manifest_map(self.m)
    def test_baseline(self):self.assertEqual(verify_inventory(self.m,self.l,self.actual),4)
    def test_source_punctuation(self):
        self.actual["originals/poem.txt"]=("100644",blob(b"a!\nb\n"))
        with self.assertRaises(ValueError):verify_inventory(self.m,self.l,self.actual)
    def test_linebreak(self):
        self.actual["readable/poem.txt"]=("100644",blob(b"a b\n"))
        with self.assertRaises(ValueError):verify_inventory(self.m,self.l,self.actual)
    def test_title(self):
        self.actual["wiki/hem/poem.md"]=("100644",blob(b"# Another title\n\ntext\n"))
        with self.assertRaises(ValueError):verify_inventory(self.m,self.l,self.actual)
    def test_registry(self):
        self.actual["docs/data/work_homes.json"]=("100644",blob(b'{"works":[]}'))
        with self.assertRaises(ValueError):verify_inventory(self.m,self.l,self.actual)
    def test_delete(self):
        del self.actual["wiki/hem/poem.md"]
        with self.assertRaises(ValueError):verify_inventory(self.m,self.l,self.actual)
    def test_add(self):
        self.actual["wiki/hem/fake.md"]=("100644",blob(b"Fake"))
        with self.assertRaises(ValueError):verify_inventory(self.m,self.l,self.actual)
    def test_mode(self):
        self.actual["wiki/hem/poem.md"]=("100755",self.actual["wiki/hem/poem.md"][1])
        with self.assertRaises(ValueError):verify_inventory(self.m,self.l,self.actual)
    def test_symlink_tree(self):
        with self.assertRaises(ValueError):tree_map([{"path":"originals/a","mode":"120000","sha":H,"type":"blob"}])
    def test_duplicate_manifest(self):
        self.m["entries"].append(self.m["entries"][0])
        with self.assertRaises(ValueError):manifest_map(self.m)
    def test_rebaseline_disagreement(self):
        self.m["entries"][0][2]=H
        with self.assertRaises(ValueError):verify_inventory(self.m,self.l,self.actual)
    def test_simultaneous_rebaseline_detected_against_base(self):
        old=copy.deepcopy(self.actual);new=copy.deepcopy(old)
        new["originals/poem.txt"]=("100644",H)
        old[MANIFEST]=("100644",B);new[MANIFEST]=("100644",H)
        self.assertEqual({x["path"] for x in changes(old,new)},{"originals/poem.txt",MANIFEST})
    def test_control_paths(self):
        for p in (MANIFEST,".github/workflows/author-lock.yml",".github/CODEOWNERS","tools/author_lock_v2.py","AUTHOR-LOCK.md","docs/assets/app.js"):
            self.assertTrue(controlled(p))
    def test_real_git_worktree(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            def run(*a):return subprocess.check_output(["git","-C",d,*a],stderr=subprocess.DEVNULL)
            run("init","-q");run("config","user.email","fixture@example.invalid");run("config","user.name","Fixture")
            p=root/"originals/poem.txt";p.parent.mkdir();p.write_bytes(b"a\nb\n")
            run("add",".");run("commit","-qm","fixture")
            head=run("rev-parse","HEAD").decode().strip()
            self.assertEqual(git_tree(root,head),worktree(root))
            p.write_bytes(b"a!\nb\n")
            self.assertEqual(len(changes(git_tree(root,head),worktree(root))),1)
class Review(unittest.TestCase):
    def setUp(self):
        self.pr={"state":"open","user":{"id":42},"head":{"sha":H},"base":{"sha":B,"ref":"main","repo":{"full_name":REPO}}}
        self.r={"id":1,"user":{"id":OWNER_ID,"login":OWNER_LOGIN},"state":"APPROVED","commit_id":H,"body":f"AUTHOR-APPROVE {H} BASE {B}"}
    def test_valid(self):self.assertEqual(decision(self.pr,[self.r],B),(H,B))
    def test_missing(self):
        with self.assertRaises(ValueError):decision(self.pr,[],B)
    def test_wrong_user(self):
        self.r["user"]["id"]=77
        with self.assertRaises(ValueError):decision(self.pr,[self.r],B)
    def test_self_proposal(self):
        self.pr["user"]["id"]=OWNER_ID
        with self.assertRaises(ValueError):decision(self.pr,[self.r],B)
    def test_stale_head(self):
        self.pr["head"]["sha"]="c"*40
        with self.assertRaises(ValueError):decision(self.pr,[self.r],B)
    def test_stale_base(self):
        with self.assertRaises(ValueError):decision(self.pr,[self.r],"c"*40)
    def test_generic_approval(self):
        self.r["body"]="Approved"
        with self.assertRaises(ValueError):decision(self.pr,[self.r],B)
    def test_dismissed(self):
        self.r["state"]="DISMISSED"
        with self.assertRaises(ValueError):decision(self.pr,[self.r],B)
    def test_revoked_after_approval(self):
        other={**self.r,"id":2,"state":"CHANGES_REQUESTED"}
        with self.assertRaises(ValueError):decision(self.pr,[self.r,other],B)
    def test_order(self):
        other={**self.r,"id":0,"state":"CHANGES_REQUESTED"}
        self.assertEqual(decision(self.pr,[self.r,other],B),(H,B))
if __name__=="__main__":unittest.main(verbosity=2)
