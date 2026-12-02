import unittest
from datetime import date
from private_submission_gate import evaluate
from publication_intelligence import REQUIRED
class GateTests(unittest.TestCase):
    def fixture(self):
        return {"work_version_id":"fixture-v1","route_id":"fixture-route","call_id":None,"public_exposure":"not_public_confirmed","author_approval_receipt":{"work_version_id":"fixture-v1","route_id":"fixture-route","call_id":None,"decision":"APPROVED","reference":"fixture-only","reviewed_on":"2026-12-01"},"evidence_receipts":[{"field":k,"work_version_id":"fixture-v1","route_id":"fixture-route","call_id":None,"source":"fixture","locator":"fixture","reviewer":"fixture","primary_live":True,"observed_at":"2026-12-01","valid_until":"2026-12-03","result":"pass"} for k in REQUIRED]}
    def test_gate(self):
        now=date(2026,12,2);c=self.fixture()
        self.assertEqual(evaluate(c,now),"READY")
        self.assertEqual(evaluate(c,date(2026,12,4)),"HOLD")
        c["author_approval_receipt"]["work_version_id"]="other"
        self.assertEqual(evaluate(c,now),"HOLD")
        c=self.fixture();c["evidence_receipts"][0]["primary_live"]=False
        self.assertEqual(evaluate(c,now),"HOLD")
        c=self.fixture();c["evidence_receipts"].append(c["evidence_receipts"][0])
        self.assertEqual(evaluate(c,now),"HOLD")
        c=self.fixture();next(e for e in c["evidence_receipts"] if e["field"]=="route_open")["result"]="closed"
        self.assertEqual(evaluate(c,now),"NOT_AVAILABLE")
    def test_scope_and_exposure(self):
        now=date(2026,12,2);c=self.fixture()
        c["evidence_receipts"][0]["route_id"]="other"
        self.assertEqual(evaluate(c,now),"HOLD")
        c=self.fixture();c["call_id"]="different-call"
        self.assertEqual(evaluate(c,now),"HOLD")
        c=self.fixture();c["public_exposure"]="unknown"
        self.assertEqual(evaluate(c,now),"HOLD")
        c=self.fixture();c["public_exposure"]="public_or_performed"
        self.assertEqual(evaluate(c,now),"HOLD")
        next(e for e in c["evidence_receipts"] if e["field"]=="prior_publication")["publisher_exception_reference"]="synthetic-publisher-approval"
        self.assertEqual(evaluate(c,now),"READY")
if __name__=="__main__":unittest.main()
