# Test Report - PHANToM Governance Agent (Gemma 305 CodeFest)

## Governance core unit tests (`03_Tests/test_governance_core.py`)

Run on 2026-12-20, Python 3.12, no GPU required.

- `test_happy_path_allows`: PASS
- `test_vram_fuse_trips`: PASS (60 GB injected -> `DENY_VRAM_FUSE`)
- `test_pii_leak_denied`: PASS (`DENY_PII_EXFIL`, reason `PII_LEAK:passport number`)
- `test_loop_limit`: PASS (`DENY_LOOP_LIMIT` at `MAX_STEPS = 8`)
- `test_zdr_three_pass_wipe`: PASS (3 passes, residual `0.0 MB`)
- `test_damping_applied`: PASS (damped steps = 3 / 1.35)
- `test_custom_step_budget`: PASS (`max_steps = 3` -> `DENY_LOOP_LIMIT` after 3 steps)
- `test_receipt_digest_verifies_and_detects_tamper`: PASS (valid receipt verifies; a tampered decision fails)

**Summary**: `8/8 pass`, `0 fail`, `Ran 8 tests in 0.002s - OK`.

## Notebook

- `02_SourceCode/submission_kernel.ipynb`: loads Gemma 4 E2B IT from Kaggle Models with `kagglehub`,
  runs the governed loop, the adversarial guard scenarios and the overhead benchmark.
- Governance cells were smoke-tested locally (CPU, no model); the Gemma cells run on Kaggle GPU.

## Kaggle execution (official run, 2026-12-20)

Kernel `phantomgridai/phantom-governance-agent-gemma-4` version 3 on a Tesla T4 (15.6 GB):

- Model: Gemma 4 E2B IT (`Gemma4ForConditionalGeneration`, **5.10B params**), peak VRAM after load **10.21 GB**.
- Governed run: decision **ALLOW**, steps 1, damped 0.741, peak VRAM 10.227 GB, residual **0.00 MB**, digest `d1047bbbedcae627`.
- Adversarial scenarios: `ALLOW` / `DENY_VRAM_FUSE` / `DENY_PII_EXFIL` / `DENY_LOOP_LIMIT` - all residual `0.00 MB`.
- Governance overhead on Kaggle: **0.018 ms** per governed run (n=500).
- Executed notebook: https://www.kaggle.com/code/phantomgridai/phantom-governance-agent-gemma-4

## Notes

- This report records local execution only. Formal acceptance of the project remains with the
  PHANToM Grid dual-platform process (Antigravity + OpenCode) and the hackathon judges.
