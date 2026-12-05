# Prune redundant routine tests

Task: prune-tests
Owner: maintainer
Approved: 2026-12-05

## Approved scope

Reduce duplicate routine test cases while retaining distinct consequential behavior and the existing role apply gates. Measure and verify in stock containers.

## Verification

Run stock `make lint` and `make test` separately. Measure executed methods and parameter rows with the same test phases on both revisions.

## Outcome

The suite goes from 234 to 154 executed Python methods. Counting parameter rows separately, task identity goes from 24 to 22 cases and dispatch from 285 to 166. The optional Home Assistant transport test remains skipped in the stock Python image.

The remaining tests cover credential refusal and output suppression, host preflight, task identity, GitHub matrix selection, device data preservation, and failed or concurrent configuration updates. Stock role apply jobs are unchanged.
