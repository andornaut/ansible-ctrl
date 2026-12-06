---
name: initialize-retroid-pocket
description: Set up or migrate a Retroid Pocket handheld, including the Duo, to reproduce the games role's apps, RetroArch configuration, ES-DE setup, and ROM library. Use for a new, reset, or replacement device.
---

# Initialize Retroid Pocket

Follow the [handheld setup runbook](../../../roles/games/files/retroid/initialize.md). Use [the sync runbook](../../../roles/games/files/retroid/README.md#sync) for routine syncs of a configured device.

1. Identify the target by USB serial, model, Android SDK, and removable storage. Select it explicitly for every ADB command. Keep the old device available as a reference.
2. Bootstrap Obtainium and import the [app manifest](../../../roles/games/files/retroid/obtainium.json). Install the matching Android builds and obtain ES-DE from its purchase channel.
3. Create a target profile from the checked-in Android profile. Verify the new device's display mode, controller bindings, RetroArch core names, emulator launch handlers, and SD card paths before using it.
4. Preview the sync against the attached target. Review mirror removals and confirm capacity before copying the managed configuration and library. Carry over selected saves and scraped media separately when requested.
5. Verify representative launches, input, audio, saves, and ES-DE. On a Duo, also verify the selected display and Companion integration if enabled. Report any settings that still need device-side setup.
