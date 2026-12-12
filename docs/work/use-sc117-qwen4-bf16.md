# Serve SC117 Qwen4 with the BF16 engram

Task: use-sc117-qwen4-bf16
Owner: maintainer
Approved: 2026-12-12

## Approved scope

Replace stock Qwen4 in llama.cpp and LibreChat with the tested SC117 UD-IQ4_XS weights and BF16 engram. Retire the old Qwen4 weights and projector.

## Verification

- Run stock container lint and tests.
- Verify the router discovers the SC117 model and applies its BF16 shard preset.
- After deployment, confirm the retired artifacts are absent and LibreChat defaults to SC117.

## Outcome

<!-- Record exact-revision results and evidence when available. -->
