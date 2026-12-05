---
name: retroid-sync
description: Sync the Retroid Pocket Flip 2 handheld with roles/games/files/retroid/syncretroid.py over adb, and understand the device's storage and config layout. Use when asked to "sync it" with the handheld plugged in, when changing syncretroid.py or profile.yml, or when working on RetroArch/ES-DE config, cores, BIOS, shaders, playlists, thumbnails, or the ROM library mirror on the device.
---

# Retroid Pocket Flip 2 (games role, syncretroid)

Ansible cannot run on the device, so `syncretroid` reproduces the `games` role's convergence over adb: it reads `roles/games/vars/main.yml` as the source of truth, applies `profile.yml`, and reconciles retroarch.cfg (only the keys it owns), playlists, per-core overrides/options, shaders, BIOS, thumbnails, the ES-DE `<alternativeEmulator>` choices, and the ROM library mirror.

Everything lives in `roles/games/files/retroid/`. Read these before changing `syncretroid`:

| Source                                                                                      | Covers                                                                                              |
| ------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| [files/retroid/README.md](../../../roles/games/files/retroid/README.md)                     | The values that must be read off the device by hand, the shader rationale, the failure modes        |
| `syncretroid.py`'s module docstring                                                         | What it owns on the device, and what it leaves alone                                                |
| `profile.yml`'s inline comments                                                             | Each Android divergence, with the reasoning in `../til/docs/retro-games.md`                         |
| [roles/games/README.md](../../../roles/games/README.md#handheld-sync-retroid-pocket-flip-2) | How the `retroid` tag installs the wrapper on the controller, and when an edit needs the tag re-run |

To test an edit without the wrapper: `python3 roles/games/files/retroid/syncretroid.py --library-dir <library> --dry-run` (`--serial` is needed only when more than one device is on adb; the run refuses any device that does not have both RetroArch and ES-DE installed).

## Sync runbook (device plugged in, "sync it")

Follow the [device sync runbook](../../../roles/games/files/retroid/README.md#sync) on the controller. Run long transfers in the background and report progress periodically.

## The device

- Retroid Pocket Flip 2, Snapdragon 865 (kona), Android 13 / SDK 33, ABI `arm64-v8a`.
- Removable sdcard: exFAT, mounted by uuid. It drifts, so `sdcard_uuid` in `profile.yml` is left empty and `discover_uuid` finds it at run time.
- Single 60.000Hz panel mode, so `video_refresh_rate: 60.000000` is correct, not a placeholder.
- `com.retroarch.aarch64`: `syncretroid` checks the external app files directory for `retroarch.cfg`, then `/storage/emulated/0/RetroArch/`. Per-core overrides use `rgui_config_directory` or `config/` next to the file.
- `org.es_de.frontend`: gamelists live under `/storage/emulated/0/ES-DE/gamelists`. The script selects the ES-DE launch labels for Dolphin and ARMSX2.
- Install apps with [Obtainium](https://github.com/ImranR98/Obtainium) using the [emulation pack](https://github.com/RJNY/Obtainium-Emulation-Pack).

## Compatibility

- **ES-DE ROM dirs use North-America short names** (genesis, segacd, sega32xna, tg16, tg-cd, ...), not the library's No-Intro names; the `rom_dir_names` map bridges them.
- **`<alternativeEmulator>` is a second root element** in gamelist.xml (invalid single-root XML), so it is edited as text, and labels must match a `<command label>` in ES-DE's bundled `es_systems.xml`.
- **Not every Android core is `<core>_libretro_android.so`.** The Core Updater names a core after its buildbot archive less `.zip`, and azahar's is `azahar_libretro.so.zip`. A core like that goes in `profile.yml`'s `core_filenames`, or its playlist entries point at a file that does not exist. Check `https://buildbot.libretro.com/nightly/android/latest/arm64-v8a/.index-extended` when adding a core.
