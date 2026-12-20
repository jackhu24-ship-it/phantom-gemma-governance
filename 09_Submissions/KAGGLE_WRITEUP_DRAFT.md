# PHANToM Governance Agent - Deterministic Guardrails Around Gemma 4

**Build with Gemma: 305 CodeFest - Session B (virtual) | Kaggle Writeup Draft**

## Session

Session B (virtual) - Build with Gemma track.

## Project name + one-line summary

**PHANToM Governance Agent** - deterministic containment for Gemma 4 agents: VRAM fuse, damping, loop limit, PII block, 3-pass ZDR wipe and a verifiable audit receipt.

## Problem

AI agents acting for users can loop forever, leak sensitive identity data, or run away with GPU memory. Most agent demos show intelligence but not *containment*. For regulated workflows the missing piece is a deterministic governance layer that can prove what the agent did and that nothing sensitive remained.

## Solution

This project wraps a **Gemma 4** reasoning loop with the PHANToM governance core:

| Guard | Mechanism |
| :--- | :--- |
| VRAM fuse | hard stop above **50 GB** (`torch.cuda.max_memory_allocated`) |
| Damping | **1.35x** step damping to bound retry pressure |
| Loop limit | maximum steps per task, then `DENY_LOOP_LIMIT` |
| PII exfiltration block | raw identity markers are never emitted (`DENY_PII_EXFIL`) |
| ZDR wipe | 3-pass overwrite (`0xAA -> 0x55 -> 0x00`), residual **0.00 MB** |
| Audit receipt | SHA-256 digest of the full decision record, verifiable and tamper-evident |

The governance logic is model-agnostic pure Python and is unit tested **without** loading the model, so guard behavior is reproducible: `03_Tests/test_governance_core.py` -> **8/8 pass** (happy path, VRAM fuse, PII leak, loop limit, ZDR wipe, damping, custom step budget, receipt tamper detection).

## Gemma usage

Gemma 4 E2B IT is the reasoning core inside the governed loop, loaded from Kaggle Models with
`kagglehub.model_download("google/gemma-4/transformers/gemma-4-e2b-it")` and called through its chat template.
Each step prompts the model for one short concrete action, and the governance layer decides whether the
output may proceed, must be blocked, or the loop must stop. Gemma is not a side call: every governed step is
a Gemma generation.

## Why it matters

Enterprises can adopt an agent only if they can bound it. This demo shows a Gemma-powered agent that is
auditable by construction: every run ends with a deterministic receipt, a bounded memory footprint, and a
verified zero-residual wipe.

## Reproducibility

- Public repository (fork of the official starter): https://github.com/jackhu24-ship-it/phantom-gemma-governance
- Notebook (public Kaggle notebook, executed on T4): https://www.kaggle.com/code/phantomgridai/phantom-governance-agent-gemma-4
- Executed evidence: Gemma 4 E2B IT (5.10B params), peak VRAM 10.21 GB, decision `ALLOW`, residual `0.00 MB`, digest `d1047bbbedcae627`, governance overhead 0.018 ms/run.
- Tests: `python 03_Tests/test_governance_core.py` -> 8/8 pass
- Devpost project: link added at submission time
- Demo video: https://youtu.be/mlqI1M1G3rc
