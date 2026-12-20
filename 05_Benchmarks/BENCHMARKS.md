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

## GPU-side measurements (Kaggle run)

| Metric | Value |
| :--- | :--- |
| Peak VRAM after model load | see notebook output (`peak vram after load`) |
| Governed Gemma run | see notebook cell 3 receipt (`steps`, `peak_vram_gb`, `residual_mb`) |

The notebook prints these values on every run; this table is updated from the official Kaggle execution.

## Reproduce

```bash
python 02_SourceCode/governance_core.py        # single governed demo run
# or open 02_SourceCode/submission_kernel.ipynb on Kaggle GPU and run section 5
```
