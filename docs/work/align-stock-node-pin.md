# Align the stock check Node pin

Task: align-stock-node-pin
Owner: maintainer
Approved: 2026-12-06

## Approved scope

Set the active check image pin in .nvmrc to Node 24.23.0 and verify isolated checks. Keep the package engine floor and deployed Node settings intact.

## Verification

Run the stock lint and test containers, then verify the exact main commit in GitHub CI.

## Outcome

The check containers select Node 24.23.0 through .nvmrc.
