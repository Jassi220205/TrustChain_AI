
import unittest

from engine.decision_engine import make_decision


class TestDecisionEngine(unittest.TestCase):

    def setUp(self):
        self.policy = {
            "maximum_amount": 10000
        }

        self.claim = {
            "claim_id": "TC-TEST",
            "employee": "Test Employee",
            "amount": 8000,
            "manager_approved": True
        }

        self.evidence = [
            {
                "id": "E001",
                "type": "receipt_amount",
                "value": 8000,
                "source": "Test Receipt",
                "verified": True,
                "reliability": 0.95
            }
        ]

    def test_approve_valid_claim(self):
        result = make_decision(
            self.claim,
            self.evidence,
            self.policy
        )

        self.assertEqual(result["decision"], "APPROVE")

    def test_review_conflicting_evidence(self):
        evidence = [
            {
                "id": "E002",
                "type": "receipt_amount",
                "value": 7000,
                "source": "Test Receipt",
                "verified": True,
                "reliability": 0.95
            }
        ]

        result = make_decision(
            self.claim,
            evidence,
            self.policy
        )

        self.assertEqual(result["decision"], "REVIEW")

    def test_review_missing_approval(self):
        claim = self.claim.copy()
        claim["manager_approved"] = False

        result = make_decision(
            claim,
            self.evidence,
            self.policy
        )

        self.assertEqual(result["decision"], "REVIEW")

    def test_reject_excessive_claim(self):
        claim = self.claim.copy()
        claim["amount"] = 15000

        result = make_decision(
            claim,
            self.evidence,
            self.policy
        )

        self.assertEqual(result["decision"], "REJECT")

    def test_reject_with_multiple_issues(self):
        claim = self.claim.copy()
        claim["amount"] = 15000
        claim["manager_approved"] = False

        result = make_decision(
            claim,
            self.evidence,
            self.policy
        )

        self.assertEqual(result["decision"], "REJECT")


if __name__ == "__main__":
    unittest.main()
