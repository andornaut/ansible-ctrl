---
name: initialize-retroid-pocket
description: Set up or migrate a Retroid Pocket handheld, including the Duo, to reproduce the games role's apps, RetroArch configuration, ES-DE setup, and ROM library. Use for a new, reset, or replacement device.
---

# Initialize Retroid Pocket

Follow the [handheld setup runbook](../../../roles/games/files/retroid/initialize.md). Use [the sync runbook](../../../roles/games/files/retroid/README.md#sync) for routine syncs of a configured device.

1. Match the target's USB serial, model, Android SDK, and removable storage. Use its serial for every ADB command. If the handheld appears only as USB file transfer, unlock it and enable and authorize USB debugging before proceeding over ADB.
2. Bootstrap Obtainium and import the [app manifest](../../../roles/games/files/retroid/obtainium.json). Install the matching Android builds and obtain ES-DE from its purchase channel. Use ES-DE's built-in Game importer for Android apps on a fresh setup.
3. Create a target profile from the checked-in Android profile. Verify the new device's display mode, controller bindings, RetroArch core names, emulator launch handlers, and SD card paths before using it.
4. Preview the sync against the attached target. Review mirror removals and confirm capacity before copying the managed configuration and library. Carry over selected saves and scraped media separately when requested.
5. Verify representative launches, input, audio, and saves. If requested, select ES-DE as Android's Home app after onboarding and verify the Home action. On a Duo, check the selected display and Companion integration if enabled. Report any settings that still need device-side setup.
