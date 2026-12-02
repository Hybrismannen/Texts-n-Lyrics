import unittest
from author_lock import editorial_source, EDITORIAL_BINDINGS

class EditorialBindingTests(unittest.TestCase):
    def test_title_variants_do_not_change_source_identity(self):
        for wid, path in EDITORIAL_BINDINGS.items():
            w={"id":wid,"title":"Display title – variant"}
            a={"editorial_transcriptions":[{"path":path,"title":"Different - title"}]}
            self.assertEqual(editorial_source(w,a,{path:"hash"}),path)
    def test_unknown_id_fails(self):
        with self.assertRaises(ValueError):
            editorial_source({"id":"unknown"},{"editorial_transcriptions":[]},{})
    def test_missing_or_duplicate_source_fails(self):
        wid,path=next(iter(EDITORIAL_BINDINGS.items()))
        w={"id":wid}
        for a,b in [({"editorial_transcriptions":[]},{path:"hash"}),({"editorial_transcriptions":[{"path":path},{"path":path}]},{path:"hash"}),({"editorial_transcriptions":[{"path":path}]},{})]:
            with self.assertRaises(ValueError): editorial_source(w,a,b)
if __name__=="__main__": unittest.main()
