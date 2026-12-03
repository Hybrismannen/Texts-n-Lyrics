import unittest
from extraction_forensics import classify,changes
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
if __name__=="__main__":unittest.main()
