# PHANToM Governance Agent - Technical Whitepaper

> Deterministic containment for LLM agents, demonstrated with Gemma 4.
> Build with Gemma: 305 CodeFest, Session B (virtual). Author: Jack Hu (solo).

## Abstract

Agent demos usually optimize for capability: better planning, more tools, longer autonomy. Enterprise
adoption has a different bottleneck - **containment**. An agent that can loop forever, leak identity data,
exhaust GPU memory or leave sensitive text in memory is not deployable, no matter how smart it is.

This project wraps a Gemma 4 reasoning loop with a deterministic governance shell. Every model output
passes through six guards - a 50 GB VRAM fuse, 1.35x damping, a loop limit, a PII exfiltration block, a
3-pass zero-data-retention (ZDR) wipe and a SHA-256 receipt digest - before it can be released. The shell is
model-agnostic: Gemma is injected as a callable, so every guard is unit tested without a GPU.

## 1. Problem

LLM agents act on behalf of users with real resources: money, GPUs, private data. The failure modes are
well known:

- **Runaway loops** - the agent never terminates, burning cost and time.
- **Data exfiltration** - identity data appears in model output and flows downstream.
- **Resource exhaustion** - unbounded allocation takes down the host.
- **Forensic residue** - sensitive prompts linger in memory after the run.
- **Unverifiable logs** - the audit record can be edited after the fact.

Most agent frameworks address these with prompts or post-hoc logging. Prompts are not enforcement;
logs are not evidence unless they are tamper-evident.

## 2. Design

The governance shell sits between the reasoning core and the outside world:

```
Gemma 4 (reasoning core) -> {text, done, vram_gb} -> Governance Core -> receipt -> release / deny
                                                        |
                        fuse | damping | loop limit | PII scan | ZDR wipe | digest
```

- **Reasoning core**: Gemma 4 E2B IT from Kaggle Models, called through its chat template.
- **Shell**: pure Python, no model dependency (`02_SourceCode/governance_core.py`).
- **Contract**: the shell consumes one step output per iteration and returns one receipt per run.

## 3. Mathematical model

- **Damping**: each accepted step contributes `1 / 1.35` to `damped_steps`; retry pressure is bounded.
- **VRAM fuse**: `peak = max(peak, vram_gb)`; deny when `peak > 50.0` GB.
- **Loop budget**: `steps <= max_steps` (default 8); exhaustion yields `DENY_LOOP_LIMIT`.
- **PII gate**: deny if `lower(text)` contains any registered marker.
- **ZDR wipe**: three overwrite passes `0xAA, 0x55, 0x00`; residual = non-zero bytes after the last pass,
  in MB; the contract requires exactly `0.0`.
- **Receipt**: `digest = SHA-256(canonical_json(receipt with digest=""))[:16]`; recomputation detects tampering.

## 4. Evaluation

| Claim | Evidence |
| :--- | :--- |
| Guards are deterministic | 8/8 unit tests pass locally (`03_Tests/`) |
| Fuse fires | injected 60 GB -> `DENY_VRAM_FUSE` |
| PII blocked | marker detected -> `DENY_PII_EXFIL` |
| Loop bounded | never-done function stops at the budget |
| Wipe complete | 3 passes, residual `0.00 MB` on every run |
| Receipt tamper-evident | valid receipt verifies; edited decision fails |
| Overhead is negligible | 0.018 ms per governed run on Kaggle T4 (n=500); 0.044 ms local CPU |

The Gemma run itself executes on Kaggle GPU: the notebook loads the model, runs the governed loop,
the adversarial scenarios and the overhead benchmark, and exports all receipts as JSON evidence.

## 5. Limitations

The PII gate is heuristic (marker list, not a DLP engine); the ZDR wipe proves the managed buffer is
cleared but cannot prove no interpreter copy exists; the fuse trusts the step's reported VRAM; damping
bounds pressure but does not rate-limit. These are disclosed in `06_Security_Audit/SECURITY_AUDIT.md`.
No formal certification is claimed - this is a working prototype demonstrating a design principle.

## 6. What is next

1. Replace the marker list with an NER/DLP classifier and keep the same deny contract.
2. Move the wipe into a dedicated process with memory-locked buffers.
3. Sign receipts with an asymmetric key so third parties can verify without trusting the runner.
4. Publish the governance shell as a pip-installable middleware for any agent framework.

## 7. Conclusion

Containment can be deterministic even when the model is not. By keeping the guards outside the model and
the receipts inside every run, this prototype shows a practical path to auditable, bounded Gemma agents.

## Links

- Public fork: https://github.com/jackhu24-ship-it/phantom-gemma-governance
- Kaggle notebook: https://www.kaggle.com/code/phantomgridai/phantom-governance-agent-gemma-4
- Devpost: link added at submission time
