# ansible-role-games

Installs gaming apt packages and flatpaks on Ubuntu, and configures RetroArch for the ROM library.

## Usage

```bash
make games
make games -- --tags flatpak
make games -- --tags retroarch
```

## Tags

| Tag         | Description                                                                                                                  |
| ----------- | ---------------------------------------------------------------------------------------------------------------------------- |
| app-entries | Desktop entry overrides from `games_app_entry_overrides`, as in the [desktop](../desktop/README.md) role                     |
| apt         | Native gaming packages                                                                                                       |
| bedrock     | Minecraft Bedrock launcher and its desktop entry: [Minecraft (Bedrock)](#minecraft-bedrock)                                  |
| flatpak     | The flatpak package, flathub remote, applications (updated to the latest release each run), extensions and overrides         |
| gamemode    | `/etc/gamemode.ini` and `gamemode` group membership: [GameMode](#gamemode)                                                   |
| heroic      | Heroic install path and the store token-refresh timer                                                                        |
| lutris      | Lutris default install path, gamescope settings and `DXVK_HUD=0` for every game                                              |
| retroarch   | Libretro cores, BIOS, settings, per-core overrides, playlists and thumbnails: [RetroArch](#retroarch)                        |
| retroid     | `syncretroid`, the handheld sync command, installed on the controller: [Handheld sync](#handheld-sync-retroid-pocket-flip-2) |
| steam       | World of Warcraft as a Steam game, its addons and its Steam Controller layout: [World of Warcraft](#world-of-warcraft)       |

## Variables

Host-settable values are in [defaults/main.yml](./defaults/main.yml), each commented. [vars/main.yml](./vars/main.yml)
is not host-settable (see [Notes](#notes)).

Site data the role cannot detect. The play asserts each one, because a wrong value produces no error:

| Variable                                            | Purpose                                                                                                                                                |
| --------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `games_retroarch_library_dir`                       | Mounted ROM library path. The play checks for `_BIOS/retroarch-system-folder`.                                                                         |
| `games_retroarch_controller`                        | A key of `games_retroarch_controllers`. Bindings are physical device indices, so a wrong pad binds wrong buttons. [Operations](#operations) reads them |
| `games_retroarch_video_refresh_rate`                | The panel's rate, as RetroArch's "Estimate Screen Refresh Rate" reports it. A wrong value is heard as audio drift                                      |
| `games_gamescope_resolution`                        | The panel's mode as WIDTHxHEIGHT (`xrandr --current`). Required when `games_gamescope_enabled` is on                                                   |
| `games_retroid_library_dir`, `games_retroid_serial` | Rendered into `syncretroid`. Required when `games_install_retroid_sync` is on                                                                          |

## Installed files

| Path                                                            | Purpose                                                                |
| --------------------------------------------------------------- | ---------------------------------------------------------------------- |
| `/etc/gamemode.ini`                                             | GameMode settings                                                      |
| `/etc/udev/rules.d/70-ansible-role-games-retroarch-input.rules` | Mouse and keyboard read access for RetroArch                           |
| `/etc/modules-load.d/ntsync.conf`                               | Loads `ntsync` at boot where the kernel ships it                       |
| `/usr/local/bin/syncretroid`                                    | Handheld sync wrapper, on the controller                               |
| `~/.local/bin/minecraft-bedrock-launch.sh`                      | Launches Minecraft (Bedrock), or focuses its window if already running |
| `~/.local/bin/heroic-refresh-tokens`                            | Refreshes Heroic's store tokens, run by `heroic-token-refresh.timer`   |
| `~/.local/share/gamescope-helpers`                              | The gamescope wrapper                                                  |
| `~/.local/share/bol-helpers`                                    | A vendored xrandr for BedrockOnLinux                                   |

## Gamescope

`games_gamescope_enabled` runs Lutris games, World of Warcraft and Minecraft (Bedrock) inside gamescope, for games that do not set the
fullscreen state themselves and so have GNOME's top bar and dock drawn over them. It costs about one frame of
latency, and works on X11 and Wayland. Off by default. With the flag off, Lutris's own gamescope settings are left
alone.

All three run the game in Steam's container runtime, where the flatpak portal resets `DISPLAY` and `WAYLAND_DISPLAY` to the
host's, so plain gamescope presents nothing (`Failed to get Xwayland server id` on X11, `Hooking has failed
somewhere!` on Wayland). The role puts a wrapper first on each sandbox's PATH that restores both; each file's header
comment says how.

| Constraint                     | Detail                                                                                                                                                                                       |
| ------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1280x720 window                | gamescope's default output size. The game runs but is not visible. `games_gamescope_resolution` sets the size, asserted rather than probed: a run without a logged-in session cannot read it |
| Keyboard map                   | The nested server takes its keymap from `games_gamescope_xkb_options`, not the session. A running game keeps the map it started with                                                         |
| BedrockOnLinux's own setting   | Its "Gamescope arguments" setting outranks the role's, and `0`, `off` or `false` there disables gamescope. Clear it in the launcher's GUI                                                    |
| `/proc` shows the host display | `/proc/<pid>/environ` shows the host's `DISPLAY` even when the game is on gamescope's. Check the window on gamescope's display instead ([Operations](#operations))                           |
| Screenshots                    | `import -window root` captures a fullscreen Vulkan window as black. Use gamescope's own ([Operations](#operations)), to a path inside `~/.var/app/<app-id>/data`                             |
| Log noise                      | `[gamescope-brokey]` is the flatpak's binary name, and `Starting headless backend` is the nested server, not the output backend. Neither indicates a fault                                   |

## GameMode

`games_gamemode_inhibit_screensaver` is false, so `gamemoderun` holds no screensaver inhibitor and GNOME can blank
and suspend during play. Tiling sessions have no `org.freedesktop.ScreenSaver`, so it has no effect there.

| Constraint                        | Detail                                                                                                                                              |
| --------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| User file wins                    | `~/.config/gamemode.ini` overrides `/etc/gamemode.ini`                                                                                              |
| Helpers need the `gamemode` group | Without it the daemon applies no governor, pinning or split-lock change and logs `Not authorized`. The tag adds `games_gamemode_users`              |
| The grant is account-wide         | Any process of a group member can run the root helpers without a prompt, and a change made outside the daemon is never reverted                     |
| Host-wide effect                  | While any game is registered, every core runs the `performance` governor and split-lock mitigation is off                                           |
| A crashed daemon keeps game state | Restore values are held in memory only. A replacement daemon takes the game-time values as its baseline                                             |
| Lutris games                      | Host-wide settings apply, but per-process ones (ioprio, pinning) do not reach the game                                                              |
| The screen still does not blank   | The game holds its own inhibitor. The limit above that is `desktop_idle_backstop_minutes` in the [desktop role](../desktop/README.md#idle-backstop) |

## RetroArch

**Close RetroArch before running the play.** It rewrites `retroarch.cfg` and its core options on exit, overwriting
what the play set. The `retroarch` tag asserts it is not running.

| Owned                                     | Detail                                                                                                                                                                                                 |
| ----------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `retroarch.cfg`, per key                  | Only the keys in `games_retroarch_required_settings`. Other settings changed in the app persist                                                                                                        |
| The cores directory                       | From the nightly buildbot, refetched every run. The set is the desktop (x64) column of the [til notes](https://github.com/andornaut/til/blob/main/docs/retro-games.md#cores). Unused cores are removed |
| The BIOS set                              | Copied from the library into RetroArch's `system/`                                                                                                                                                     |
| The playlists                             | Generated from the library, not scanned in the app, so a new ROM needs a rerun of the `retroarch` tag                                                                                                  |
| Per-core overrides and core options       | Under `config/<library_name>/`, the name the core reports at runtime. Core options are enforced per key                                                                                                |
| The shared thumbnail cache in the library | The only RetroArch output hosts share. Only a host whose mount is writable downloads into it. The directory must already exist                                                                         |
| A udev input rule                         | Session read access to mice and keyboards, which `input_driver = udev` needs for the menu pointer and lightgun. It also hides an idle KVM virtual HID that would take mouse slot 0                     |

| Constraint                        | Detail                                                                                                                                                                                                      |
| --------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| The library can be read-only      | Every writable path (saves, states, `system/`, cache) stays under `~/.var/app/org.libretro.RetroArch/config/retroarch`                                                                                      |
| Swapping a core orphans its saves | Saves and states are keyed by `library_name`. States cannot migrate; battery saves only within an emulator family. Move battery saves by hand                                                               |
| Zip entries                       | A `.zip` is listed by its own path, so RetroArch does not open every archive over the network mount                                                                                                         |
| Multi-disc games                  | Cores that read `.m3u` get automatic disc swap. 3DO and GameCube entries point at disc 1                                                                                                                    |
| Read capabilities from the build  | Rewind and preemptive frames come from the `.info` file ([Operations](#operations)). Core options are undocumented: read them from the built core with `strings`                                            |
| ParaLLEl                          | Needs its `rdp-plugin` option set to `parallel` and the `video_driver` override set to vulkan together                                                                                                      |
| Thumbnail directory permissions   | Must be setgid and in the library's group, or the share does not serve what RetroArch creates. The play cannot check this                                                                                   |
| VRR                               | Set `vrr_runloop_enable` in `games_retroarch_extra_settings` on a VRR panel, and enable VRR for the display (compositor setting, or `Option "VariableRefresh"` under X11). On a fixed-refresh panel use BFI |
| Helper scripts                    | Run by hand to debug one stage: [files/README.md](./files/README.md)                                                                                                                                        |

## Minecraft (Bedrock)

BedrockOnLinux, installed from its release flatpak bundle, with a desktop entry that launches the game directly.
The release lookup uses the optional [GitHub API token](../../docs/reference/credential-setup.md#github-api-token).
`ntsync` is loaded where the kernel ships it: Wine 11 has no other fast synchronization path.

## World of Warcraft

Where `games_wow_prefix` contains World of Warcraft, the `steam` tag registers Battle.net as a non-Steam game named
World of Warcraft, so that Steam applies the controller layout. It also installs an application menu entry and a
desktop icon that start it. Steam does not have to be open. Battle.net and the game are installed by hand, in that
prefix.

**Quit Steam before the first run.** Steam overwrites its list of games when it exits, so while it runs the play
leaves the entry as it is, warns and applies the rest. Later runs change nothing there, unless a setting below
changes. The play never closes Steam or the game, and says what to restart.

| Constraint             | Detail                                                                                                                                           |
| ---------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| Starting               | Press Play in Battle.net, which must be logged in                                                                                                |
| Proton                 | Steam picks the version and updates it: Proton Experimental, unless its default was changed in Steam                                             |
| Launch options         | The role writes them (`games_wow_launch_options` in [vars/main.yml](./vars/main.yml)), and a change made in Steam is overwritten by the next run |
| Accounts               | Every Steam account that has signed in on the host gets the entry                                                                                |
| Sandbox                | Steam gets the prefix read-write and the gamescope wrapper read-only, not the home                                                               |
| Quitting               | Battle.net's background programs exit about 30 seconds after the game. Steam shows it as running until then                                      |
| One launcher at a time | Do not start Battle.net from the same prefix in another launcher while it runs                                                                   |
| Nothing is removed     | Uninstalling the game leaves the entry. Remove it in Steam                                                                                       |

Steam shows a non-Steam game with a name, an icon and artwork. The play downloads the covers, the background and the
logo from Blizzard's page for the game, where a file is missing, and Steam shows them after a restart. Delete a file
in `userdata/<account>/config/grid/` to fetch it again. Steam has no place for a description, developer or release date
of such a game.

### World of Warcraft addons

The `steam` tag installs each addon in `games_wow_addons` into every game version directory the
prefix holds (`games_wow_flavors` in [vars/main.yml](./vars/main.yml)), at the newest release CurseForge
publishes for that version.

| Constraint         | Detail                                                                                                                             |
| ------------------ | ---------------------------------------------------------------------------------------------------------------------------------- |
| Source             | CurseForge's site API, which needs no key. Its search does, so each entry carries the project ID                                   |
| Release            | The newest file marked release (not beta or alpha) for the directory's `gameVersionTypeId`                                         |
| Updates            | Each run compares the file against `Interface/AddOns/.curseforge-<name>.json` and replaces the addon's directories when it changed |
| Disk space         | Downloads go to a temporary directory under `World of Warcraft/`, which needs room for the largest archive                         |
| Saved variables    | Kept: they live under `WTF/`, which is never touched                                                                               |
| Nothing is removed | An addon dropped from the list stays installed                                                                                     |
| Unreachable        | A warning; installed releases stay as they are                                                                                     |
| New game version   | A directory missing from `games_wow_flavors` gets no addons                                                                        |

### Steam Controller

Each run installs the latest release of two addons of ours for World of Warcraft Forever. Neither needs the other:

| Addon                                                                               | Detail                                                                                                                   |
| ----------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| [Gamepad Auto Bars](https://github.com/andornaut/GamepadAutoBars)                   | For the game's Gamepad (Alpha) mode. Options are at `/gab`                                                               |
| [Steam Controller Companion](https://github.com/andornaut/SteamControllerCompanion) | For the Steam Controller, with a controller layout that is installed beside Steam's own templates. Options are at `/scc` |

| Constraint        | Detail                                                                                                                                                                                                                                   |
| ----------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Selection         | Automatic for `games_steam_controller_serial`, in World of Warcraft only, unless a layout was picked for the game in Steam. Otherwise pick it in the game's controller settings in Steam                                                 |
| First run         | Steam creates the directories, so sign in to Steam once before running the `steam` tag                                                                                                                                                   |
| Raw device        | The launch options hide the controller itself from the game where `games_steam_controller_serial` is set, or each button could also act without the layout                                                                               |
| Personal settings | `games_steam_controller_tuning` changes vibration, gliding and pointer speed in the installed copy, so updates of the layout still arrive. Edits made to the layout in Steam are saved as a layout of their own, which replaces this one |
| New layout        | Steam reads layouts at startup. Restart it after a change                                                                                                                                                                                |
| New files         | Restart WoW after an addon gains files. Files an addon no longer has are removed                                                                                                                                                         |

## Handheld sync (Retroid Pocket Flip 2)

Use the [handheld guide](./files/retroid/README.md) to sync the device manually.

The `retroid` tag installs `/usr/local/bin/syncretroid` on the controller, where the handheld is plugged in. It runs
the script from this checkout, so an edit to the script or its data applies without rerunning the tag. Rerun it
when the checkout moves or `games_retroid_library_dir` or `games_retroid_serial` changes.

## Notes

| Constraint                           | Detail                                                                                                                                         |
| ------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| `vars/main.yml` is not host-settable | Role vars outrank `host_vars`. It holds the canonical RetroArch data, paths and application IDs                                                |
| Handheld settings                    | The sync reads role vars and the device profile. Per-host desktop settings apply only to desktops.                                             |
| Dicts are replaced                   | A `host_vars` override of a dict must restate the whole value. `games_retroarch_extra_settings` is the exception, combined key by key          |
| A flag turned off uninstalls         | Turning a `games_install_*` flatpak flag off uninstalls the application, its override and unused runtimes, and keeps its `~/.var/app` data     |
| Flatpak overrides are written whole  | A manual `flatpak override --user` edit is lost on the next run                                                                                |
| Encrypted home must be mounted       | The run fails before any change if `games_user`'s ecryptfs home is locked. Log in as `games_user`, or run `ecryptfs-mount-private`, and re-run |

## Setup

1. Set the per-host [variables](#variables) in `host_vars`.
1. In Battle.net, set "When I launch a game" to exit, or its window stays open behind the game.
1. In BedrockOnLinux, clear the "Gamescope arguments" setting.
1. Create the library's thumbnail directory, setgid and owned by the library's group. The role never creates it.

## Operations

```bash
# Read a new pad's indices from its autoconfig profile, then add it to games_retroarch_controllers
flatpak run --command=grep org.libretro.RetroArch -E '^input_(r_y_minus_axis|r_y_plus_axis|l3_btn|r3_btn)' \
  "/app/share/libretro/autoconfig/udev/Microsoft_X-Box_Series_XS_pad.cfg"

# List which cores support rewind and preemptive frames
grep savestate_features <info_dir>/*_libretro.info

# Check for a game window on gamescope's nested display
DISPLAY=:1 xwininfo -root -children

# Take a screenshot from the running gamescope
flatpak run --command=/usr/lib/extensions/vulkan/gamescope/bin/gamescopectl \
  --env=GAMESCOPE_WAYLAND_DISPLAY=gamescope-0 <app-id> screenshot <path>
```
