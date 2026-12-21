import unittest
from pathlib import Path
from src.aegis import run_governance_double_check as check, run_deterministic_scan

BAD=Path("examples/bad_infra.tf").read_text()
FIXED=Path("examples/fixed_infra.tf").read_text()
class TestGate(unittest.TestCase):
    def test_scan(self):
        self.assertEqual(len(run_deterministic_scan("examples/bad_infra.tf")),2)
        self.assertEqual(run_deterministic_scan("examples/fixed_infra.tf"),[])
    def test_corrected(self):
        self.assertTrue(check(BAD,FIXED))
    def test_unchanged(self):
        self.assertFalse(check(BAD,BAD))
    def test_unrelated_changes(self):
        self.assertFalse(check(BAD,FIXED.replace("East US","West US")))
    def test_missing_resource(self):
        self.assertFalse(check(BAD,'provider "azurerm" {}'))
    def test_malformed(self):
        self.assertFalse(check(BAD,"not HCL {"))
    def test_still_insecure(self):
        self.assertFalse(check(BAD,FIXED.replace("https_traffic_only_enabled = true","https_traffic_only_enabled = false")))
