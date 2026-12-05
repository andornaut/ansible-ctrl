# Remove the retired Qwen4 XL quant

Task: remove-qwen4-xl
Owner: maintainer
Approved: 2026-12-05

## Approved scope

Remove Qwen4 UD-Q4_K_XL from the provisioned llama.cpp models and reclaim its weights and projector on the controller.

## Verification

Run stock lint and tests. After applying the LLM play, check that the XL weights and projector are absent, the router no longer lists XL, and XS answers a completion.

## Outcome

Qwen4 UD-IQ4_XS remains at 150,000 tokens. The retired XL artifacts occupied 37.1 GB.
