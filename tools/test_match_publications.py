import unittest
from match_publications import search

class SearchTest(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {"name":"A","region":"US","genres":["poetry"],"editorial_focus":"experimental poetry","evidence_level":"primary_profile"},
            {"name":"B","region":"UK","genres":["essay"],"editorial_focus":"politics","evidence_level":"discovered"},
            {"name":"C","region":"US","genres":["poetry"],"editorial_focus":"experimental writing","evidence_level":"discovered"}
        ]
    def test_genre(self):
        self.assertEqual([x["name"] for x in search(self.rows, "poetry")], ["A","C"])
    def test_primary(self):
        self.assertEqual([x["name"] for x in search(self.rows, primary=True)], ["A"])
    def test_all_terms(self):
        self.assertEqual([x["name"] for x in search(self.rows, query="experimental poetry")], ["A","C"])
    def test_no_match(self):
        self.assertEqual(search(self.rows, "drama"), [])

if __name__ == "__main__":
    unittest.main()
