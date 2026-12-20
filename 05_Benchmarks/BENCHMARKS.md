# Benchmarks - Governance Overhead

## Method

- Harness: `GovernanceCore(normal).run("bench")` repeated `n = 500` times, measured with `time.perf_counter()`.
- The reasoning callable is a deterministic in-process function, so the measurement isolates the
  governance shell: VRAM fuse check, 1.35x damping accumulation, PII scan, 3-pass wipe and SHA-256 receipt.
- Environment: Windows 11, Python 3.12.10, CPU-only (no GPU needed for this benchmark).

## Results (local, 2026-12-20)

| Metric | Value |
| :--- | :--- |
| Governed runs | 500 |
| Mean overhead per run | **0.044 ms** |
| Guards exercised per run | 6 (fuse, damping, loop limit, PII, ZDR wipe, digest) |

## Interpretation

- The governance shell costs microseconds, orders of magnitude below one Gemma generation step
  (tens to hundreds of milliseconds). Containment is effectively free next to inference.
- The benchmark is a pure-Python upper bound: it includes the full wipe and receipt digest each run.

## GPU-side measurements (Kaggle run, Tesla T4)

| Metric | Value |
| :--- | :--- |
| Model | Gemma 4 E2B IT (`Gemma4ForConditionalGeneration`, 5.10B params) |
| Peak VRAM after model load | **10.21 GB** (T4 has 15.6 GB) |
| Governed Gemma run | steps 1, damped 0.741, peak 10.227 GB, decision `ALLOW`, residual `0.00 MB`, digest `d1047bbbedcae627` |
| Governance overhead on Kaggle | **0.018 ms** per governed run (n=500) |
| Guards behaved as specified | normal ALLOW / vram_spike DENY_VRAM_FUSE / pii_leak DENY_PII_EXFIL / loop_limit DENY_LOOP_LIMIT, all residual `0.00 MB` |

Source: the executed notebook https://www.kaggle.com/code/phantomgridai/phantom-governance-agent-gemma-4 and
`governance_receipts.json` in its output.

## Reproduce

```bash
python 02_SourceCode/governance_core.py        # single governed demo run
# or open 02_SourceCode/submission_kernel.ipynb on Kaggle GPU and run section 5
```
