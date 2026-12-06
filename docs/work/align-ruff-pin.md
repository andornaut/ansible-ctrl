# Align the Ruff development pin

Task: align-ruff-pin
Owner: maintainer
Approved: 2026-12-06

## Approved scope

Update requirements-dev.txt from Ruff 0.17.3 to the shared 0.17.6 pin and verify isolated lint and tests.

## Verification

Run isolated stock lint and tests, then verify the exact commit in GitHub CI.

## Outcome

The development requirements use the shared Ruff 0.17.6 pin.
