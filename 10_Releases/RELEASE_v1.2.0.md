# Release Notes - v1.2.0

- **Project**: PHANToM Governance Agent (Gemma 4 powered)
- **Event**: Build with Gemma: 305 CodeFest, Session B (virtual)

## Added since v1.1.0

- **Executed Kaggle evidence**: the notebook ran end to end on a Tesla T4 with Gemma 4 E2B IT
  (5.10B params) from Kaggle Models.
  - Peak VRAM after model load: 10.21 GB (T4 has 15.6 GB).
  - Governed run: `ALLOW`, steps 1, damped 0.741, peak 10.227 GB, residual `0.00 MB`,
    receipt digest `d1047bbbedcae627`.
  - Adversarial guards: `ALLOW` / `DENY_VRAM_FUSE` / `DENY_PII_EXFIL` / `DENY_LOOP_LIMIT`,
    every run with `0.00 MB` residual.
  - Governance overhead: **0.018 ms** per governed run (n=500).
- **Pitch deck** (8 slides, PPTX + PDF) and a narrated 1080p demo video.
- **Notebook loader** now reads the attached model from `/kaggle/input` first (batch-safe) and only
  falls back to `kagglehub.model_download` in interactive sessions.

## Verified

- Executed notebook: https://www.kaggle.com/code/phantomgridai/phantom-governance-agent-gemma-4
- Unit tests: 8/8 pass (local, no GPU).
- ZDR residual: `0.00 MB` on every run.

## Pending

- One-Stop Form registration, Kaggle join, Devpost opt-in and final submissions (Jack).

## Demo video

- https://youtu.be/mlqI1M1G3rc (1440P, 104 s)
