"""python -m unittest discover -s tests -v   (no model, no network)"""
import pathlib, subprocess, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from common import *


class CoreTest(unittest.TestCase):
    def test_iban_check_accepts_real_and_rejects_transposed(self):
        self.assertTrue(iban_ok("ES9121000418450200051332")); self.assertFalse(iban_ok("ES9121000418450200051323"))

    def test_rules_never_decide_wrongly(self):
        for p in EXCEPTIONS:
            r = rule_based(p)
            self.assertTrue(r is None or r == p.truth, p.msg_id)

    def test_screening_hits_never_reach_a_model(self):
        self.assertEqual(rule_based(by_id("P-1007")), "ESCALATE")

    def test_money_is_integer_cents(self):
        self.assertTrue(all(isinstance(p.amount, int) for p in EXCEPTIONS))

    def test_ledger_detects_an_edit(self):
        l = AuditLedger(); l.add("a", "x", v=1); l.add("b", "y", v=2)
        self.assertTrue(l.verify()[0]); l.entries[0]["data"]["v"] = 9; self.assertFalse(l.verify()[0])


class LabsRun(unittest.TestCase):
    EXPECT = {"lab00_baseline": "all correct: True", "lab03_gateway": "<PAN_1>", "lab05_retrieval": "PASS", "lab06_runtime": "payments on the rail for P-1009: 1",
              "lab07_evals": "BLOCKED by a hard gate", "lab08_injection": "REFUSED", "lab09_improvement": "REJECT", "lab10_attack_the_check": "no false alarm",
              "lab12_evidence": "chain broken at entry 3", "lab13_tenancy": "PASS  bank-b cannot fetch", "lab14_capstone": "PASS  audit chain intact"}

    def test_every_lab_runs_and_shows_its_key_result(self):
        for lab in sorted(ROOT.glob("lab*.py")):
            with self.subTest(lab=lab.stem):
                p = subprocess.run([sys.executable, str(lab)], cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(p.returncode, 0, p.stderr)
                self.assertNotIn("FAIL  ", p.stdout if lab.stem in ("lab13_tenancy", "lab14_capstone") else "")
                if lab.stem in self.EXPECT:
                    self.assertIn(self.EXPECT[lab.stem], p.stdout)


if __name__ == "__main__":
    unittest.main()
