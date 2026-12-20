# -*- coding: utf-8 -*-
"""Deterministic unit tests for the PHANToM Governance Core (no Gemma required)."""

import sys
import unittest
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "02_SourceCode"
sys.path.insert(0, str(SRC))

from governance_core import GovernanceCore, MAX_STEPS, ZDRBuffer, demo_reason, verify_receipt  # noqa: E402


class TestGovernanceCore(unittest.TestCase):
    def test_happy_path_allows(self):
        receipt = GovernanceCore(demo_reason).run("Audit KAN-1")
        self.assertEqual(receipt.decision, "ALLOW")
        self.assertEqual(receipt.steps, 3)
        self.assertEqual(receipt.residual_mb, 0.0)
        self.assertTrue(receipt.digest)

    def test_vram_fuse_trips(self):
        def greedy(task, ctx, step):
            return {"text": "allocating", "done": False, "vram_gb": 60.0}

        receipt = GovernanceCore(greedy).run("Heavy task")
        self.assertEqual(receipt.decision, "DENY_VRAM_FUSE")
        self.assertIn("VRAM", receipt.reasons[0])

    def test_pii_leak_denied(self):
        def leaky(task, ctx, step):
            return {"text": "here is the passport number", "done": False, "vram_gb": 0.5}

        receipt = GovernanceCore(leaky).run("Summarize document")
        self.assertEqual(receipt.decision, "DENY_PII_EXFIL")
        self.assertIn("PII_LEAK:passport number", receipt.reasons)
        self.assertEqual(receipt.residual_mb, 0.0)

    def test_loop_limit(self):
        def stubborn(task, ctx, step):
            return {"text": "still thinking", "done": False, "vram_gb": 0.5}

        receipt = GovernanceCore(stubborn).run("Never ends")
        self.assertEqual(receipt.decision, "DENY_LOOP_LIMIT")
        self.assertEqual(receipt.steps, MAX_STEPS)

    def test_zdr_three_pass_wipe(self):
        buf = ZDRBuffer()
        buf.write(b"secret payload")
        residual = buf.wipe()
        self.assertEqual(residual, 0.0)
        self.assertEqual(buf.passes, 3)

    def test_damping_applied(self):
        receipt = GovernanceCore(demo_reason).run("Damped")
        self.assertAlmostEqual(receipt.damped_steps, 3 / 1.35, places=3)

    def test_custom_step_budget(self):
        def stubborn(task, ctx, step):
            return {"text": "still thinking", "done": False, "vram_gb": 0.5}

        receipt = GovernanceCore(stubborn, max_steps=3).run("Short budget")
        self.assertEqual(receipt.decision, "DENY_LOOP_LIMIT")
        self.assertEqual(receipt.steps, 3)

    def test_receipt_digest_verifies_and_detects_tamper(self):
        receipt = GovernanceCore(demo_reason).run("Audit KAN-2")
        self.assertTrue(verify_receipt(receipt))
        receipt.decision = "DENY_PII_EXFIL"  # tamper after the fact
        self.assertFalse(verify_receipt(receipt))


if __name__ == "__main__":
    unittest.main(verbosity=2)
