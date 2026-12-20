# Devpost Submission Write-up

> Paste each field into 305codefestdec2026.devpost.com and opt in to the "Build with Gemma" challenge.

## Project name

PHANToM Governance Agent

## Elevator pitch (one line)

Deterministic guardrails around Gemma 4: VRAM fuse, damping, loop limit, PII block, 3-pass ZDR wipe and a verifiable audit receipt.

## About the project

### Inspiration

Agents are getting smarter, but enterprise adoption is blocked by containment. We kept seeing the same
failure modes: an agent that loops forever, identity data slipping into an output, a notebook that
OOMs the GPU, and logs that anyone can edit afterwards. Prompts are not enforcement. We wanted guards
that are deterministic and a receipt that can be verified.

### What it does

PHANToM Governance Agent wraps a Gemma 4 reasoning loop with six guards:

- **50 GB VRAM fuse** - a hard deny when measured peak GPU memory passes the cap.
- **1.35x damping** - bounds retry pressure across accepted steps.
- **Loop limit** - the agent cannot run forever (`DENY_LOOP_LIMIT`).
- **PII exfiltration block** - identity markers never leave the run (`DENY_PII_EXFIL`).
- **3-pass ZDR wipe** - `0xAA -> 0x55 -> 0x00`, residual must be `0.00 MB`.
- **SHA-256 receipt digest** - every run ends with a tamper-evident audit record.

### How we built it

- **Reasoning core:** Gemma 4 E2B IT from Kaggle Models, loaded at runtime with `kagglehub`, called
  through its chat template with `transformers`.
- **Governance shell:** pure Python (`02_SourceCode/governance_core.py`), the LLM is an injected
  callable so every guard is unit tested without a GPU.
- **Notebook:** `02_SourceCode/submission_kernel.ipynb` - runs the governed Gemma loop, the adversarial
  scenarios, the overhead benchmark, and exports all receipts as JSON.
- **Evidence:** 8/8 unit tests, 0.018 ms governance overhead per run on Kaggle T4, `0.00 MB` residual on every run.

### How Gemma is used

Gemma 4 E2B IT is the reasoning core, not a side call: every step of the governed loop is a Gemma
generation, and every Gemma output must pass the governance gates before it can be released. The
model is loaded from Kaggle Models with `kagglehub.model_download("google/gemma-4/transformers/gemma-4-e2b-it")`.

### Challenges we ran into

- The guards had to be provable without a GPU: we made the reasoning callable injectable so adversarial
  scenarios (60 GB spike, PII leak, infinite loop) are deterministic unit tests.
- The receipt digest covers the receipt itself: we canonicalize JSON with `digest=""` before hashing,
  and verification recomputes the same canonical form - a tampered decision fails verification.
- The repo had to be a true fork of the official starter: we re-homed the project into a fork and kept
  the commit history as evidence of when the work happened.

### Accomplishments we are proud of

- Six guards, 8/8 tests, one verifiable receipt - all deterministic.
- A real Gemma 4 run on Kaggle GPU with `0.00 MB` residual and a verified digest.
- Honest security disclosure: limitations are documented instead of hidden.

### What we learned

- Containment must live outside the model: keeping the guards model-agnostic makes them testable.
- A receipt is only evidence if it is tamper-evident.
- A small, working, well-explained prototype beats a large broken one.

### What's next

1. Replace the marker list with an NER/DLP classifier.
2. Move the wipe into a dedicated process with memory-locked buffers.
3. Sign receipts with an asymmetric key for third-party verification.
4. Ship the shell as pip middleware for any agent framework.

## Built with

python, gemma, gemma-4, kagglehub, transformers, pytorch, jupyter-notebook, unittest, hashlib

## Links

- Repo (fork): https://github.com/jackhu24-ship-it/phantom-gemma-governance
- Kaggle notebook: https://www.kaggle.com/code/phantomgridai/phantom-governance-agent-gemma-4
- Demo video: https://youtu.be/mlqI1M1G3rc
