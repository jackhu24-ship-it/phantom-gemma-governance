# Security Audit - PHANToM Governance Agent

Scope: the governance shell around the Gemma 4 reasoning call. The model weights are treated as read-only
assets from Kaggle Models; the threats considered here are about what an agent can do to the user's
resources, data and audit trail.

## 1. Threat model

| # | Threat | Vector | Impact | Control | Verified by |
| :---: | :--- | :--- | :--- | :--- | :--- |
| T1 | PII exfiltration | model output carries identity markers to a downstream sink | data leak | marker scan before release (`DENY_PII_EXFIL`) | `test_pii_leak_denied` |
| T2 | Runaway loop | agent never signals `done` | cost / time exhaustion | step budget (`DENY_LOOP_LIMIT`) | `test_loop_limit`, `test_custom_step_budget` |
| T3 | VRAM exhaustion | model or step allocates beyond the cap | GPU OOM, host instability | 50 GB hard fuse (`DENY_VRAM_FUSE`) | `test_vram_fuse_trips` |
| T4 | Residual data | sensitive step text stays in process memory | forensic leak | 3-pass overwrite `0xAA -> 0x55 -> 0x00`, residual must be `0.00 MB` | `test_zdr_three_pass_wipe` |
| T5 | Receipt tampering | post-hoc edit of the audit record | false audit trail | SHA-256 digest over canonical JSON | `test_receipt_digest_verifies_and_detects_tamper` |
| T6 | Retry pressure | repeated retries amplify resource use | cost blowup | 1.35x damping per accepted step | `test_damping_applied` |

## 2. Controls

- **Fail-closed**: any guard that fires ends the run with a `DENY_*` decision; nothing is released.
- **Deterministic**: guards are pure functions of step outputs, so the same transcript yields the same receipt.
- **Audit-first**: every run - allowed or denied - produces a receipt with a verifiable digest.
- **Least privilege**: the notebook only reads model weights and writes its own receipt file to `/kaggle/working`.

## 3. Known limitations (honest disclosure)

1. **PII detection is heuristic**: a fixed marker list catches registered patterns only; it is not a full
   NER/DLP engine. It is a demonstrable gate, not a compliance-grade filter.
2. **ZDR wipe is best-effort over a Python buffer**: the overwrite proves the buffer's contents are cleared,
   but Python does not guarantee that no copies exist elsewhere in the interpreter or GPU memory.
3. **VRAM fuse relies on the measurement supplied by the step**: the notebook supplies
   `torch.cuda.max_memory_allocated()`, but a malicious step could under-report. The adversarial scenario tests
   inject values directly to prove the fuse logic.
4. **Damping is a pressure bound, not a rate limiter**: it shapes the receipt, it does not sleep.
5. **No egress control of the host**: the governance path performs no network calls, but the notebook itself
   downloads the model via `kagglehub` before the governed loop starts.

## 4. Posture summary

| Area | Status |
| :--- | :--- |
| Fail-closed decisions | implemented, tested |
| Audit receipt + digest | implemented, tested |
| PII gate | heuristic, tested |
| ZDR wipe | buffer-level, tested (0.00 MB) |
| Formal certification | not claimed - hackathon prototype |
