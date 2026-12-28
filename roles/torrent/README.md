# ansible-role-torrent

Installs [rtorrent](https://github.com/rakshasa/rtorrent) on the `torrent` hosts, and its transfer scripts and cron
jobs on the controller.

## Usage

```bash
make torrent

# The controller's scripts and cron jobs on their own
make torrent -- --limit faramir_controller
```

[torrent.yml](../../torrent.yml) applies the role to the `torrent` group, then
[tasks/controller.yml](./tasks/controller.yml) to `faramir_controller`. Use `--limit` to select a play. Add `--tags orgt` with the controller limit to reinstall only `orgt`.
The controller half's variables go in the controller's `host_vars`.

## Variables

See [defaults/main.yml](./defaults/main.yml).

| Variable                                               | Purpose                                                                                                                                           |
| ------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| `torrent_user`, `torrent_group`                        | Account rtorrent runs as, and the group owning its directories (defaults to `torrent_user`)                                                       |
| `torrent_root_directory`                               | Base directory for all torrent data. Required in each torrent host's `host_vars`: the controller play refuses a torrent host that does not set it |
| `torrent_incoming_directory`                           | Where rtorrent downloads to                                                                                                                       |
| `torrent_session_directory`                            | rtorrent's session directory                                                                                                                      |
| `torrent_download_rate_kib`, `torrent_upload_rate_kib` | Rate limits in KiB/s; 0 is unlimited                                                                                                              |
| `torrent_pieces_memory_max`                            | Address space for piece data. Page cache, so it need not fit in RAM; minimum 512M                                                                 |
| `torrent_port_range`                                   | Peer port range. The top of the range is also the DHT port                                                                                        |
| `torrent_local_user`                                   | Controller account that owns the cron jobs                                                                                                        |
| `torrent_local_incoming_directory`                     | Controller directory for synced downloads. Required                                                                                               |
| `torrent_local_watch_directories`                      | Controller directories to watch for `.torrent` files. Required                                                                                    |
| `torrent_local_synct_log_file`                         | Log of the `synct` cron job. Not rotated                                                                                                          |

## Installed files

On the `torrent` hosts:

| Path                                   | Purpose                                                                                                   |
| -------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| `~/.rtorrent.rc`                       | rtorrent configuration, in `torrent_user`'s home                                                          |
| `/etc/systemd/system/rtorrent.service` | rtorrent in a tmux session on a private socket. Sandboxed: no sudo, and read-only outside its directories |

On the controller:

| Path                                          | Purpose                                                                                                                                  |
| --------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| [`/usr/local/bin/mvt`](./templates/mvt)       | Upload `*.torrent` files from the local watch directories to a torrent host's watch directory                                            |
| [`/usr/local/bin/synct`](./templates/synct)   | Rsync completed downloads from every torrent host to the local incoming directory                                                        |
| [`/usr/local/bin/unrart`](./templates/unrart) | Extract rar and zip archives in a directory, never overwriting a file                                                                    |
| [`/usr/local/bin/orgt`](./templates/orgt)     | Ask the configured agent to organize incoming entries into the media libraries. Run by hand; entries still on a torrent host are skipped |
| `/etc/cron.d/ansible-role-torrent`            | `mvt` every 2 minutes; `synct` every 2 minutes, then `unrart` on success                                                                 |

## Scripts

| Constraint                         | Detail                                                                                                                                                        |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Failures do not stop a run         | `mvt`, `synct` and `unrart` warn, carry on past a failed host, file or archive, and exit non-zero at the end                                                  |
| Quiet mode                         | `--quiet` suppresses progress and keeps warnings and errors visible.                                                                                          |
| Concurrent transfers               | `mvt` refuses a concurrent upload. `synct` refuses a concurrent transfer from the same source.                                                                |
| `mvt` deletes what it uploads      | A `.torrent` goes to the first torrent host that accepts it. Files modified in the last 30 seconds wait for the next run                                      |
| `unrart` extracts rar and zip only | Other formats would be decompressed again on every pass. Only the first volume of a multi-volume RAR set is passed to `unrar`                                 |
| `orgt` signs off the batch         | Running it approves exactly the listed entries. Anything it would otherwise ask about stays in the incoming directory and is reported. `--dry-run` lists them |

### orgt agent

Pass at most one harness flag per run.

```bash
orgt --agy
orgt --claude
orgt --codex
```

The presets run non-interactively and bypass tool approvals. Claude and Codex load the invoking
user's Bash aliases `claudeyoloapi` and `codexyoloapi`. Those aliases select credentials.
`codexyoloapi` runs Pi with the OpenAI API key, because OpenAI refuses Codex to an organization with
the monthly API credits benefit. `--dry-run` lists eligible entries without launching the harness.

Plain `orgt` defaults to Claude. To change it, set `torrent_local_orgt_agent_command`,
`torrent_local_orgt_agent_flags` and `torrent_local_orgt_agent_stream_claude_json` in the controller's
`host_vars` and reapply the controller play. Use an executable on PATH or an absolute path, and
put each flag and value in its own list item. The [role defaults](./defaults/main.yml) show the
arguments for each preset. `orgt` runs the agent from the media library root and appends the prompt
as the final argument.

The Claude formatter uses `jq` to show tool calls as they happen and print the final report.
With the formatter disabled, `orgt` passes the agent's output through directly.

## Notes

| Constraint                    | Detail                                                                                                                                                            |
| ----------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Scripts cover the whole group | They name every torrent host, but only a run reaching the controller rewrites them. After adding a torrent host, run `make torrent -- --limit faramir_controller` |
| Templates are ShellChecked    | [tests/lint.sh](../../tests/lint.sh) renders Jinja2 to placeholders with `sed`, so a template Jinja2 cannot render still passes. `${#var}` breaks the render      |

## Operations

```bash
# Attach to the rtorrent UI on a torrent host
tmux -L rtorrent attach -t rtorrent
```
