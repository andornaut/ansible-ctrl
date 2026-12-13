# ansible-role-bspwm

Installs [BSPWM](https://github.com/baskerville/bspwm) and the X11 utilities its session requires, on Ubuntu.

## Usage

Applied by `desktop.yml` when `desktop_environment == "bspwm"`.

```bash
make desktop
make desktop -- --tags bspwm
```

## Tags

| Tag         | Description                                                                                                                                                     |
| ----------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| app-entries | Desktop entry overrides for the applications this role installs, from `bspwm_app_entry_overrides`; same mechanism as the [desktop](../desktop/README.md) role's |
| autostart   | XDG session startup and restart policy for Insync and the Polkit agent.                                                                                         |
| bspwm       | Everything in this role                                                                                                                                         |
| x11         | X11 packages and build dependencies, but not the source builds                                                                                                  |

## Variables

See [defaults/main.yml](./defaults/main.yml). Each `bspwm_projects` entry takes an optional `version`
(a tag, branch or commit), defaulting to `HEAD`.

## Installed files

| Path                                               | Purpose                                                                                                                    |
| -------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| `/usr/local` (binaries, man pages, completions)    | BSPWM and the [baskerville](https://github.com/baskerville) tools in `bspwm_projects`, built from source                   |
| `/usr/local/bin/bspwm-session`                     | The X session command that `bspwm.desktop` names                                                                           |
| `/usr/local/share/xsessions/bspwm.desktop`         | Session entry for the display manager                                                                                      |
| `/usr/local/lib/systemd/user/bspwm-session.target` | Held by `bspwm-session` while bspwm runs. Binds `graphical-session.target`, so the session units start and stop with bspwm |

## Autostart

The session activates systemd's `xdg-desktop-autostart.target`. Add or remove apps in
`~/.config/autostart`. systemd generates the user services from those and the system XDG
entries. Insync and the Polkit agent restart after they exit. Read their logs with
`journalctl --user -u app-insync@autostart.service` or by selecting the matching user unit.

The role retires the legacy dex call in `~/.config/bspwm/applications`. The new
autostart path takes effect at the next login. The session passes its logind ID to the
user manager so xss-lock can receive lock events.

## Notes

| Constraint            | Detail                                                                                                                                                                                 |
| --------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| X11-only              | This role owns the X11 tools that [niri](../niri/) replaces (`scrot`, `xsecurelock`, `xss-lock`, `xbacklight`), plus `dbus-x11` and `xorg`. Shared tools are in [desktop](../desktop/) |
| Locking               | [desktop](../desktop/README.md#idle-locking-and-suspend) sets the timeouts                                                                                                             |
| Locked encrypted home | This role stops if `bspwm_user`'s encrypted home is unmounted. Log in as that user or run `ecryptfs-mount-private`, then rerun.                                                        |
| Rebuilt on every run  | No installed-version check: every run clones and builds each of `bspwm_projects`                                                                                                       |
