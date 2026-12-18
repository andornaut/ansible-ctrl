---
id: update-node-24-security-pins
title: Update the two Node 24 pins to the security release
status: proposed
design: ansible-ctrl
---

## Scope

Update the stock checks pin (`.nvmrc`, now v24.23.0) and the `dev` role pin
(`dev_node_version`, now v24.21.0) to Node 24.24.0. Source-only.

## Decisions

None yet.

## References

- Design: [ansible-ctrl](../design/ansible-ctrl.md)

## Verification

`make lint` and `make test` pass in their stock containers, and the hosted checks pass for the
integrated commit.

## Outcome

<!-- Record exact-revision results and evidence when available. -->
