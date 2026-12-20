# PHANToM Governance Agent

> **Deterministic guardrails around Gemma 4** - VRAM fuse, damping, loop limit, PII block and ZDR wipe.
> Build with Gemma: 305 CodeFest (Session B, virtual) | Deadline 2026-12-31 23:45 ET

![PHANToM Governance Agent cover](08_Media_Demo/cover_16x9.png)

---

## Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Architecture](#architecture)
- [How It Works](#how-it-works)
- [Quick Start](#quick-start)
- [Repository Structure (10-Drawer Standard)](#repository-structure-10-drawer-standard)
- [Verification & Evidence](#verification--evidence)
- [Security & Compliance](#security--compliance)
- [Submission & Links](#submission--links)
- [Roadmap](#roadmap)
- [Credits](#credits)

---

## Overview

AI agents acting for users can loop forever, leak identity data, or run away with GPU memory.
This project wraps a **Gemma 4** reasoning loop with the PHANToM governance core so every run is
bounded, auditable and leaves nothing behind: a deterministic receipt, a capped memory footprint,
and a verified zero-residual wipe.

## Key Features

- **50 GB VRAM fuse** - hard stop on measured peak GPU memory.
- **1.35x damping** - bounds retry pressure per accepted step.
- **Loop limit** - the agent cannot retry forever (`DENY_LOOP_LIMIT`).
- **PII exfiltration block** - raw identity markers never leave (`DENY_PII_EXFIL`).
- **3-pass ZDR wipe** - `0xAA -> 0x55 -> 0x00`, residual `0.00 MB`.
- **SHA-256 receipt digest** - one deterministic record per run.
- **Model-agnostic shell** - the LLM is an injected callable, so guards are unit tested without Gemma.

## Architecture

- **Reasoning core**: Gemma 4 E2B IT, loaded at runtime from Kaggle Models with `kagglehub`.
- **Governance shell**: `02_SourceCode/governance_core.py` (pure Python).
- **Notebook**: `02_SourceCode/submission_kernel.ipynb` (public Kaggle notebook).
- **Contract**: step output `{text, done, vram_gb}` -> receipt
  `{task, steps, damped_steps, peak_vram_gb, decision, reasons, residual_mb, digest}`.

### Four Diagrams + One Table

**Figure 1 - System topology**

```mermaid
flowchart TD
    NB["Kaggle Notebook (Session B)"] --> MD["kagglehub Model Download (Kaggle Models)"]
    MD --> G4["Gemma 4 Reasoning Core (GPU)"]
    G4 --> GC["PHANToM Governance Core"]
    GC --> FZ["50 GB VRAM Fuse"]
    GC --> DG["1.35x Damping"]
    GC --> LG["Loop Limit (MAX_STEPS)"]
    GC --> PII["PII Exfiltration Block"]
    GC --> ZDR["3-Pass ZDR Wipe (0xAA -> 0x55 -> 0x00)"]
    ZDR --> RC["Deterministic Receipt (SHA-256 digest)"]
    RC --> OUT["Decision: ALLOW / DENY_* + 0.00 MB residual"]
```

**Figure 2 - Governed step sequence**

```mermaid
sequenceDiagram
    autonumber
    participant U as Builder
    participant N as Notebook
    participant G as Gemma 4 (GPU)
    participant C as Governance Core
    participant Z as ZDR Buffer
    U->>N: Run governed task
    loop step = 1..MAX_STEPS
        N->>G: Prompt: one concrete next action
        G-->>N: Text completion
        N->>C: Check VRAM fuse (<= 50 GB)
        N->>C: Scan PII markers
        C-->>N: ALLOW / DENY_PII_EXFIL / DENY_VRAM_FUSE
        N->>Z: Write step output
        alt model signals DONE
            C-->>U: Decision ALLOW
        end
    end
    N->>Z: wipe() 3 passes
    Z-->>U: residual 0.00 MB + receipt digest
```

**Figure 3 - Decision state machine**

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Reasoning: step starts
    Reasoning --> Allowed: DONE and no violation
    Reasoning --> DeniedPII: PII marker detected
    Reasoning --> DeniedVRAM: peak VRAM > 50 GB
    Reasoning --> DeniedLoop: MAX_STEPS reached
    DeniedPII --> Wiped: receipt emitted
    DeniedVRAM --> Wiped: receipt emitted
    DeniedLoop --> Wiped: receipt emitted
    Allowed --> Wiped: receipt emitted
    Wiped --> [*]: residual 0.00 MB
```

**Figure 4 - Trust boundary**

```mermaid
flowchart LR
    subgraph Kaggle["Kaggle GPU Sandbox"]
        NB["Notebook Process"] --> G4["Gemma 4 Weights (read-only /kaggle/input)"]
        NB --> GC["Governance Core (pure Python)"]
        GC --> ZB["ZDR Buffer (volatile)"]
    end
    subgraph Guard["Deterministic Guards"]
        F["VRAM fuse 50 GB"]
        D["Damping 1.35x"]
        L["Loop limit"]
        P["PII block"]
    end
    GC --> F
    GC --> D
    GC --> L
    GC --> P
    EXT["External Network"] -.->|"no egress in the governance path"| Guard
    ZB -->|"3-pass wipe"| ZERO["Residual 0.00 MB"]
```

**Table 1 - Resource defense matrix**

| Resource / Risk | Defense Mechanism | Threshold | Verification | Status |
| :--- | :--- | :--- | :--- | :---: |
| GPU VRAM | Hard fuse on measured peak | <= 50 GB | 60 GB injected -> `DENY_VRAM_FUSE` | PASS |
| Runaway loop | Step budget `MAX_STEPS` | 8 steps | `test_loop_limit` | PASS |
| Sensitive output | PII marker scan before release | 0 markers | `test_pii_leak_denied` | PASS |
| Residual memory | 3-pass overwrite | 0.00 MB | `test_zdr_three_pass_wipe` | PASS |
| Retry pressure | 1.35x damping | 1.35 | `test_damping_applied` | PASS |
| Auditability | SHA-256 receipt digest | 1 per run | `test_happy_path_allows` | PASS |

Source files: [01_system_topology.mmd](01_Specs/01_system_topology.mmd) ·
[02_sequence_flow.mmd](01_Specs/02_sequence_flow.mmd) ·
[03_state_machine.mmd](01_Specs/03_state_machine.mmd) ·
[04_security_boundary.mmd](01_Specs/04_security_boundary.mmd) ·
[table1_resource_defense_matrix.csv](01_Specs/table1_resource_defense_matrix.csv)

## How It Works

1. The notebook downloads the Gemma 4 model from Kaggle Models with `kagglehub` (no hardcoded path).
2. For each step, Gemma 4 proposes one short concrete action.
3. The governance core measures VRAM, scans the output for PII markers, and records the step.
4. The loop stops on `DONE`, on a violation, or at the step budget.
5. The ZDR buffer is wiped with three overwrite passes and a receipt digest is emitted.

## Quick Start

```bash
# Governance core tests (no GPU, no model required)
python 03_Tests/test_governance_core.py     # -> 8/8 pass

# Local demo
python 02_SourceCode/governance_core.py

# Full Gemma run: open 02_SourceCode/submission_kernel.ipynb on Kaggle GPU
```

## Repository Structure (10-Drawer Standard)

| Drawer | Contents | Open |
| :--- | :--- | :--- |
| 01_Specs | Prep plan, architecture spec, four diagrams + resource matrix | [01_Specs](01_Specs) |
| 02_SourceCode | Governance core + Kaggle notebook | [02_SourceCode](02_SourceCode) |
| 03_Tests | Test report and unit tests | [03_Tests](03_Tests) |
| 04_Data_Models | Receipt and step contracts | [04_Data_Models](04_Data_Models) |
| 05_Benchmarks | Governance overhead measurements | [05_Benchmarks](05_Benchmarks) |
| 06_Security_Audit | PII, ZDR, fuse posture | [06_Security_Audit](06_Security_Audit) |
| 07_Docs_Whitepaper | Technical whitepaper | [07_Docs_Whitepaper](07_Docs_Whitepaper) |
| 08_Media_Demo | 16:9 cover, 8-slide pitch deck (PPTX/PDF), demo script, narrated demo video | [08_Media_Demo](08_Media_Demo) |
| 09_Submissions | Kaggle writeup draft, submission checklist | [09_Submissions](09_Submissions) |
| 10_Releases | Release notes | [10_Releases](10_Releases) |

## Verification & Evidence

| Check | Result |
| :--- | :--- |
| Governance unit tests | 8/8 PASS, 0 fail |
| ZDR residual | 0.0 MB (3 passes verified) |
| VRAM fuse | trips at injected 60 GB |
| PII gate | blocks registered markers |
| Gemma 4 notebook run | **COMPLETE on Kaggle T4** - 5.10B params, peak 10.21 GB VRAM, `ALLOW`, residual 0.00 MB, digest `d1047bbbedcae627` - [notebook](https://www.kaggle.com/code/phantomgridai/phantom-governance-agent-gemma-4) |

See [03_Tests/TEST_REPORT.md](03_Tests/TEST_REPORT.md).

## Security & Compliance

- No external egress in the governance path; the model runs inside the Kaggle sandbox.
- Sensitive markers are blocked before release; volatile buffers are wiped with a 3-pass overwrite.
- Memory use is capped by the 50 GB fuse; no persistent storage of model outputs.

## Submission & Links

| Artifact | Link |
| :--- | :--- |
| Event (Kaggle) | https://www.kaggle.com/competitions/build-with-gemma-305-code-fest-dec-2026 |
| Public fork | https://github.com/jackhu24-ship-it/phantom-gemma-governance |
| Kaggle notebook | https://www.kaggle.com/code/phantomgridai/phantom-governance-agent-gemma-4 |
| Devpost opt-in | Build with Gemma challenge (same submission) - link added at submission |
| Demo video (YouTube) | https://youtu.be/mlqI1M1G3rc |

## Roadmap

- [x] Re-home the project into a fork of the official starter repo.
- [x] Rebuild the notebook around Gemma 4 E2B IT from Kaggle Models.
- [ ] Run the notebook end to end on Kaggle GPU and publish it.
- [x] Record the 3-minute demo video (https://youtu.be/mlqI1M1G3rc).
- [ ] Submit the Kaggle Writeup and the matching Devpost entry.

## Credits

Built for **Build with Gemma: 305 CodeFest** by **Jack Hu** and the PHANToM Grid agent fleet.
