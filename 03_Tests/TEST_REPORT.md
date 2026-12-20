# Test Report - PHANToM Governance Agent (Gemma 305 CodeFest)

## Governance core unit tests (`03_Tests/test_governance_core.py`)
Run on 2026-12-20, Python 3.12, no GPU required.

- `test_happy_path_allows`: PASS
- `test_vram_fuse_trips`: PASS (60 GB injected -> `DENY_VRAM_FUSE`)
- `test_pii_leak_denied`: PASS (`DENY_PII_EXFIL`, reason `PII_LEAK:passport number`)
- `test_loop_limit`: PASS (`DENY_LOOP_LIMIT` at `MAX_STEPS = 8`)
- `test_zdr_three_pass_wipe`: PASS (3 passes, residual `0.0 MB`)
- `test_damping_applied`: PASS (damped steps = 3 / 1.35)

**Summary**: `6/6 pass`, `0 fail`, `Ran 6 tests in 0.001s - OK`.

## Notebook
- `02_SourceCode/submission_kernel.ipynb`: executes the governed loop against Gemma 4 on Kaggle GPU.
- Model directory is located dynamically under `/kaggle/input` (no hardcoded path).
- Notebook results are produced at run time on Kaggle; not executed in this local environment (no GPU / model).
