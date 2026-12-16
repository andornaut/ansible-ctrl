# Persist Home Assistant media

Task: homeassistant-persistent-media
Owner: maintainer
Approved: 2026-12-16

## Approved scope

Add a writable persistent /media bind mount to both Home Assistant containers, preserving the existing configuration and applying the Home Assistant tag sequentially.

## Verification

Run stock container `make lint` and `make test`. Check the existing container
media directories for files before recreation. Apply one inventory member at a
time and confirm the recreated container is healthy, with a writable `/media`
bind and the existing `/config` bind. Verify Bambu Lab cache relocation where
a cache exists.

## Outcome

<!-- Record exact-revision results and evidence when available. -->
