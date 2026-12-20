# Demo Video Script (2:30 target, hard limit 3:00)

Format: screen recording of the Kaggle notebook + voice-over. 1440p or 1080p, 16:9, English narration.

## 0:00 - 0:20 Hook

> "AI agents can loop forever, leak your data, or eat your GPU. We built a governance layer that makes
> every Gemma run bounded, auditable, and leaves nothing behind. This is the PHANToM Governance Agent."

## 0:20 - 0:50 The problem

Show README / slide 2. Say:

> "Agent frameworks optimize for capability. Enterprises need containment: hard limits, a deny decision,
> and a receipt you can verify. Today we show six guards around a real Gemma 4 model."

## 0:50 - 1:35 Live demo: governed Gemma run

Show the Kaggle notebook, run the model cell, then the governed loop cell.

> "Gemma 4 E2B IT is the reasoning core, loaded from Kaggle Models. Each step, Gemma proposes an action.
> Before anything is released, the shell measures VRAM - hard fuse at 50 GB - scans for PII, applies
> 1.35x damping, and stops on DONE or on a violation. Here is the receipt: decision ALLOW, zero
> megabytes residual, and a SHA-256 digest."

## 1:35 - 2:05 Adversarial guards

Run the deterministic scenario cell.

> "Now the guards under attack: an injected 60 GB spike trips the fuse; a fake passport number trips the
> PII block; a never-ending agent hits the loop limit. Every denial still wipes the buffer and emits a
> receipt. And if anyone edits a receipt, the digest verification fails."

## 2:05 - 2:20 Evidence

Show the test report and the bench output.

> "Eight out of eight unit tests pass without a GPU. Governance overhead: well under a millisecond per run."

## 2:20 - 2:30 Close

> "Gemma reasons. PHANToM governs. Bounded, auditable, zero residual - built solo by Jack Hu for
> 305 CodeFest. Fork link and Devpost in the description. Thank you."

## Recording checklist

- [ ] Kaggle notebook run visible (real execution, no cuts that hide errors)
- [ ] Receipt JSON on screen with residual 0.00 MB and digest
- [ ] Terminal showing 8/8 tests
- [ ] Voice-over English, subtitles optional
- [x] Upload to YouTube as unlisted/public, <= 3:00, add to Devpost + Kaggle writeup
      -> https://youtu.be/mlqI1M1G3rc
