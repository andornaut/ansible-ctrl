---
title: Credential broker
read-when: You change which agents, projects, paths, commands or directories the faramir role covers
updated: 2026-12-24
---

## Current state

The `faramir` role installs the broker, configures it for each agent in `faramir_agents`, and enrols this checkout and
`faramir_extra_projects` on the controller. It blocks the listed paths and commands for agents, and gives a client group
access to the source directories so that brokered commands can run in them. See the
[faramir role](../../roles/faramir/README.md).

## Decisions

- A block must protect a credential that is worth the friction. Application folders without one are not blocked
  (ac-0073).
- SSH private keys are named one by one, not by prefix, so that public keys stay readable (ac-0073).
- `gh auth status` is allowed because it masks the token. `--show-token` and `-t` are blocked directly after it, but not
  after another flag (ac-0073, [Blocked commands](../../roles/faramir/README.md#blocked-commands)).
- The operator's files in the source directories get the client group, but modes stay as they are, so a private file
  stays private. Only each repository's top directory is opened, except hidden ones, because one with mode `0700` stays
  closed whatever its group (ac-0078,
  [Shared source directories](../../roles/faramir/README.md#shared-source-directories)).
- When an agent leaves `faramir_agents`, the role unenrols every project recorded for it and enrols it again for the
  remaining agents, if any. Faramir otherwise keeps the agent in the project's record, and its doctor fails on the
  missing files (ac-0077).
- A project other than this checkout and `faramir_extra_projects` then keeps only its own remaining agents (ac-0077,
  [vars](../../roles/faramir/vars/main.yml)).
- The guard is loaded into a running Pi Roam server during the run (ac-0070).
- An unreachable fleet host does not end the play (ac-0070). See the
  [faramir role](../../roles/faramir/README.md#usage).

## Limits

- Claude Code still runs the hooks of the projects it trusts. Blocking them would need a change in Faramir (ac-0072,
  [Trusted projects](../../roles/dev/README.md#trusted-projects)).
- An SSH key in `~/.ssh` with an unusual file name is not blocked until it gets its own entry
  ([Blocked home paths](../../roles/faramir/README.md#blocked-home-paths)).
- Removing a project from `faramir_extra_projects` does not unenrol it
  ([defaults](../../roles/faramir/defaults/main.yml)).
