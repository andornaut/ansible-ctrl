# Recover bspwm autostart apps

Task: bspwm-autostart-recovery
Owner: maintainer
Approved: 2026-12-13

## Approved scope

Update the bspwm role to supervise Insync and the Polkit agent with session user services, prevent duplicate launches, and retain dex startup diagnostics.

## Verification

The user selected standard systemd XDG autostart for the whole bspwm session and
`~/.config/autostart` as the single app list.

Run `make lint` and `make test` in their stock containers. Verify target ordering,
restart drop-in syntax, and the legacy launcher guard in an isolated container.
After an authorized apply and new login, verify the generated units and lock and
unlock the session to confirm that xss-lock receives logind's signal.

## Outcome

<!-- Record exact-revision results and evidence when available. -->
