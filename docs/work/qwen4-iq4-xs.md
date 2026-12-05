# Deploy the faster Qwen4 Unsloth quant

Task: qwen4-iq4-xs
Owner: maintainer
Approved: 2026-12-05

## Approved scope

Add and activate Qwen4-35B-A3B UD-IQ4_XS at 150,000 tokens with the benchmarked settings, retaining the XL model for rollback.

## Verification

Run stock lint and tests, render the router preset, and verify the deployed model with a synthetic completion.

## Outcome

On the 16GB Radeon, the XS preset generated 44.5 tokens per second median against 31.6 on the existing
XL deployment. The benchmark used short prompts. Both GGUF shards and the vision projector use the
benchmarked Unsloth revision.
