import unittest
from publication_intelligence import read,REG,TAX,BRIDGE,VIEW,validate,build_bridge,build_view,suggestions,clearance,REQUIRED
class LibraryTests(unittest.TestCase):
    def setUp(self):
        self.r=read(REG);self.tax=read(TAX);self.wb=build_bridge(self.tax);self.view=build_view(self.r,self.wb,self.tax)
    def test_registry(self):self.assertTrue(validate(self.r,self.tax))
    def test_generated_views(self):
        self.assertEqual(self.wb,read(BRIDGE));self.assertEqual(self.view,read(VIEW))
    def test_live_status_requires_evidence(self):
        import copy
        bad=copy.deepcopy(self.r)
        if bad["routes"]:
            bad["routes"][0]["live_status"]="live_verified"
            with self.assertRaises(ValueError):validate(bad,self.tax)
    def test_gate(self):
        checks=dict.fromkeys(REQUIRED,"pass")
        self.assertEqual(clearance(checks),"HOLD")
        self.assertEqual(clearance(checks,True,True,True),"READY")
        for field in REQUIRED:
            self.assertEqual(clearance({**checks,field:"unknown"},True,True,True),"HOLD")
            self.assertEqual(clearance({**checks,field:"fail"},True,True,True),"INELIGIBLE")
        self.assertEqual(clearance({**checks,"route_open":"closed"},True,True,True),"NOT_AVAILABLE")
    def test_no_false_lyric_match(self):
        work={"source_status":"source_available","form_suggestions":["song_lyric"],"theme_suggestions":[]}
        pub={"id":"test","name":"Test","genres":["poetry"],"tags":[],"level":"declared_primary"}
        self.assertEqual(suggestions(work,[pub],self.tax),[])
    def test_missing_original(self):
        work={"source_status":"awaiting_original","form_suggestions":["poetry"],"theme_suggestions":[]}
        self.assertEqual(suggestions(work,self.view["publications"],self.tax),[])
    def test_canonical_join(self):
        w=next(x for x in self.wb["works"] if x["work_id"]=="W-2c1dfb33f0ab")
        self.assertIn("poetry",w["form_suggestions"])
        self.assertTrue(w["classification_basis"]["path"].startswith("readable/"))
        self.assertFalse(w["author_confirmed"])
    def test_discovery_only(self):
        results=[x for w in self.wb["works"] for x in suggestions(w,self.view["publications"],self.tax)]
        self.assertTrue(results)
        self.assertTrue(all(x["status"]=="HOLD" for x in results))
if __name__=="__main__":unittest.main()
