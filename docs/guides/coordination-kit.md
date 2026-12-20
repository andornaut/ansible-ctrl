# Coordination Kit

Ansible Control is an app in Dev Workspace. Use the workspace's pinned Coordination Kit CLI
and `--root`, including from linked worktrees. The checkout's package pin is maintained separately.

In the agent session that will own the role, start from the primary checkout.

```sh
workspace="$(cd ../dev-workspace && pwd -P)"
ck() {
    node "$workspace/node_modules/@andornaut/coordination-kit/dist/cli.js" --root "$workspace" "$@"
}
ck --version
ck role join ansible-ctrl
```

The project is a single-role app addressed as `ansible-ctrl`, with short name
`ansictrl` and review off.
`role join ansible-ctrl` binds the session; `role join` alone resumes the binding. To
move the role between harnesses, follow the [handoff workflow][handoff]. A single user request
authorizes the selected transfer. Open from the bound source or an authorized plain operator
shell, join the target, verify the source is safely parked or ended, record readiness, then
send and complete from the target. A source note is needed only for ephemeral recovery information. Keep the registry and the
[filesystem journal][store] in the workspace checkout under the ignored
`.coordination-kit/registry.json` and `.coordination-kit/coordination/` paths.

The bundled skills let you ask to start, resume, or check the status of an item by
description. `work list TEXT` finds the item ID. Run `ck msg inbox` to collect queued
messages.

With review off, the role reviews the candidate and integrates it through the
repository's existing fast-forward workflow on `origin/main`.
Run `make lint` and `make test` before pushing.

`ck work new ansible-ctrl:ac-NNNN` writes a [work file][work-file]; commit it to `main`. Record the user's
build approval with `ck work start ID` before implementing, fill in Verification before running
checks, and commit the work file with the implementation.
Record the checked candidate with `ck work ready ID --summary TEXT --evidence REF`. Once
the work file on `main` says `done` and CI passes for that commit, close the item with
`ck work verify ID`. The workspace enables `workSync` for Ansible Control, so each work transition
publishes the journal to the `coordination-kit-work` branch; resolve a conflict with
`ck work sync ansible-ctrl --resolve ID=local|published`. [Coordination Kit workflow][workflow]

[store]: https://github.com/andornaut/coordination-kit/blob/v24.2.1/docs/reference/store.md#location
[work-file]: https://github.com/andornaut/coordination-kit/blob/v24.2.1/docs/reference/work-files.md
[workflow]: https://github.com/andornaut/coordination-kit/blob/v24.2.1/docs/guides/getting-started.md
[handoff]: https://github.com/andornaut/coordination-kit/blob/v24.2.1/docs/reference/commands.md#target-driven-handoff
