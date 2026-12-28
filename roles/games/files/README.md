# Helper scripts

The role calls the RetroArch, Lutris and Steam helpers from `../tasks/retroarch.yml`, `../tasks/lutris.yml` and
`../tasks/steam.yml`.
To debug one stage, run its helper directly. Each module docstring documents the inputs.

| Script                            | Purpose                                                                                          | Input                                                                        |
| --------------------------------- | ------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------- |
| `retroarch-probe-cores.py`        | Reports each installed core's `library_name` and extensions as JSON                              | Cores directory                                                              |
| `retroarch-generate-playlists.py` | Regenerates the `.lpl` playlists from the ROM library                                            | `RETROARCH_GENERATOR_CONFIG`                                                 |
| `retroarch-fetch-thumbnails.py`   | Fills the shared thumbnail cache from [thumbnails.libretro.com](https://thumbnails.libretro.com) | `RETROARCH_THUMBNAILS_CONFIG`                                                |
| `gen-fbneo-arcade-names.py`       | Regenerates the committed `fbneo-arcade-names.json`. Run by hand when fbneo adds games           | None. Needs network access                                                   |
| `3ds-intake.py`                   | Checks a 3DS image against No-Intro, and decrypts a card image or CIA into a `.3ds`. Run by hand | An image. Decryption reads `~/.3ds/aes_keys.txt`, and `seeddb.bin` beside it |
| `lutris-unset-game-env.py`        | Removes environment variables from each Lutris game's own `system.env`                           | `LUTRIS_UNSET_ENV_CONFIG`                                                    |
| `steam-register-game.py`          | Registers a program as a non-Steam game and chooses its controller layout                        | `STEAM_REGISTER_CONFIG`                                                      |
| `steam-tune-layout.py`            | Applies personal settings to a Steam controller layout                                           | `STEAM_TUNE_CONFIG`                                                          |
| `wow-install-addons.py`           | Installs each World of Warcraft addon's newest CurseForge release into every game version        | `WOW_ADDONS_CONFIG`                                                          |

| Constraint                | Detail                                                                                                                    |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| RetroArch order           | Probe cores, generate playlists, then fetch thumbnails.                                                                   |
| Writes to the ROM library | Only the thumbnail fetcher. Run it on the host whose mount is writable                                                    |
| Run inside the sandbox    | The probe and the Lutris script run inside their flatpak with `flatpak run --command=python3`. The others run on the host |

## RetroArch

Paths are those of a `--user` flatpak install. The generator and fetcher exit non-zero on a problem they detect.

```bash
config="$HOME/.var/app/org.libretro.RetroArch/config/retroarch"
info="$HOME/.local/share/flatpak/app/org.libretro.RetroArch/current/active/files/share/libretro/info"

# Probe the cores
cores=$(flatpak run --command=python3 org.libretro.RetroArch - "$config/cores" < retroarch-probe-cores.py)

# Regenerate the playlists
RETROARCH_GENERATOR_CONFIG=$(cat <<JSON
{
  "library_dir": "/media/nas/games",
  "playlist_dir": "$config/playlists",
  "cores_dir": "$config/cores",
  "info_dir": "$info",
  "cores": $cores,
  "systems": {"Nintendo - Game Boy": {"core": "gambatte", "extensions": ["zip"]}}
}
JSON
) ./retroarch-generate-playlists.py

# Fill the thumbnail cache
RETROARCH_THUMBNAILS_CONFIG=$(cat <<JSON
{"playlist_dir": "$config/playlists", "thumbnails_dir": "/media/nas/games/_Thumbnails"}
JSON
) ./retroarch-fetch-thumbnails.py
```

## 3DS intake

The azahar core loads only decrypted `.3ds` images. Verify the decrypted image: the No-Intro card DAT hashes
decrypted, untrimmed images.

| Constraint         | Detail                                                                                                                                        |
| ------------------ | --------------------------------------------------------------------------------------------------------------------------------------------- |
| Keys               | A Citra-format `aes_keys.txt` dumped from a console, at `~/.3ds/aes_keys.txt` or `--keys`. Read only for an encrypted source. Never committed |
| Seeds              | A digital title whose NCCH uses a seed also needs `seeddb.bin`, at `~/.3ds/seeddb.bin` or `--seeddb`                                          |
| Output             | Writes a new `.3ds` and verifies partition hashes. The destination must be new. Card images keep their full size, including padding.          |
| CIA                | Contents become the partitions of the same index. An update or DLC CIA, which holds no content 0, is refused                                  |
| An encrypted image | Never matches the card DAT. Decrypt it, then verify the result                                                                                |

```bash
./3ds-intake.py verify "Game (USA).3ds"
./3ds-intake.py decrypt "Game (USA).3ds" "/media/nas/games/Nintendo - Nintendo 3DS/Game (USA).3ds"
./3ds-intake.py decrypt "Game (USA) (eShop).cia" "/media/nas/games/Nintendo - Nintendo 3DS/Game (USA) (eShop).3ds"
```
