# Restore the required GNOME CI check

Task: fix-gnome-ci
Owner: maintainer
Approved: 2026-12-05

## Approved scope

Diagnose the GNOME apply job's repeated cancellation and restore the required check.

## Verification

Run stock `make lint` and `make test`. On GitHub, verify the runner preparation and the full GNOME apply.

## Outcome

The GNOME job keeps the runner's existing networkd renderer when desktop packages introduce a NetworkManager
default. The job still applies the desktop playbook with the same inventory and tags.
