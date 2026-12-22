---
name: retroid-pocket
description: Sync a Retroid Pocket handheld over USB with syncretroid, or set up a new, reset or replacement one, including the Duo. Use for “sync it” when the handheld is connected, for a first setup or migration, and when changing its Android sync profile, RetroArch configuration, ES-DE launch choices, or library mirror.
---

# Retroid Pocket

## Sync a configured handheld

Follow the [sync runbook](../../../roles/games/files/retroid/README.md#sync) with the ROM library mounted. The installed `syncretroid` wrapper supplies the library path and the usual handheld's adb serial. Preview with the device connected so the dry run can inspect the actual SD card, and review the mirror's removals. Run long transfers in the background and report progress.

## Set up a new, reset or replacement handheld

Follow the [setup runbook](../../../roles/games/files/retroid/initialize.md) in order. Pass the target's own `--serial` and, for another model, its own `--profile`: the wrapper's defaults name the usual handheld. Carry over saves and scraped media only when requested. Report any setting that still needs work on the device.

## Change the sync

Use [games role variables](../../../roles/games/vars/main.yml) for shared settings and [profile.yml](../../../roles/games/files/retroid/profile.yml) for Android differences. The [script docstring](../../../roles/games/files/retroid/syncretroid.py) defines which files and keys the sync owns. Edits apply on the next run. Only a change to the [wrapper's own arguments](../../../roles/games/README.md#handheld-sync-retroid-pocket-flip-2) or the checkout path needs the `retroid` tag again.

- When adding a core, install it with RetroArch's Core Downloader. Derive the filename from the [arm64-v8a buildbot index](https://buildbot.libretro.com/nightly/android/latest/arm64-v8a/.index-extended) by stripping `.zip`. Set `core_filenames` for exceptions such as `azahar_libretro.so`. Per-core config directories use the [runtime library name](../../../roles/games/files/retroid/README.md#verify-on-the-device-once).
- Map library systems to ES-DE's North American short names in `rom_dir_names`. Before renaming a system, [move its scraped metadata and media](../../../roles/games/files/retroid/README.md#renaming-a-system).
- Match emulator labels exactly to a command label in ES-DE's bundled `es_systems.xml`. Preserve the text edit in `gamelist.xml` because ES-DE writes `<alternativeEmulator>` alongside `<gameList>` as a second root element.
