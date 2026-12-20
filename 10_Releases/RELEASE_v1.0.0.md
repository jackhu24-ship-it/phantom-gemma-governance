# Release Notes - v1.0.0

- **Project**: PHANToM Governance Agent (Gemma 4 powered)
- **Event**: Build with Gemma: 305 CodeFest, Session B (virtual)
- **Highlights**:
  - Deterministic governance core: 50 GB VRAM fuse, 1.35x damping, loop limit, PII exfiltration block.
  - 3-pass ZDR wipe (`0xAA -> 0x55 -> 0x00`) with verified `0.00 MB` residual.
  - SHA-256 receipt digest for every governed run.
  - Kaggle notebook with dynamic Gemma 4 model discovery.
- **Tests**: 6/6 governance tests PASS.
- **Status**: package complete, Kaggle run pending GPU session.
