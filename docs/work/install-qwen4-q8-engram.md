# Install both Qwen4 engram precisions

Task: install-qwen4-q8-engram
Owner: maintainer
Approved: 2026-12-13

## Approved scope

Stage the Q8_0 engram alongside BF16 in the llama.cpp role and retain BF16 as the active preset.

## Verification

- Run stock container lint and tests.
- Confirm both pinned engram files are listed and the SC117 preset selects BF16.

## Outcome

The role stages both engram files from the same upstream revision.
