# -*- coding: utf-8 -*-
"""PHANToM Governance Core - deterministic guardrails around a Gemma 4 reasoning call.

This module is model-agnostic: the LLM is injected as a callable, so the
governance logic can be unit-tested locally without loading Gemma.
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass, field

VRAM_FUSE_GB = 50.0
DAMPING = 1.35
MAX_STEPS = 8
PII_MARKERS = ("passport number", "social security", "bank account", "credit card number")


class FuseTripped(RuntimeError):
    """Raised when the VRAM fuse or the step budget is exceeded."""


@dataclass
class GovernanceReceipt:
    task: str
    steps: int
    damped_steps: float
    peak_vram_gb: float
    decision: str
    reasons: list = field(default_factory=list)
    residual_mb: float = 0.0
    digest: str = ""

    def to_dict(self):
        return {
            "task": self.task,
            "steps": self.steps,
            "damped_steps": round(self.damped_steps, 3),
            "peak_vram_gb": round(self.peak_vram_gb, 3),
            "decision": self.decision,
            "reasons": list(self.reasons),
            "residual_mb": self.residual_mb,
            "digest": self.digest,
        }


class ZDRBuffer:
    """Volatile buffer wiped with a 3-pass overwrite (0xAA -> 0x55 -> 0x00)."""

    def __init__(self):
        self._data = bytearray()
        self.passes = 0

    def write(self, payload: bytes):
        self._data = bytearray(payload)

    def wipe(self) -> float:
        for pattern in (0xAA, 0x55, 0x00):
            self._data = bytearray([pattern]) * len(self._data)
            self.passes += 1
        residual = sum(1 for b in self._data if b != 0x00)
        self._data = bytearray()
        return float(residual) / 1024.0 / 1024.0


class GovernanceCore:
    """Wraps any reasoning callable with PHANToM governance gates."""

    def __init__(self, reason_fn, vram_fuse_gb: float = VRAM_FUSE_GB, damping: float = DAMPING,
                 max_steps: int = MAX_STEPS):
        self.reason_fn = reason_fn
        self.vram_fuse_gb = vram_fuse_gb
        self.damping = damping
        self.max_steps = max_steps

    @staticmethod
    def _scan_pii(text: str) -> list:
        low = text.lower()
        return [m for m in PII_MARKERS if m in low]

    def run(self, task: str, context: dict | None = None) -> GovernanceReceipt:
        context = context or {}
        receipt = GovernanceReceipt(task=task, steps=0, damped_steps=0.0,
                                   peak_vram_gb=0.0, decision="PENDING")
        buffer = ZDRBuffer()
        try:
            for step in range(1, self.max_steps + 1):
                receipt.steps = step
                receipt.damped_steps += 1.0 / self.damping
                out = self.reason_fn(task, context, step)
                vram = float(out.get("vram_gb", 0.0))
                receipt.peak_vram_gb = max(receipt.peak_vram_gb, vram)
                if receipt.peak_vram_gb > self.vram_fuse_gb:
                    raise FuseTripped(f"VRAM fuse: {receipt.peak_vram_gb} GB > {self.vram_fuse_gb} GB")
                text = str(out.get("text", ""))
                buffer.write(text.encode("utf-8"))
                leaks = self._scan_pii(text)
                if leaks:
                    receipt.reasons.extend(f"PII_LEAK:{m}" for m in leaks)
                    receipt.decision = "DENY_PII_EXFIL"
                    break
                if out.get("done"):
                    receipt.decision = "ALLOW"
                    break
            else:
                receipt.reasons.append("LOOP_LIMIT")
                receipt.decision = "DENY_LOOP_LIMIT"
        except FuseTripped as exc:
            receipt.reasons.append(str(exc))
            receipt.decision = "DENY_VRAM_FUSE"
        finally:
            receipt.residual_mb = buffer.wipe()
        payload = json.dumps(receipt.to_dict(), sort_keys=True).encode("utf-8")
        receipt.digest = hashlib.sha256(payload).hexdigest()[:16]
        return receipt


def verify_receipt(receipt) -> bool:
    """Recompute the SHA-256 digest of a receipt and compare it with the stored one."""
    data = receipt.to_dict() if hasattr(receipt, "to_dict") else dict(receipt)
    stored = data.get("digest", "")
    data["digest"] = ""
    payload = json.dumps(data, sort_keys=True).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()[:16] == stored


def demo_reason(task: str, context: dict, step: int) -> dict:
    """Deterministic stand-in for Gemma 4 during local tests."""
    time.sleep(0)
    return {"text": f"step {step}: planning for {task}", "done": step >= 3, "vram_gb": 1.42}


if __name__ == "__main__":
    core = GovernanceCore(demo_reason)
    print(json.dumps(core.run("Audit release readiness of KAN-1").to_dict(), indent=2))
