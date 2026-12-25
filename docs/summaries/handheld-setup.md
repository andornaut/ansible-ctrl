---
title: Handheld setup
read-when: You change how a Retroid handheld is set up or synced
updated: 2026-12-24
---

## Current state

A new handheld is set up by hand from a runbook, then `syncretroid` copies the settings and the library to it over USB.
See the [setup runbook](../../roles/games/files/retroid/initialize.md) and the
[sync runbook](../../roles/games/files/retroid/README.md).

## Decisions

- The agent skill points to the runbooks and the `games` role (ac-0013,
  [SKILL.md](../../.agents/skills/retroid-pocket/SKILL.md)).
- Most apps come from one Obtainium manifest without secrets, which can be reused on another model (ac-0014). ES-DE is
  installed separately ([setup runbook](../../roles/games/files/retroid/initialize.md#install-apps-and-cores)).
- Another model gets its own copy of the sync profile (ac-0014).
- The setup checks for a USB debugging connection separately from file transfer, because a new handheld can offer file
  transfer alone (ac-0018).
