import unittest
from extraction_forensics import classify,changes,locate_blocks
class Tests(unittest.TestCase):
    def test_strict_categories(self):
        for a,b,want in [
            ("a\nb","a\nb","EXACT"),
            ("a\r\nb\n","a\nb","TERMINAL_OR_LINE_ENDING"),
            ("a  b\n\nc","a b\nc","BLANK_LINE_OR_INTRA_LINE_SPACE"),
            ("a b\nc","a\nb c","LINE_STRUCTURE_OR_WRAP"),
            ("ab c","a b c","TOKEN_BOUNDARY_WHITESPACE"),
            ("a—b","a-b","TYPOGRAPHIC_VARIANTS"),
            ("a! b","a b","PUNCTUATION_DIFFERENCE"),
            ("A b","a b","CASE_DIFFERENCE"),
            ("a 12","a 13","LEXICAL_OR_OTHER_CONTENT_DIFFERENCE"),
            ("I can","I cannot","LEXICAL_OR_OTHER_CONTENT_DIFFERENCE"),
        ]:
            with self.subTest(a=a,b=b):self.assertEqual(classify(a,b),want)
    def test_edit_counts(self):
        r=changes("one two three","one four three")
        self.assertEqual(r["edit_counts"]["replace_blocks"],1)
        self.assertEqual(r["edit_counts"]["source_tokens_affected"],1)
        self.assertNotEqual(r["lexeme_sequence_similarity"],1)
    def test_duplicate_prefix_and_positions(self):
        r=locate_blocks("one two three","one two one two three")
        self.assertEqual(len(r),1)
        self.assertEqual(r[0]["operation"],"insert")
        self.assertTrue(r[0]["equals_other_prefix"])
        self.assertEqual(r[0]["identical_sequence_occurrences_in_other"],1)
        r=locate_blocks("one two three","one three")
        self.assertEqual(r[0]["operation"],"delete")
        self.assertFalse(r[0]["at_source_start"])
        self.assertFalse(r[0]["at_source_end"])
if __name__=="__main__":unittest.main()
