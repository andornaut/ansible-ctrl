# Use Q8_0 as the default Qwen4 engram

Task: default-qwen4-q8-engram
Owner: maintainer
Approved: 2026-12-13

## Approved scope

Select Q8_0 for SC117, retain both engram files, and publish the preset after its downloads succeed.

## Verification

- Run stock container lint and tests.
- Verify both downloads remain configured and occur before the Q8_0 preset is published.
- After deployment, verify a completion with the Q8_0 table loaded.

## Outcome

The Qwen4 preset selects Q8_0. The role retains the BF16 table.
