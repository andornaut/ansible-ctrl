# ansible-role-base

Installs base packages and system configuration common to every Ubuntu host.

## Usage

```bash
make base
make base -- --tags filectrl
```

`base.yml` applies this role to every host but the routers (`all:!routers`). On a new host it runs after
`make faramir` and before every other playbook, as [Usage](../../README.md#usage) orders them.

## Tags

| Tag                                               | Description                                                                                            |
| ------------------------------------------------- | ------------------------------------------------------------------------------------------------------ |
| btrfs                                             | Scrub, balance and daily snapper snapshots of every btrfs filesystem. See [btrfs](#btrfs)              |
| cloud-init                                        | Purges and pins `cloud-init`, and removes its state                                                    |
| disk-cleanup                                      | The `disk-cleanup` sweep and its weekly cron entry                                                     |
| fail2ban                                          | fail2ban and the sshd jail, from the `base_fail2ban_*` settings                                        |
| [filectrl](https://github.com/andornaut/filectrl) | File manager, from its newest GitHub release                                                           |
| [gog](https://github.com/andornaut/gog)           | Dotfiles manager, from its newest GitHub release                                                       |
| gpg-agent                                         | Lets every account's gpg-agent expand its secure memory                                                |
| lockdown                                          | Home directory modes, the login umask, and key-only SSH. See [Lockdown](#lockdown)                     |
| [mrs](https://github.com/andornaut/mrs)           | Command line secrets manager, from its newest GitHub release                                           |
| rasdaemon                                         | Hardware error recording, gated on `base_install_rasdaemon`                                            |
| snap                                              | Purges and pins snapd, and removes what it leaves behind                                               |
| ssh-client                                        | ssh client defaults: connect timeout, keepalives, GSSAPI                                               |
| storage-space-alert                               | The alert script and its hourly cron entry                                                             |
| sysctl                                            | Per-user inotify watch and instance limits, from `base_inotify_max_user_*`                             |
| systemd                                           | Unit timeout and restart defaults, the tmux pane process limit, journald retention, and the `/tmp` age |
| telemetry                                         | Purges and pins the telemetry and crash-reporting packages, and masks the crash-report units           |
| ubuntu-pro                                        | Turns off the apt-news fetch, leaving the client installed                                             |
| unwanted                                          | Purges and pins `base_unwanted_packages` ([vars/main.yml](./vars/main.yml))                            |

No tag: the apt configuration and package set, the motd-news opt-out, the timezone, the Caps Lock remap,
`cache-command` and the editor alternative. A `--tags` run skips them.

## Variables

See [defaults/main.yml](./defaults/main.yml).

| Variable                          | Purpose                                                                                                |
| --------------------------------- | ------------------------------------------------------------------------------------------------------ |
| `base_lockdown_ssh_port`          | The sshd port, 22 by default. See [Lockdown](#lockdown)                                                |
| `base_lockdown_ssh_port_move`     | `true` for the one run that moves sshd off the inventory's `ansible_port`. See [Lockdown](#lockdown)   |
| `base_account_exclude_homes`      | Placeholder homes of service accounts, excluded from the home-mode lockdown and the sweeps             |
| `base_btrfs_excluded_mountpoints` | btrfs mountpoints in `/etc/fstab` to leave alone, such as a backup device mounted only during a backup |
| `base_btrfs_nested_subvolumes`    | Paths created as their own subvolumes, so snapshots skip them. See [btrfs](#btrfs)                     |

## Shared task files

Three task files under [tasks/](./tasks) are entry points for the other roles, included by path:
`ansible.builtin.include_tasks: ../../base/tasks/<file>.yml`. The caller's `vars:` are the interface, so no input
carries the calling role's prefix.

| File                                                             | Purpose                                                                                                         |
| ---------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| [get_latest_release.yml](./tasks/get_latest_release.yml)         | Sets a fact to a repository's latest release. Inputs below                                                      |
| [require_tools.yml](./tasks/require_tools.yml)                   | `require_tools`: a list of `{name, probe, hint}`. Fails naming the tool and what installs it                    |
| [require_kernel_headers.yml](./tasks/require_kernel_headers.yml) | No inputs. Installs the headers DKMS builds against for the running kernel, and the metapackage that follows it |

`get_latest_release.yml` inputs:

| Input              | Detail                                                                                                                              |
| ------------------ | ----------------------------------------------------------------------------------------------------------------------------------- |
| `release_repo`     | Required. `owner/repo`                                                                                                              |
| `release_fact`     | Required. Name of the variable that receives the release object                                                                     |
| `release_api_base` | Optional. Default `https://api.github.com/repos`; a Forgejo forge such as Codeberg is `https://codeberg.org/api/v1/repos`           |
| `release_stable`   | Optional. `true` selects the first non-draft, non-prerelease entry on the first page of `/releases`. An empty match fails the task. |
| `github_token`     | Not passed by the caller. Read from the inventory and sent to `api.github.com` only                                                 |

Each include fetches its distinct URLs from the controller. Network errors and server failures are retried. GitHub
shares the anonymous quota by source address. A rate-limit failure reports the reset time or `Retry-After` when available.

## btrfs

Applies to every btrfs mountpoint in `/etc/fstab`, mounted or not, less `base_btrfs_excluded_mountpoints`. A host with
none installs nothing. The scrub and balance act on each filesystem once, through its first mountpoint, keyed by
filesystem UUID where the device is present; snapper takes every mountpoint, each subvolume being snapshotted on its
own.

| What                                                                                                                                             | Schedule                                        | Mail                                                                                              |
| ------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| `/usr/local/sbin/scrub-btrfs`, from `/etc/cron.d/ansible-role-base`                                                                              | Monthly, `base_btrfs_scrub_*`                   | Only on failure: a mountpoint not mounted, uncorrectable errors, or nonzero device error counters |
| `/usr/local/sbin/balance-btrfs`, btrfsmaintenance's filtered balance, from `/etc/cron.d/ansible-role-base`                                       | Weekly, `base_btrfs_balance_*`                  | Every run: it prints each step and exits 0, so the output is the only signal                      |
| snapper timeline, one config per mountpoint (`root` for `/`, otherwise the path with dashes), snapshots in `<mountpoint>/.snapshots` (root only) | Daily, keeping `base_btrfs_snapper_daily_limit` | None                                                                                              |

| Constraint                                 | Detail                                                                                                                                                                                              |
| ------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| A host with none left                      | Once `base_btrfs_mountpoints` is empty, both cron entries go; snapper's configs and timers stay                                                                                                     |
| An unmounted filesystem is skipped         | `balance-btrfs` checks each mountpoint with `mountpoint -q`: btrfsmaintenance's own script tests with `stat -f`, which reads an unmounted mountpoint as the filesystem holding it and balances that |
| Scrub and balance never overlap            | Both take btrfsmaintenance's per-filesystem lock, `/run/btrfs-maintenance-running.<fsid>`, so a balance waits for a scrub of the same filesystem                                                    |
| Nothing else runs                          | btrfsmaintenance's timers and refresh path unit, and `snapper-boot.timer`, are masked; snapper's apt hook is off (`DISABLE_APT_SNAPSHOT`)                                                           |
| Snapshots hold deleted data                | A deleted or overwritten file stays on disk until the oldest snapshot referencing it is pruned                                                                                                      |
| Nested subvolumes are not snapshotted      | A snapshot stops at a subvolume boundary; `.snapshots` is one                                                                                                                                       |
| Churning bulk data needs its own subvolume | List it in `base_btrfs_nested_subvolumes`: otherwise each daily snapshot holds what was deleted since, so a week of rotated camera recordings costs a week of space again. Its parent must exist    |
| An existing directory is not converted     | A listed path that exists and is not a subvolume fails the run. Convert it by hand with whatever writes there stopped (below)                                                                       |
| `.snapshots` needs the filesystem mounted  | Created on a run with it mounted; until then snapper's timeline fails in the journal                                                                                                                |
| Error counters are cumulative              | A scrub-corrected error on raid1 shows every month until reset with `btrfs device stats -z`                                                                                                         |
| Config names must be distinct              | Two mountpoints whose names collide (`/` and `/root`), or one containing whitespace, fail the run; exclude one                                                                                      |
| A swapfile needs its own subvolume         | The kernel refuses to snapshot a subvolume holding an active swapfile: `btrfs subvolume create /swap` and `btrfs filesystem mkswapfile` there                                                       |
| One mountpoint per subvolume               | fstab cannot show that two lines mount the same subvolume, and the two configs would prune each other's snapshots; exclude one                                                                      |

```bash
# List and restore from snapshots
snapper list-configs
snapper -c <config> list
cp -a <mountpoint>/.snapshots/<number>/snapshot/<path> <mountpoint>/<path>
```

```bash
# Convert a directory into a nested subvolume. The reflink copy shares the data blocks, so it
# takes seconds and no extra space; the space returns as the snapshots holding the old one are pruned.
mv <path> <path>.old
btrfs subvolume create <path>
chown --reference=<path>.old <path>
chmod --reference=<path>.old <path>
cp -a --reflink=always <path>.old/. <path>/
```

Stop writers before converting. Keep `<path>.old` until the reflink copy succeeds and you verify the replacement.

## Lockdown

| Constraint             | Detail                                                                                                                                                                                           |
| ---------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Home modes             | `0710` for new homes and `o-rwx,g-r` on each login account's existing home. Nothing below the home is changed, and a home the account does not own is left alone                                 |
| Session umask          | `002`, so a file created in a setgid share stays group-writable. A default, not a boundary                                                                                                       |
| Key-only SSH           | Password and keyboard-interactive authentication off, root login off                                                                                                                             |
| SSH key check          | For hosts reached over SSH with `sshd` installed, the role verifies key-only login from the controller. A failure stops the play and reports the `ssh-copy-id` command.                          |
| Port matches inventory | `base_lockdown_ssh_port` must equal `ansible_port`. To move it, run once with `base_lockdown_ssh_port_move=true`, then update `ansible_port`. The host's keys are pinned on the controller first |

## Notes

| Constraint             | Detail                                                                                                                                                                                                                                                  |
| ---------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Caps Lock remap        | Escape, at the console, in X11 and Wayland sessions, in GNOME, and at the device for programs reading raw scan codes. No user setting restores Caps Lock                                                                                                |
| Purged packages        | snap, cloud-init, telemetry, crash reporting and the `unwanted` set are pinned at a negative priority, so apt will not reinstall them as another's dependency                                                                                           |
| Unwanted set           | In [vars/main.yml](./vars/main.yml), so a host cannot opt out. Nothing a desktop metapackage depends on belongs in it                                                                                                                                   |
| Default-branch scripts | cache-command and storage-space-alert are unpinned; every run takes the current file                                                                                                                                                                    |
| Weekly sweep           | `disk-cleanup` also deletes rotated logs under `/var/log`, login accounts' thumbnail caches, unused flatpak runtimes, and unused Docker images, networks and build cache. It empties the default home Trash as its owner after symlink and mount checks |
| Unit start limit       | A unit that fails on every start stops after its second restart                                                                                                                                                                                         |
| tmux pane limit        | `base_tmux_pane_tasks_max` caps the processes and threads each pane runs at the same time. Takes effect at the user's next login, or after `systemctl --user daemon-reload`. A terminal outside tmux has no limit                                       |
| gpg-agent memory       | `/etc/gnupg/gpg-agent.conf` takes effect when an account's agent next starts: at its next login, or after `gpgconf --kill gpg-agent`                                                                                                                    |
| ssh client timeout     | Applies to ssh started outside Ansible (cron). Bounds the connect and banner exchange only                                                                                                                                                              |
| rasdaemon              | Off by default: it needs an EDAC memory controller, which non-ECC hardware lacks. On 0.8.4 `ras-mc-ctl`'s machine-check section fails; read the records with `sqlite3`                                                                                  |

The weekly Docker image prune skips images with the `keep` label.

## Operations

```bash
# The negative pins and cron jobs the role installs
cat /etc/apt/preferences.d/no-*
cat /etc/cron.d/ansible-role-base

# Run the installed maintenance scripts by hand
storage-space-alert
sudo /usr/local/sbin/disk-cleanup

# Hardware errors rasdaemon has recorded
ras-mc-ctl --errors

# The machine-check records, which the command above cannot print on rasdaemon 0.8.4
sudo sqlite3 /var/lib/rasdaemon/ras-mc_event.db 'select * from mce_record'
```
