# Reduce routine CI playbook runs

Task: reduce-routine-playbook-ci
Owner: maintainer
Approved: 2026-12-06

## Approved scope

Keep required isolated fast checks on push and PR, move full integration playbook applications to a manual workflow, and verify exact checks and timing.

## Verification

Run the stock lint and test containers. Verify workflow syntax, the routine job names required by the main ruleset, and manual selection for one playbook and the full matrix. Check the exact main CI duration.

## Outcome

The routine gate retains static, unit, task-identity, and attribution coverage. The full playbook matrix is available in the manual integration workflow.
