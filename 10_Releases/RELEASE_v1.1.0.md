# Release Notes - v1.1.0

- **Project**: PHANToM Governance Agent (Gemma 4 powered)
- **Event**: Build with Gemma: 305 CodeFest, Session B (virtual)

## Added since v1.0.0

- **Fork compliance**: the project now lives in a true fork of the official starter repo
  (`HACKUNIVERSITYWORLDWIDE/starter-hackathon-project`) - required for judging eligibility.
- **Governance core v1.1**: configurable `max_steps`, `verify_receipt()` digest verification.
- **Tests**: 8/8 pass (added custom step budget and receipt tamper detection).
- **Notebook rebuilt**: Gemma 4 E2B IT loaded via `kagglehub` from Kaggle Models, governed run,
  deterministic adversarial scenarios, overhead benchmark, receipts exported to `governance_receipts.json`.
- **Drawers completed**: `04_Data_Models`, `05_Benchmarks`, `06_Security_Audit`, `07_Docs_Whitepaper`,
  demo script, Devpost write-up, submission checklist.

## Verified

- Unit tests: 8/8 pass, no GPU required.
- ZDR residual: `0.00 MB` on every governed run.
- Governance overhead: 0.044 ms per run (n=500, CPU).

## Pending

- Kaggle GPU execution record (notebook run).
- Demo video upload.
- One-Stop Form registration, Kaggle join, Devpost opt-in and final submissions (Jack).
