---
name: sync-retroid-pocket
description: Sync the Retroid Pocket Flip 2 over USB with syncretroid. Use for “sync it” when the handheld is connected, or when changing its Android sync profile, RetroArch configuration, ES-DE launch choices, or library mirror.
---

# Sync Retroid Pocket

## Sync the handheld

Follow the [controller runbook](../../../roles/games/files/retroid/README.md#sync) with the ROM library mounted. The installed `syncretroid` wrapper supplies the library path and adb serial. Preview with the device connected so the dry run can inspect the actual SD card. ROM and thumbnail mirrors remove target files absent from the source. Use `--skip-roms` or `--skip-thumbnails` to preserve the corresponding tree. Keep RetroArch and ES-DE closed until the sync finishes. Run long transfers in the background and report progress.

## Change the sync

Use [games role variables](../../../roles/games/vars/main.yml) for shared settings and [profile.yml](../../../roles/games/files/retroid/profile.yml) for Android differences. The [script docstring](../../../roles/games/files/retroid/syncretroid.py) defines which files and keys the sync owns. The wrapper invokes the checkout directly. See [wrapper installation](../../../roles/games/README.md#handheld-sync-retroid-pocket-flip-2) when its arguments or checkout path change.

- When adding a core, install it with RetroArch's Core Downloader. Derive the filename from the [arm64-v8a buildbot index](https://buildbot.libretro.com/nightly/android/latest/arm64-v8a/.index-extended) by stripping `.zip`. Set `core_filenames` for exceptions such as `azahar_libretro.so`. Per-core config directories use the [runtime library name](../../../roles/games/files/retroid/README.md#verify-on-the-device-once).
- Map library systems to ES-DE's North American short names in `rom_dir_names`. Before renaming a system, [move its scraped metadata and media](../../../roles/games/files/retroid/README.md#renaming-a-system).
- Match emulator labels exactly to a command label in ES-DE's bundled `es_systems.xml`. Preserve the text edit in `gamelist.xml` because ES-DE writes `<alternativeEmulator>` alongside `<gameList>` as a second root element.
