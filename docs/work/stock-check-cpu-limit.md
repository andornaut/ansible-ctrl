# Allow stock checks on two-CPU runners

Task: stock-check-cpu-limit
Owner: maintainer
Approved: 2026-12-06

## Approved scope

Adopt the one-line CHECK_CPUS override from canonical stock blob f8ffa9a002 and verify the isolated lint and test jobs.

## Verification

Run stock lint and tests with `CHECK_CPUS=2` and verify the stock runner matches the canonical blob.

## Outcome

The stock runner defaults to four CPUs and honors `CHECK_CPUS` when set.
