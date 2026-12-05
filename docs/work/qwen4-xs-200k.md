# Increase Qwen4 XS context to 200K

Task: qwen4-xs-200k
Owner: maintainer
Approved: 2026-12-05

## Approved scope

Provision and verify the Qwen4 UD-IQ4_XS preset with a 204,800-token context.

## Verification

Run stock lint and tests, then verify the loaded router slot reports 204,800 tokens and answers a completion.

## Outcome

The larger context adds about 485 MiB to the main KV cache. The XS quant keeps 22 expert layers on the CPU.
