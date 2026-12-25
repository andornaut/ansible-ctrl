---
title: Agent tools
read-when: You change the coding agents, Pi Roam, their MCP servers, provider keys or the Node versions they run on
updated: 2026-12-25
---

## Current state

The `dev` role installs the coding agents and gives all of them one list of MCP servers. It writes the provider API keys
to private files that Pi and Pi Roam read. Pi Roam runs as a user service on loopback and is reached from a phone
through an internal NGINX site. The [Faramir role](credential-broker.md) guards the agents. See the
[dev role](../../roles/dev/README.md).

## Decisions

### MCP servers

- One list serves every tool, and there is no choice per agent (ac-0068, ac-0088). The role writes each tool's file even
  where the tool is not installed (ac-0088).
- A server that the role did not add stays in the tool's own file. One dropped from the list is removed from every tool
  (ac-0068, [MCP servers](../../roles/dev/README.md#mcp-servers)).
- Brave Search runs as one container that holds the API key, because Pi Roam's configuration accepts neither headers nor
  `env`. The tools get only its address (ac-0086).
- That container has no authentication, so its port is published on loopback only and it refuses other host names
  (ac-0086).
- Playwright, local-llm and local-embed also run as one container each, because a container per session added up to about
  a hundred with many agents open. Local-vision stays per session, because its HTTP mode accepts requests from any web
  page and it reads files ([MCP servers](../../roles/dev/README.md#mcp-servers)).
- Brave Search offers web and news search only, and a script loaded into it caps the number of results, because the
  server has no setting for their size (ac-0088).
- LibreChat keeps a Brave container of its own on its isolated network (ac-0086).

### Provider keys and trust

- Each key has its own file in a directory that Faramir blocks. The role writes only the file names into the
  configurations of Pi and Pi Roam, not the keys (ac-0074, ac-0075, ac-0081).
- The keys are in files because a brokered command cannot host an interactive agent (ac-0074).
- Pi is the agent for using several providers, and it uses the keys in every session (ac-0075, ac-0087).
- Faramir blocks the Pi commands that print resolved keys (ac-0075).
- Codex and Claude Code get a trust entry for each project in the listed parent folders. Pi and Vibe need none, because
  one entry for the parent covers its projects. A project marked untrusted in Codex stays so (ac-0071).

### Pi Roam

- It is published through NGINX on the trusted networks, not through its vendor's cloud gateway (ac-0065).
- The unit restarts after any exit, because `pi-roam stop` ends the supervised server cleanly (ac-0076).
- The installed `pi-roam restart` restarts the unit, because Pi Roam's own restart starts a server outside it.
  The role removes npm's own `pi-roam`, which would bypass this command in a shell on the same Node version
  ([pi_roam.yml](../../roles/dev/tasks/pi_roam.yml)).
- Its standard output is discarded, because each start prints a sign-in link for the owner. Errors reach the journal
  ([pi-roam.service](../../roles/dev/files/pi-roam.service)).
- Each run installs the latest release from npm, because the shell installer's stable channel lags behind (ac-0079).
- It runs on its own Node version, `dev_pi_roam_node_version` ([defaults](../../roles/dev/defaults/main.yml)).
- `dev_pi_roam_plugins` is the whole list of plugins that the role manages: an entry removed from it is uninstalled, and
  plugins added in the app stay (ac-0084, [Pi Roam](../../roles/dev/README.md#pi-roam)).
- The command stays at `~/.local/bin/pi-roam`, because the unit and the Faramir role both call it there (ac-0079). If it
  moved, the Faramir role would skip loading its guard into a running server without an error
  ([broker.yml](../../roles/faramir/tasks/broker.yml)).

### Other tools

- The system-wide Node is the newest LTS from NodeSource, with the major version read from Node's release list, so a new
  LTS needs no edit. npm keeps installing global tools in `/usr/local` (ac-0085).
- nvm and `dev_node_version` stay for the repositories that pin a version (ac-0085). The Chrome DevTools MCP server also
  runs on `dev_node_version`, and nvm installs Pi Roam's Node ([mcp.yml](../../roles/dev/tasks/mcp.yml),
  [pi_roam.yml](../../roles/dev/tasks/pi_roam.yml)).
- Vibe's telemetry, update checks and commit signatures are turned off in the managed configuration, which overrides the
  user's own (ac-0054, [Mistral Vibe](../../roles/dev/README.md#mistral-vibe)).

## Limits

- OpenRouter is mapped for Pi and Pi Roam but stays unconfigured until its key is in the store and in `dev_ai_api_keys`
  (ac-0075, [vars](../../roles/dev/vars/main.yml)).
- The role leaves the `node-*` packages that came with Ubuntu's npm. The operator removes them by hand (ac-0085).
- Claude Code records no refusal of trust, so a project refused there is trusted by the next run (ac-0071).
- An upgrade of Pi Roam restarts it and interrupts its sessions ([Pi Roam](../../roles/dev/README.md#pi-roam)).
