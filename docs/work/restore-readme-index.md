# Restore the Ansible Control README index

Task: restore-readme-index
Owner: maintainer
Approved: 2026-12-12

## Approved scope

Resolve the published root README conflict, keep a concise index, and preserve current documentation and working links.

## Verification

Check the preserved local links and anchors. Run the stock lint and test containers on the integrated
documentation.

## Outcome

The 14-line README replaces the conflicting index and legacy body. All eight legacy anchors remain,
and current playbook and check guidance lives in the usage and development guides. All 21 checked local
links resolved and eight external links returned HTTP 200.
