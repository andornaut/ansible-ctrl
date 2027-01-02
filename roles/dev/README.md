# ansible-role-dev

Installs development tools and programming languages on Ubuntu.

Reasons for past decisions: [Agent tools](../../docs/summaries/agent-tools.md).

## Usage

```bash
make dev
make dev -- --tags rust
```

## Tags

| Tag                                                             | Description                                                                                                                                                                                                                                    |
| --------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| ai_api_keys                                                     | Writes `dev_ai_api_keys` to files private to `dev_user` and points Pi and Pi Roam at them. The dotfiles' `ai --api` reads them too                                                                                                             |
| [agent_kits](https://github.com/andornaut/coordination-kit)     | `coordination-kit` and `delivery-kit` in `~/.local/bin`, each run installing the latest version from npm. They need Node 26.15.1 or later on `PATH`. See [Agent kit services](#agent-kit-services)                                             |
| [ai_attributions](https://github.com/andornaut/ai-attributions) | Daily cron job that rewrites every checkout's AI attributions and force-pushes them, gated on `dev_install_ai_attributions`. See [ai-attributions](#ai-attributions)                                                                           |
| [ai_maintainer](https://github.com/andornaut/ai-maintainer)     | Installs ai-maintainer and configures its weekly job when `dev_install_ai_maintainer` is enabled. See [Agent configuration](#ai-maintainer-agent).                                                                                             |
| cron                                                            | Creates or removes the shared cron file according to both job flags.                                                                                                                                                                           |
| [android_sdk](https://developer.android.com/tools)              | Android command line tools, platform and build-tools, gated on `dev_install_android_sdk`                                                                                                                                                       |
| [antigravity](https://antigravity.google/)                      | Google Antigravity IDE, gated on `dev_install_antigravity`, and the `agy` CLI, gated on `dev_install_antigravity_cli`                                                                                                                          |
| app-entries                                                     | Desktop entry overrides from `dev_app_entry_overrides`, the same mechanism as the [desktop](../desktop/README.md) role's. Only where `desktop_environment` is set                                                                              |
| apt                                                             | Development tools and build headers: `git` and its helpers, `gh`, `adb`, `jq`, `shellcheck`, `snmp`, `wireshark`, the database clients, `-dev` packages                                                                                        |
| [claude](https://code.claude.com/docs)                          | AI coding assistant, with [chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp) registered at user scope: an `--isolated` Chrome, no telemetry. See [llama.cpp MCP](#llamacpp-mcp)                                      |
| [codex](https://github.com/openai/codex)                        | OpenAI Codex CLI. Not updated once installed: `codex` updates itself                                                                                                                                                                           |
| [go](https://go.dev/)                                           | Go toolchain                                                                                                                                                                                                                                   |
| [grok](https://docs.grok.com/build/overview)                    | Grok Build CLI, also linked as `agent`, `gork` and `cursor-agent`. Not updated once installed: `grok` updates itself                                                                                                                           |
| java                                                            | [OpenJDK](https://openjdk.org/) 17 and 21                                                                                                                                                                                                      |
| javascript                                                      | The latest [Node.js](https://nodejs.org/en) LTS system-wide, from [NodeSource](https://github.com/nodesource/distributions), and [nvm](https://github.com/nvm-sh/nvm), with `dev_node_version` installed under `~/.nvm` and set as the default |
| [pi](https://github.com/earendil-works/pi)                      | Pi coding agent, in `~/.local/bin`. Each run updates it and the extensions, and installs those in `dev_pi_extensions`                                                                                                                          |
| [pi_roam](https://docs.earendil.com/pi/latest/roam)             | Pi Roam agent server with a web app, gated on `dev_install_pi_roam`. See [Pi Roam](#pi-roam)                                                                                                                                                   |
| [python](https://www.python.org/)                               | Python 3 with pip, venv, pipenv, and [uv](https://github.com/astral-sh/uv)                                                                                                                                                                     |
| [qemu](https://www.qemu.org/)                                   | QEMU with OVMF and swtpm for x86 VMs, gated on `dev_install_qemu`; adds `dev_user` to `kvm`                                                                                                                                                    |
| [ruby](https://www.ruby-lang.org/)                              | Ruby with [chruby](https://github.com/postmodern/chruby), [ruby-install](https://github.com/postmodern/ruby-install), and `dev_ruby_version` built under `~/.rubies`, with [Bundler](https://bundler.io/)                                      |
| [rust](https://rust-lang.org/)                                  | Stable Rust via [rustup](https://rustup.rs/), updated every run                                                                                                                                                                                |
| [vibe](https://github.com/mistralai/mistral-vibe)               | Mistral Vibe CLI, installed and upgraded with uv. See [Mistral Vibe](#mistral-vibe)                                                                                                                                                            |
| [virtualbox](https://www.virtualbox.org/)                       | Virtualization platform, from Oracle's apt repo, gated on `dev_install_virtualbox`                                                                                                                                                             |
| [vscode](https://code.visualstudio.com/)                        | Visual Studio Code                                                                                                                                                                                                                             |

## Variables

See [defaults/main.yml](./defaults/main.yml).

| Variable                                       | Purpose                                                                                                                                                                              |
| ---------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `dev_install_*`                                | One flag per optional tool, default `false`                                                                                                                                          |
| `dev_node_version`                             | Copies the `.nvmrc` pin of the JavaScript repositories                                                                                                                               |
| `dev_pi_roam_node_version`                     | The Node Pi Roam runs on, installed with nvm. Pi Roam and its plugins can need a newer one than `dev_node_version`                                                                   |
| `dev_ruby_version`, `dev_bundler_version`      | Copy the pins in mdtoc and til (`.ruby-version`, `Gemfile.lock`'s `BUNDLED WITH`). Raising one there does not raise it here                                                          |
| `dev_android_sdk_cmdline_tools_build`          | Build number of the Android command line tools archive, raised by hand: Google publishes no alias for the newest. Installed only where `cmdline-tools/latest/bin/android` is missing |
| `dev_ai_maintainer_*`, `dev_ai_attributions_*` | Cron schedule, source directories and flags of the two cron jobs                                                                                                                     |
| `dev_ai_maintainer_project_script_path`        | Local ai-maintainer checkout that is symlinked when present, instead of a download                                                                                                   |
| `dev_llamacpp_mcp_*`                           | Network, URLs, versions, models, readable directories and uids of the [llama.cpp MCP](#llamacpp-mcp) servers                                                                         |

## Mistral Vibe

The `vibe` tag installs and upgrades the CLI for `dev_user` with uv and Python 3.14.
Vibe discovers global skills in `~/.agents/skills/` and project skills in `.agents/skills/`
natively. Existing Claude Code links point to the same global skills.

The [local managed configuration](https://docs.mistral.ai/vibe/code/cli/admin-config#local-managed-config)
in `/etc/mistral-vibe/managed_config.toml` disables telemetry, update checks and generated Git
commit signatures. The role retains the user's config, skills and session logs in `~/.vibe/`, whose
directory is private. The `vibe` tag handles CLI updates. Sign in or configure a model separately.

## Pi Roam

`dev_install_pi_roam: true` installs Pi Roam for `dev_user` and runs it as the user unit `pi-roam.service` in the
desktop session. It has its own sessions and does not show those of the `pi` CLI. Agents run without a sandbox as
`dev_user`, so whoever signs in as the owner can run commands as that account.

| Subject        | Detail                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Network        | Listens on `127.0.0.1:8799`. The role does not enroll the machine in Radius, Earendil's cloud gateway                                                                                                                                                                                                                                                                                                                                                                           |
| Phone access   | Add a [`letsencrypt_nginx_websites`](../letsencrypt_nginx/README.md#sites) entry with `proxy_port: 8799`, `websocket_paths: [/]` and `trusted_networks`. Never set `permit_untrusted_networks`                                                                                                                                                                                                                                                                                  |
| Host name      | Roam refuses names it does not know. Open <http://localhost:8799> on the host and add the site's name to Public address under Global's Settings                                                                                                                                                                                                                                                                                                                                 |
| First sign-in  | `pi-roam` prints a one-time owner link. Treat it as a password                                                                                                                                                                                                                                                                                                                                                                                                                  |
| Another device | Your settings, Sign-ins and security, Sign in another device shows a one-time QR code                                                                                                                                                                                                                                                                                                                                                                                           |
| Faramir        | The [faramir role](../faramir/README.md#agents) guards its agents through a plugin. Without it nothing is refused or redacted                                                                                                                                                                                                                                                                                                                                                   |
| Memory         | The server and its agents' commands share 16 GB (`MemoryMax`) and no swap. At the limit the kernel kills a process in the unit, normally the largest, and the rest keep running                                                                                                                                                                                                                                                                                                 |
| Plugins        | `dev_pi_roam_plugins` lists sources such as `git:github.com/andornaut/pi-roam-llama-cpp`. Each run updates every plugin to the newest commit of its default branch, unless its source names a version, and one removed from the list is uninstalled. Plugins added in the app stay. The role adds the Coordination Kit plugin, from the tag of its latest release, while each workspace runs the kit version it pins. Plugins run as `dev_user`, so list only sources you trust |
| Upgrade        | Each run installs the latest release from npm and restarts the unit, which interrupts running sessions. `make dev -- --tags pi_roam` upgrades only Pi Roam. `pi-roam restart` restarts the unit when it is running                                                                                                                                                                                                                                                              |

## Agent kit services

The `agent_kits` tag installs the user unit that each kit prints, in `/usr/local/lib/systemd/user`. A release that has no
command for it gets no unit.

| Unit                       | Purpose                                                                                           | Started by                                                                       |
| -------------------------- | ------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| `coordination-kit.service` | Wakes the agent sessions of every workspace. One serves the user                                  | The desktop session, and this role, which restarts it when it or the kit changed |
| `delivery-kit@.service`    | Delivers the projects of one workspace, each an instance. Its `PATH` is `dev_agent_kit_unit_path` | `delivery-kit runner start` in the workspace. The role starts and restarts none  |

Both stop at the last logout. The role enables `coordination-kit.service` for `graphical-session.target` instead of the
unit's own `default.target`, which the user manager reaches before an encrypted home is mounted.

The tag also writes Coordination Kit's bash completion to `~/.local/share/bash-completion/completions/coordination-kit`.

## ai-maintainer agent

The default cron invocation loads `dev_user`'s interactive Bash aliases and uses `claudeyoloapi`, from the dotfiles,
which must select Anthropic API authentication and Claude's print mode. The job fails if that alias is missing.

Set `dev_ai_maintainer_agent_command` and `dev_ai_maintainer_agent_flags` in inventory to override the launcher.
ai-maintainer splits both values into arguments and appends the prompt as the last argument. The launcher
must print the response to stdout. Cron includes `dev_user`'s `~/.local/bin` in its PATH.

## MCP servers

The `mcp` tag gives Antigravity, Claude Code, Codex, Pi, Pi Roam and Vibe the same MCP servers: `chrome-devtools`,
`playwright`, the [llama.cpp servers](#llamacpp-mcp), `brave-search` and `dev_mcp_extra_servers`. No standard file is
read by all of them, so the role writes each tool's own. Skills need no such step: `~/.agents/skills` serves Codex, Pi
and Pi Roam directly.

| Tool        | File                                     |
| ----------- | ---------------------------------------- |
| Antigravity | `~/.gemini/config/mcp_config.json`       |
| Claude Code | `~/.claude.json`                         |
| Codex       | `~/.codex/config.toml`                   |
| Pi          | `~/.pi/agent/mcp.json`                   |
| Pi Roam     | `~/.config/pi/server/default/mcp.json`   |
| Vibe        | `~/.vibe/config.toml`                    |
| The list    | `~/.agents/mcp.json`, rewritten each run |

| Subject         | Detail                                                                                                                                                                                           |
| --------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Your own        | A server the list does not name stays, and so do other settings, such as `env` or `enabled`, on one it does                                                                                      |
| Removal         | A server dropped from the list is removed from every tool. `~/.agents/mcp.json` records which ones the role added                                                                                |
| Extra servers   | `dev_mcp_extra_servers: {name: {url: http://...}}`. Never put a credential in it. Pi Roam refuses headers and `env`                                                                              |
| Reach           | Each server is available in every project, to every tool above. One without authentication, such as ha-mcp, is open to all these tools                                                           |
| Brave Search    | `dev_install_brave_search_mcp` runs one container that holds `brave_search_api_key`. It listens on loopback only. It offers web and news search, 10 and 5 short results at a time                |
| Playwright      | One container, `playwright-mcp`, serves every session on loopback, each with its own browser profile. `dev_playwright_mcp_*` sets its limits, which all sessions share, and closes idle browsers |
| Running session | A session started before the change keeps its servers                                                                                                                                            |
| Check           | `agy mcp list`, `claude mcp list`, `codex mcp list`, `pi mcp list`, `pi-roam config check`                                                                                                       |

## Trusted projects

`dev_trusted_project_parents` lists directories whose direct subdirectories Codex and Claude Code should trust. Both
record trust per project, so the `mcp` tag adds an entry for each and a new clone is trusted from the next run. A
project marked `untrusted` in Codex stays so, and removing a directory from the list revokes nothing. Pi and Vibe trust
everything under one entry, which their own trust prompt saves.

Coordination Kit trusts everything below these directories when it starts a session, including new clones. The
`agent_kits` tag writes the list to `~/.config/coordination-kit/config.json`, with `dev_coordination_kit_launch`.

A trusted project's hooks and MCP servers run without a prompt, so list only directories whose repositories you control.

## llama.cpp MCP

Gated on `dev_install_llamacpp_mcp` under the `mcp` tag. Three servers reach the
[homeautomation](../homeautomation/README.md) role's llama.cpp containers. Each runs from a locally built image under a
host account of its own. `local-llm` and `local-embed` are one container each for every session, `local-llm-mcp` and
`local-embed-mcp`, on loopback. `local-vision` runs per session as `docker run --rm`: over HTTP it would accept requests
from any web page, and it reads files.

| Server         | Account            | Project                                                                     | Tools                                                                                           |
| -------------- | ------------------ | --------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| `local-llm`    | `mcp-local-llm`    | [mcp-ollama-vllm](https://github.com/setheerwagen/local-ai-mcp-servers)     | `list_models`, `local_ask` and `local_structured` against any model the router lists. Text only |
| `local-embed`  | `mcp-local-embed`  | The same image, pointed at `llamacpp-embed`                                 | `local_embed` with `dev_llamacpp_mcp_embed_model`                                               |
| `local-vision` | `mcp-local-vision` | [mcp-local-vision](https://github.com/jshsakura/mcp-local-vision), a commit | `read_image`, `read_pdf` and `vision_doctor` against `dev_llamacpp_mcp_vision_model`            |

| Constraint     | Detail                                                                                                                                                                                                         |
| -------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Confinement    | `--cap-drop=ALL`, `no-new-privileges`, a read-only root filesystem with a `/tmp` tmpfs, and only `dev_llamacpp_mcp_network`                                                                                    |
| File access    | Only local-vision mounts anything: each allowed root, read-only at its own path. It reads what `other` or a group in `dev_llamacpp_mcp_vision_groups` can, gitignored files in that group's checkouts included |
| Root ACLs      | Each allowed root carries `user:mcp-local-vision:--x`, so the account can open a named file in a root it has no group on but cannot list it                                                                    |
| Docker access  | `dev_user` starts the containers, so it must be in the `docker` group                                                                                                                                          |
| Image tags     | The version plus a hash of the Dockerfile. Editing either rebuilds the image and updates its servers. Superseded images are not removed                                                                        |
| Model swap     | `LLAMA_ARG_MODELS_MAX` is 1, so naming a different model unloads the resident one, Assist's and Frigate's included                                                                                             |
| Temperature    | `local_ask` sends `temperature: 0` unless the call sets one, overriding a model preset's sampler                                                                                                               |
| Output budget  | A thinking model spends `max_tokens` on reasoning before the answer, and `think: false` reaches only Ollama. A small `max_tokens` on `local_ask` returns an empty answer with `finish_reason: length`          |
| Vision sampler | local-vision sends `temperature: 0.1` and `top_p: 0.9`, overriding the model preset's sampler. A thinking model may repeat itself, so `dev_llamacpp_mcp_vision_max_tokens` caps the run                        |
| local-llm      | Its `local_embed` fails: the router runs without `--embeddings`. Use local-embed                                                                                                                               |
| Vision model   | Must have a projector in `homeautomation_llamacpp_mmprojs`, or every image is rejected                                                                                                                         |
| Readable paths | local-vision compares paths without resolving symlinks, but a link out of a mounted root resolves to nothing in the container                                                                                  |
| Image size     | Downscaled to a 1568px long edge before it is sent                                                                                                                                                             |
| New sessions   | A session started before the servers were added does not list them                                                                                                                                             |

## ai-attributions

The cron job runs `apply --push` across the checkouts with `dev_ai_attributions_apply_flags`. With the default
`--quiet` flag, a clean sweep is silent.

| Constraint      | Detail                                                                                                              |
| --------------- | ------------------------------------------------------------------------------------------------------------------- |
| Signatures      | Re-emitted signed commits lose their signature                                                                      |
| Backups         | `refs/ai-attributions-backup/<timestamp>/` holds the pre-rewrite refs of the last four runs                         |
| Dirty checkouts | A checkout with uncommitted tracked changes is reported and skipped                                                 |
| Atomic push     | A rejected ref blocks the entire push for that repository. The job reports the failure and keeps the local rewrite. |
| Forks           | Skipped                                                                                                             |

## Notes

| Constraint           | Detail                                                                                                                                                                                                                                                                                                               |
| -------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Android SDK location | `dev_android_sdk_root` (`~/Android/Sdk`), where Android Studio also looks. x86_64 only                                                                                                                                                                                                                               |
| Two JDKs             | 21 answers a plain `java`. `android_sdk` sets `JAVA_HOME` to 17, which Gradle's Android plugin needs                                                                                                                                                                                                                 |
| Android CLI          | `cmdline-tools/latest/bin/android` installs the newest [Android CLI](https://developer.android.com/tools/agents/android-cli) under `~/.android` on first run and installs the SDK packages. `android update` upgrades it. `~/.androidrc` carries `--no-metrics`, which turns off its usage metrics and crash reports |
| SDK licenses         | `android sdk install` records the license of each package it installs. Gradle can only download packages whose license is already in `licenses/`                                                                                                                                                                     |
| chruby auto-switch   | A host without the exact Ruby `.ruby-version` names has nothing to switch to                                                                                                                                                                                                                                         |
| apt `nodejs`         | Kept alongside nvm for other users and the Ansible tasks, which do not source nvm                                                                                                                                                                                                                                    |
| VirtualBox off       | Clearing `dev_install_virtualbox` removes the KVM blacklist. The VirtualBox packages and modules stay; remove them by hand                                                                                                                                                                                           |
| VirtualBox on        | `dev_user` joins `vboxusers`, which USB passthrough requires, from its next login                                                                                                                                                                                                                                    |

## Operations

```bash
# Run ai-maintainer by hand
~/.local/bin/ai-maintainer --dry-run --verbose \
  --agent-command='bash -ic '\''claudeyoloapi "$@"'\'' --' --agent-flags=

# Scan every repository, including output for clean ones that the cron entry's --quiet suppresses
~/.local/bin/ai-attributions scan --agents-files --emdashes ~/src/github.com/andornaut/*

# Fix one repository, with or without publishing (the second prints the push command)
~/.local/bin/ai-attributions apply --push ~/src/github.com/andornaut/<repo>
~/.local/bin/ai-attributions apply ~/src/github.com/andornaut/<repo>

# Undo a rewrite
~/.local/bin/ai-attributions backups ~/src/github.com/andornaut/<repo>
~/.local/bin/ai-attributions restore <timestamp> ~/src/github.com/andornaut/<repo>
```
