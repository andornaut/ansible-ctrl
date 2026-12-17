# Omit the redundant skills sync scope

Task: omit-skills-sync-scope
Owner: maintainer
Approved: 2026-12-17

## Approved scope

Remove the redundant project scope option from the documented Coordination Kit skills sync command. Audit tracked Coordination Kit and Delivery Kit callers for the option. Run the stock lint and test checks and verify hosted CI. Documentation only.

## Verification

Compare the documented command with the pinned CLI help. Audit tracked Coordination Kit and Delivery Kit callers for the redundant option. Run `make lint` and `make test` separately in their stock containers, repeat lint after committing, and verify the hosted checks on the published commit.

## Outcome

The project scope is already the default for the pinned CLI. The tracked caller audit found the one example in the Coordination Kit guide.
