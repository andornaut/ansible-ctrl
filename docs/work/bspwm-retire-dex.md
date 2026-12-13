# Retire the bspwm dex login launcher

Task: bspwm-retire-dex
Owner: maintainer
Approved: 2026-12-13

## Approved scope

Use standard systemd XDG autostart as the only launcher. Retire the legacy dex call during installation and install the scoped update on the local desktop after source verification.

## Verification

Run `make lint` and `make test` in their stock containers. Exercise both old
applications script forms and check that the dex launch is removed without
replacing the user's dotfile symlink. Verify the applied role files, the generated
restart policies, and the running session's locker. The new login path activates
when the user next signs in.

## Outcome

<!-- Record exact-revision results and evidence when available. -->
