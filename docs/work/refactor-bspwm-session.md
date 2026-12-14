# Refactor bspwm session provisioning

Task: refactor-bspwm-session
Owner: maintainer
Approved: 2026-12-14

## Approved scope

Separate source builds, session provisioning and the legacy dex migration while preserving playbook task selection, order, destinations and runtime behavior.

## Verification

Compare the ordered bspwm role task lists before and after for the full
desktop play and its bspwm, autostart, x11 and app-entries tag selections.
Run `make lint` and `make test` in the stock containers.

## Outcome

<!-- Record exact-revision results and evidence when available. -->
