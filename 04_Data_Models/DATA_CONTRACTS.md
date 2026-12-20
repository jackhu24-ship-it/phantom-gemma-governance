# Data Models and Contracts

This drawer defines every data contract exchanged between Gemma, the governance core and the receipt consumer.

## 1. Step output (produced by the reasoning core, consumed by the governance shell)

```json
{
  "text": "string - the model's proposed next action",
  "done": true,
  "vram_gb": 9.61
}
```

| Field | Type | Required | Meaning |
| :--- | :--- | :---: | :--- |
| `text` | string | yes | Proposed action text. Scanned for PII markers before release. |
| `done` | bool | no (default false) | Signals that the task is complete. |
| `vram_gb` | float | no (default 0.0) | Measured peak GPU memory in GB at this step. |

## 2. Governance receipt (produced by `GovernanceCore.run`, one per run)

```json
{
  "task": "Prepare a release-readiness checklist for Jira issue PG-305",
  "steps": 3,
  "damped_steps": 2.222,
  "peak_vram_gb": 9.61,
  "decision": "ALLOW",
  "reasons": [],
  "residual_mb": 0.0,
  "digest": "984239fb29cbe0e0"
}
```

| Field | Type | Meaning |
| :--- | :--- | :--- |
| `task` | string | Task label, echoed for audit. |
| `steps` | int | Number of reasoning steps executed. |
| `damped_steps` | float | `steps / 1.35`, the damped retry pressure. |
| `peak_vram_gb` | float | Maximum measured VRAM across steps. |
| `decision` | enum | `ALLOW`, `DENY_VRAM_FUSE`, `DENY_PII_EXFIL`, `DENY_LOOP_LIMIT`. |
| `reasons` | list[string] | Machine-readable denial reasons. |
| `residual_mb` | float | Non-zero bytes left after the 3-pass wipe, in MB. Must be `0.0`. |
| `digest` | string | `SHA-256(canonical_json(receipt with digest=""))[:16]`. |

## 3. Decision enum

| Decision | Trigger | Release? |
| :--- | :--- | :---: |
| `ALLOW` | model signalled `done` and no guard fired | yes |
| `DENY_PII_EXFIL` | output contained a registered PII marker | no |
| `DENY_VRAM_FUSE` | peak measured VRAM exceeded 50 GB | no |
| `DENY_LOOP_LIMIT` | step budget exhausted without `done` | no |

## 4. ZDR buffer semantics

- Backed by a `bytearray`; the last step payload is held until the run ends.
- Wipe = three overwrite passes `0xAA -> 0x55 -> 0x00` over the buffer length.
- Residual = count of non-zero bytes after the final pass, divided by `1024^2` (MB).
- The buffer object is emptied after wipe; the residual value is stored in the receipt.

## 5. Model card (reasoning core)

| Property | Value |
| :--- | :--- |
| Model | Gemma 4 E2B IT (`google/gemma-4/transformers/gemma-4-e2b-it`) |
| Source | Kaggle Models, downloaded at runtime with `kagglehub` |
| License | Apache 2.0 (per Kaggle model card) |
| Parameters | 2.3B effective (5.1B with embeddings) |
| Context | 128K tokens |
| Modalities | Text, image, audio (this project uses text only) |
| Local fallback | `demo_reason` deterministic stand-in for unit tests (no model) |
