# Retroid Pocket Flip 2 RetroArch sync

`syncretroid` copies the `games` role's managed RetroArch config to a Retroid Pocket Flip 2 (Android and ES-DE),
which Ansible cannot reach. It reads [`../../vars/main.yml`](../../vars/main.yml) and applies the Android
differences in [`profile.yml`](profile.yml), whose comments give the reason for each. `syncretroid --help` lists the
flags, and the module docstring of [`syncretroid.py`](syncretroid.py) what it owns on the device.

Follow [Initialize Retroid Pocket](initialize.md) for a new or replacement handheld.

Reasons for past decisions: [Handheld setup](../../../../docs/summaries/handheld-setup.md).

## Prerequisites

Install RetroArch, ES-DE, and the standalone emulators on the device. Use Dolphin for GameCube and ARMSX2 for PS2,
with NetherSX2-Turnip as the fallback. Mount the ROM library on the controller before syncing. The preflight checks
the library path, adb target, removable SD card, and RetroArch and ES-DE packages.

## Sync

1. Connect the handheld. Check that `adb devices` lists it as `device`. If it is `unauthorized`, approve the connection on the handheld.
1. Run `syncretroid --dry-run` to preview the sync. A disconnected preview uses a stand-in SD card UUID and cannot inspect files on the handheld.
1. Close RetroArch and ES-DE, run `syncretroid`, and wait for it to finish before reopening either app.

The first transfer can take hours. Later ROM and thumbnail mirrors copy missing or different-sized files and remove
target files absent from the source. Use `--skip-roms` or `--skip-thumbnails` to preserve those trees. BIOS and shader
copies are additive. Use `--skip-shaders` only if the shader files are already installed, since the sync still writes
preset references.

## Verify on the device (once)

`syncretroid` cannot derive these, and a wrong value produces no error.

| Value        | Constraint                                                                                                                                                                                                         |
| ------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Core names   | `profile.yml`'s `core_probe` supplies each core's runtime `library_name`. A mismatched name puts configuration in a directory RetroArch does not load.                                                             |
| Pad indices  | `profile.yml`'s `controller` block binds rewind and fast-forward to L3 and R3. For a different pad, bind **Rewind** and **Fast-Forward Hold** in RetroArch, close it, and copy the values below into `profile.yml` |
| Refresh rate | `video_refresh_rate` matches the Flip 2's 60Hz. For other hardware, read "Settings > Video > Output > Estimated Screen Framerate"                                                                                  |

```bash
# Core names: compare with the directories RetroArch created after each core has loaded once
adb shell 'sed -n "s/^rgui_config_directory = \"\(.*\)\"/\1/p" \
  /storage/emulated/0/Android/data/com.retroarch.aarch64/files/retroarch.cfg'
adb shell ls "/storage/emulated/0/RetroArch/config"

# Pad indices
adb shell 'grep -E "input_(rewind|hold_fast_forward)_(btn|axis)" \
  /storage/emulated/0/Android/data/com.retroarch.aarch64/files/retroarch.cfg'
```

## Shaders

The preset is CRT Geom Deluxe, slang only, so **vulkan is the global driver**. Mupen64Plus-Next and PPSSPP are
pinned to `gl` in `profile.yml`'s `core_overrides_set` and get no shader. Every other core gets
`config/<library_name>/<library_name>.slangp`.

Tune parameters in `profile.yml`, not in RetroArch: the next sync overwrites the `.slangp` files. Keys are the
`#pragma parameter` names in `crt/shaders/geom-deluxe/geom-deluxe-params.inc`.

```yaml
shaders:
  params:
    aperture_brightboost: "0.6" # masks are dim at 1080p on a handheld panel
    halation: "0" # with phosphor_amplitude 0, drops the expensive passes
```

## Gotchas

| Constraint                                  | Detail                                                                                                                                                                                                            |
| ------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Cores come from the in-app Core Updater     | Storage is mounted `noexec` and `adb` cannot write the app-private cores directory. Install cores with RetroArch > Online Updater > Core Downloader. An entry whose core is missing is listed but does not launch |
| Config push denied                          | Grant RetroArch all-files access or use the on-device file manager to copy the staged `retroarch.cfg` and `config/` directory into place.                                                                         |
| Renaming an ES-DE system leaves the old one | ES-DE lists the old system beside the new one. See [Renaming a system](#renaming-a-system)                                                                                                                        |

### Renaming a system

After changing a `rom_dir_names` value, move the scraped metadata and media to the new name first: `syncretroid`
does not manage them, and re-scraping is the only other way to recover them. Renaming `ROMS/<old>` as well saves
re-pushing the set over USB. Then remove the three old directories:

```bash
adb shell rm -rf "/storage/<uuid>/ROMS/<old>" \
                 "/storage/emulated/0/ES-DE/gamelists/<old>" \
                 "/storage/<uuid>/ES-DE/downloaded_media/<old>"
```

## PS2 (ARMSX2)

PS2 runs on ARMSX2 (`com.armsx2`, the sideloaded GitHub build; `come.nanodata.armsx2` is the Play Store build).
NetherSX2-Turnip (`xyz.aethersx2.tturnip`) is the fallback. The two share no saves or memory cards.

ES-DE's bundled `ps2` system carries both launch labels, `ARMSX2 (Standalone)` and `NetherSX2-Turnip (Standalone)`,
and its bundled find rules resolve every ARMSX2 build.

`syncretroid` does not manage the following:

| Constraint             | Detail                                                                               |
| ---------------------- | ------------------------------------------------------------------------------------ |
| Set in the app by hand | The renderer (Vulkan) and the controls                                               |
| BIOS                   | Point ARMSX2's BIOS import at the sdcard `BIOS/pcsx2/bios/` set `syncretroid` pushes |

```bash
adb shell pm list packages | grep -E 'armsx2|aethersx2'
adb shell "cmd package query-activities --brief -a android.intent.action.VIEW -d content://x --user 0 \
  | grep -i armsx2"
```
