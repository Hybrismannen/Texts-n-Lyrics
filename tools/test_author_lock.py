import copy
import unittest
from author_lock import data, editorial_bindings, check_editorial_blocks, check

class AuthorLockTests(unittest.TestCase):
    def setUp(self):
        self.homes=data("docs/data/work_homes.json")["works"]
        self.atlas=data("docs/data/atlas.json")
        self.bindings=data("catalog/editorial-transcript-bindings.json")
        self.baseline=data("harp/AUTHOR-LOCK-MANIFEST.json")["files"]
    def resolve(self, manifest=None, homes=None, baseline=None):
        return editorial_bindings(self.homes if homes is None else homes,
            self.atlas,self.bindings if manifest is None else manifest,
            self.baseline if baseline is None else baseline)
    def test_title_representation_is_not_identity(self):
        homes=copy.deepcopy(self.homes)
        for w in homes:
            if w["status"]=="editorial_only":w["title"]="Different display title"
        self.assertEqual(self.resolve(),self.resolve(homes=homes))
    def test_missing_duplicate_unprotected_bindings_fail(self):
        for mutation in ("missing","duplicate","unprotected"):
            bad=copy.deepcopy(self.bindings)
            baseline=copy.deepcopy(self.baseline)
            if mutation=="missing":bad["bindings"].pop()
            elif mutation=="duplicate":bad["bindings"].append(bad["bindings"][0])
            else:baseline.pop(bad["bindings"][0]["path"])
            with self.assertRaises(ValueError):self.resolve(bad,baseline=baseline)
    def test_text_drift_fails(self):
        check_editorial_blocks(["a\nb\n"],"a\nb\n","fixture")
        for blocks in ([],["a\nc\n"],["a\nb\n","extra\n"]):
            with self.assertRaises(ValueError):check_editorial_blocks(blocks,"a\nb\n","fixture")
    def test_actual_repository(self):
        check()

if __name__=="__main__":unittest.main()
