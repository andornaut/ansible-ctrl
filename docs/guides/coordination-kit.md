# Coordination Kit

Ansible Control is a standalone Coordination Kit project: this checkout is its own root and `package.json` pins the
CLI. Install it with `npm ci --ignore-scripts`; `make clean` removes it with `node_modules/`.

In the agent session that will own the role, start from the primary checkout. Keep `root` set to it, including from
linked worktrees.

```sh
root="$(pwd -P)"
ck() {
    node "$root/node_modules/@andornaut/coordination-kit/dist/cli.js" --root "$root" "$@"
}
ck --version
ck role join ansible-ctrl
```

The project has one role, addressed as `ansible-ctrl`, and review is off.
`role join ansible-ctrl` binds the session; `role join` alone resumes the binding. To
move the role between harnesses, follow the [handoff workflow][handoff]. A single user request
authorizes the selected transfer. Open from the bound source or an authorized plain operator
shell, join the target, verify the source is safely parked or ended, record readiness, then
send and complete from the target. A source note is needed only for ephemeral recovery information. The registry and the
[filesystem journal][store] stay in the primary checkout under the ignored
`.coordination-kit/registry.json` and `.coordination-kit/coordination/` paths.

The bundled skills let you ask to start, resume, or check the status of an item by
description. `work list TEXT` finds the item ID. Run `ck msg inbox` to collect queued
messages.

With review off, the role reviews the candidate and integrates it through the
repository's existing fast-forward workflow on `origin/main`.
Run `make lint` and `make test`, then push with Git.

`ck work new ac-NNNN` writes a [work file][work-file]; commit it to `main`. Record the user's
build approval with `ck work start ID` before implementing, fill in Verification before running
checks, and commit the work file with the implementation.
Record the checked candidate with `ck work ready ID --summary TEXT --evidence REF`. Once
the work file on `main` says `done` and CI passes for that commit, close the item with
`ck work verify ID`, which waits for CI. With `workSync` enabled, each work transition
publishes the journal to the `coordination-kit-work` branch; resolve a conflict with
`ck work sync --resolve ID=local|published`. [Coordination Kit workflow][workflow]

[store]: https://github.com/andornaut/coordination-kit/blob/v24.7.0/docs/reference/store.md#location
[work-file]: https://github.com/andornaut/coordination-kit/blob/v24.7.0/docs/reference/work-files.md
[workflow]: https://github.com/andornaut/coordination-kit/blob/v24.7.0/docs/guides/standalone.md
[handoff]: https://github.com/andornaut/coordination-kit/blob/v24.7.0/docs/reference/commands.md#handoffs
