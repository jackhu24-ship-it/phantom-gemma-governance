# Architecture & Mathematical Model - PHANToM Governance Agent

> Gemma 305 CodeFest (Session B) | Forge-free: runs in a Kaggle notebook on GPU.
> Four diagrams and one table live beside this file: `01_system_topology.mmd`,
> `02_sequence_flow.mmd`, `03_state_machine.mmd`, `04_security_boundary.mmd`,
> `table1_resource_defense_matrix.csv`.

## 1. System

- **Reasoning core**: Gemma 4 loaded from a dynamically discovered `/kaggle/input` directory.
- **Governance shell**: pure Python (`02_SourceCode/governance_core.py`), model-agnostic.
- **Contract**: the shell receives `{text, done, vram_gb}` per step and returns a receipt
  `{task, steps, damped_steps, peak_vram_gb, decision, reasons, residual_mb, digest}`.

## 2. Mathematical model

- **Damping**: each accepted step contributes `1 / 1.35` to `damped_steps`, bounding retry pressure.
- **VRAM fuse**: `peak_vram = max(peak_vram, vram_gb)`; deny if `peak_vram > 50.0`.
- **Loop budget**: `steps <= MAX_STEPS`; on exhaustion `decision = DENY_LOOP_LIMIT`.
- **PII gate**: deny if the output contains any registered marker (case-insensitive).
- **ZDR**: three overwrite passes `0xAA, 0x55, 0x00`; residual is the count of non-zero bytes
  after the final pass divided by `1024^2` (must be exactly `0.0`).
- **Receipt**: `digest = SHA-256(canonical_json(receipt))[:16]`.

## 3. Determinism

All guards are pure functions of the step outputs; the same transcript always yields the same
decision and digest. Model sampling is the only stochastic part, and it is confined to the
reasoning core behind the governance shell.
