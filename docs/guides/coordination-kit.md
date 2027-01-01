# Coordination Kit

Ansible Control is a standalone Coordination Kit project: this checkout is its own root and `package.json` pins the
CLI. Install it with `npm ci --ignore-scripts`; `make clean` removes it with `node_modules/`.

Start each agent session from the primary checkout. Keep `root` set to it, including from linked
worktrees.

```sh
root="$(pwd -P)"
ck() {
    node "$root/node_modules/@andornaut/coordination-kit/dist/cli.js" --workspace "$root" "$@"
}
ck --version
ck session join ansible-ctrl
```

The project has one role, addressed as `ansible-ctrl`. `session join ansible-ctrl` adds the session to it and
prints the rules for working here. The registry and the [filesystem journal][store] stay in the primary checkout
under the ignored `.coordination-kit/registry.json` and `.coordination-kit/coordination/` paths.

`ck work list --match TEXT` finds an item's ID. Run `ck msg list` to collect queued messages.

The session reviews its own change and integrates it through the repository's existing fast-forward
workflow on `origin/main`. Run `make lint` and `make test`, then push with Git.

`ck work new ac-NNNN` writes a [work file][work-file]; commit it to `main`. Once the user agrees
to the work, take the item with `ck work take ID` before implementing, fill in Verification before
running checks, and commit the work file with the implementation. Once the work file on `main` says
`done`, close the item with `ck work close ID`, which waits for CI. With `workSync` enabled, each
work transition publishes the journal to the `coordination-kit-work` branch; resolve a conflict with
`ck work sync --resolve ID=local|published`. [Running sessions][sessions]

[store]: https://github.com/andornaut/coordination-kit/blob/v0.38.0/docs/reference/store.md#location
[work-file]: https://github.com/andornaut/coordination-kit/blob/v0.38.0/docs/reference/work-files.md
[sessions]: https://github.com/andornaut/coordination-kit/blob/v0.38.0/docs/guides/run-sessions.md
