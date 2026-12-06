# Initialize Retroid Pocket

Set up a new or reset handheld using the [games role](../../README.md) and the installed `syncretroid` wrapper. The [Android profile](profile.yml) supplies the shared settings and library layout. Start from a copy for a different model.

## Identify the target

Unlock the handheld and enable **USB debugging** in Android's Developer options. If Developer options is hidden, tap **Build number** seven times in **About device**. Accept the computer's ADB authorization on the handheld. A USB file-transfer (MTP) entry can appear before ADB is enabled. If the serial is listed as `unauthorized`, accept the debugging prompt on the handheld. If only other devices appear, confirm debugging is enabled and reconnect the handheld.

Match the handheld's serial in `adb devices -l` and use it for every command. Insert the target microSD card. Check the model, SDK, GPU, mounted volumes, and free space.

```bash
adb devices -l
read -r -p "Target USB serial: " serial
test -n "$serial" && adb -s "$serial" shell \
  'getprop ro.product.model; getprop ro.build.version.sdk; dumpsys SurfaceFlinger | grep -m 1 "^GLES:"; ls /storage; df -h'
```

The [Pocket Duo](https://www.goretroid.com/collections/retro-game-system/products/retroid-pocket-duo-handheld) and [Duo Lite](https://www.goretroid.com/products/retroid-pocket-duo-lite-handheld) use different GPUs, Android versions, and display modes. Choose emulator APKs and drivers using the attached device's SDK and GPU. Leave `sdcard_uuid` empty when there is one removable card. If there are several, pin the target card's actual UUID in the target profile.

## Install apps and cores

1. Install the official ARM64 [Obtainium APK](https://github.com/ImranR98/Obtainium/releases/latest) on the target. Copy [obtainium.json](obtainium.json) into its Downloads folder with ADB. In Obtainium, open **Settings → Import/export → Obtainium import** and select that file. Review the entries and install the apps you use. Select the RetroArch AArch64 build, Azahar vanilla, and the stable Dolphin build. Keep the manifest's ES Launcher helper for setups that use it.
2. Choose the stable ARMSX2 APK whose minimum SDK the target meets. For an ARMv8.2 Duo on Android 16, use the Android 15 build (`a15-armv8.2-sdk35`). For the Flip 2 on Android 13, use the Android 13 build (`a13-armv8.2-sdk33`). Use NetherSX2-Turnip as the optional PS2 fallback. It keeps its own settings and memory cards.
3. Install [ES-DE for Android](https://docs.es-de.org/faq-android/) from the original purchase channel or the purchased APK in the local app archive. Launch it once, keep the application data on internal storage, and point its ROM directory to the target card's `ROMS` folder. Make the directory on that card if the setup wizard requires it. For a Duo, choose the launcher and gameplay displays in ES-DE. Add [ES-DE Second Screen Companion](https://github.com/RobZombie9043/es-de-companion) if you want browsing artwork on the second screen.
4. Launch RetroArch once and grant the storage access it needs. Use its **Online Updater → Core Downloader** for the cores in the profile's `core_probe` table, plus any core used by an override. The card holds the playlists and content. RetroArch loads cores from its app storage.
5. Use the system Vulkan driver for the initial smoke test. Obtainium tracks the ARMSX2 Turnip releases. To try a custom driver, import the [ARMSX2 Turnip](https://github.com/bmdhacks/armsx2-turnip/releases/latest) Android ZIP inside ARMSX2 after confirming that the release supports the device's GPU. Compare a game against the system driver before making it the default.

## Prepare the target profile

Copy [profile.yml](profile.yml) to a separate location for the new device. Keep its directory and system mappings unless you intend to change the library layout. Check these fields on the target before the first sync.

| Profile field                          | Verify on the target                                                                                                                                            |
| -------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `settings_override.video_refresh_rate` | Choose the panel mode you will play on. Read RetroArch's estimated rate on that display and use the measured value.                                             |
| `controller`                           | Bind **Rewind** and **Fast-Forward Hold** locally and verify their button or axis values. The Flip 2 uses L3 and R3.                                            |
| `core_probe`                           | Load the selected cores and verify their runtime library names against the [sync runbook](README.md#verify-on-the-device-once).                                 |
| `esde_gamelists_dir` and `esde_cores`  | Confirm ES-DE's active data directory and the emulator labels exposed by its installed version. Check that Dolphin and ARMSX2 are offered for GameCube and PS2. |

## Carry over user data

Use the original device to check emulator renderers, controller layouts, library paths, and per-game overrides. Re-enter account credentials privately on the new device. Use the apps' supported exports for individual settings and memory cards.

- With ES-DE closed on both devices, copy selected `gamelists` and `collections` from its internal `ES-DE/` directory. Copy scraped `downloaded_media` from the source card's `ES-DE/` directory if desired, then point ES-DE to the target copy. Review any custom system or find-rule XML against the target's installed emulator packages, since custom entries can shadow bundled rules. Reinstall the theme through ES-DE.
- With RetroArch closed, transfer the requested `RETROARCH/saves` and `RETROARCH/states` from the source card to the corresponding target directories. Test a representative save after sync. Keep the source copy until verified. Use the same core build when transferring save states.
- Inventory the selected data and check space on the destination before copying. Keep private app storage, credentials, and Obtainium global-settings exports out of the reusable setup.

## Preview and sync

Mount the same ROM library that the wrapper normally uses. Set `target_profile` to the copy you prepared above. Compare the preview's planned copy sizes with free space on the target card. Confirm the preview names the actual card UUID. Investigate any unexpected removals before running the live mirror.

```bash
syncretroid --serial "$serial" --profile "$target_profile" --dry-run
syncretroid --serial "$serial" --profile "$target_profile"
```

Keep RetroArch and ES-DE closed until the sync finishes. Monitor the first transfer in the background. The [sync runbook](README.md#sync) covers resuming a transfer and preserving a ROM or thumbnail tree. The mirror copies the managed config, BIOS, shaders, playlists, thumbnails, ROMs, and ES-DE emulator choices. ES-DE media may be scraped again or copied separately.

## Verify play

- Use ES-DE's **Utilities → Game importer** to add Android apps, including Settings, to the frontend. If ES-DE should replace the stock launcher, complete onboarding first, select ES-DE as the Android **Home app**, then press Home to verify it opens on the intended display. Android Settings remains accessible from the notification shade.
- Point ARMSX2 at the synced BIOS directory on the target card and check its Vulkan renderer.
- Launch a RetroArch game from ES-DE and check controls, audio, shader output, and a save or save state. Launch a GameCube game in Dolphin and a PS2 game in ARMSX2. Check the intended gameplay screen on a Duo.
- Reopen Obtainium, refresh the configured sources, and confirm the stable app feeds resolve. For track-only entries, mark a release current only after verifying the installed build.
