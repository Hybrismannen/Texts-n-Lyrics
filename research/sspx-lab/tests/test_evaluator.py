import sys
import unittest
from pathlib import Path
import json
from copy import deepcopy
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from evaluate import score
from contracts import validate_cases, validate_split, validate_adapter_output

class LabTests(unittest.TestCase):
    def setUp(self):
        self.g = json.loads((ROOT/"fixtures/gold.json").read_text())
        self.p = json.loads((ROOT/"fixtures/predictions.json").read_text())
    def test_isolated_dimensions(self):
        s = score(self.g,self.p)
        self.assertEqual(len(s),10)
        self.assertEqual(s["D1"]["f1"],1)
        self.assertEqual(s["D3"]["sensitivity"],0)
        self.assertEqual(s["D3"]["coverage"],0.5)
        self.assertIsNone(s["D9"]["coverage"])
    def test_missing_case(self):
        with self.assertRaises(ValueError): score(self.g,self.p[:1])
    def test_duplicate_case(self):
        with self.assertRaises(ValueError): score(self.g,self.p+[self.p[0]])
    def test_missing_dimension(self):
        del self.p[0]["probabilities"]["D4"]
        with self.assertRaises(ValueError): score(self.g,self.p)
    def test_bad_probability(self):
        self.p[0]["probabilities"]["D1"]=float("nan")
        with self.assertRaises(ValueError): score(self.g,self.p)
    def test_unknown_not_negative(self):
        s=score(self.g,self.p)
        self.assertEqual(s["D9"]["unknown_gold"],2)
        self.assertEqual(s["D9"]["negative"],0)
    def test_text_audio_gate(self):
        self.p[0]["probabilities"]["D9"]=0.9
        with self.assertRaises(ValueError): validate_cases(self.g,self.p)
    def test_split_group(self):
        a=dict(split="DEV",work_family="w",document_id="a")
        b=dict(split="LOCKED_TEST",work_family="w",document_id="b")
        with self.assertRaises(ValueError): validate_split([a,b])
    def test_author_leakage(self):
        a=dict(split="DEV",work_family="w1",document_id="a",external_author="x")
        b=dict(split="LOCKED_TEST",work_family="w2",document_id="b",external_author="x")
        with self.assertRaises(ValueError): validate_split([a,b])
    def test_valid_split(self):
        self.assertTrue(validate_split([dict(split="DEV",work_family="w1",document_id="a"),dict(split="LOCKED_TEST",work_family="w2",document_id="b")]))
    def test_adapter_abstain(self):
        self.assertTrue(validate_adapter_output("D9",dict(probability=None,revision="test",abstention_reason="no audio"),"text"))
    def test_adapter_evidence(self):
        with self.assertRaises(ValueError): validate_adapter_output("D1",dict(probability=.8,revision="test"),"text")
if __name__ == "__main__":
    unittest.main()
