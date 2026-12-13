# Use Qwen4 Unbound v1.4 with BF16 engram

Task: qwen4-unbound-v14-bf16
Owner: maintainer
Approved: 2026-12-13

## Approved scope

Use the benchmarked Unbound v1.4 IQ4_XS backbone with BF16 engram for llama.cpp and LibreChat, and retire other Qwen4 model files.

## Verification

- Run the stock lint and test containers and verify both CI checks on the integrated commit.
- After authorized deployment, check the router and LibreChat model defaults, run a short
  completion through llama.cpp, and confirm the retired SC117 files and Q8_0 engram are absent.

## Outcome

<!-- Record exact-revision results and evidence when available. -->
