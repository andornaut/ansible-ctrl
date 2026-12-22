# Coordination Kit

Ansible Control is a standalone Coordination Kit project: this checkout is its own root and `package.json` pins the
CLI. Install it with `npm ci --ignore-scripts`; `make clean` removes it with `node_modules/`.

Start each agent session from the primary checkout. Keep `root` set to it, including from linked
worktrees.

```sh
root="$(pwd -P)"
ck() {
    node "$root/node_modules/@andornaut/coordination-kit/dist/cli.js" --root "$root" "$@"
}
ck --version
ck crew join ansible-ctrl
```

The project has one crew, addressed as `ansible-ctrl`, and review is off. `crew join ansible-ctrl`
adds the session to the crew, and each command prints the next one. The registry and the
[filesystem journal][store] stay in the primary checkout under the ignored
`.coordination-kit/registry.json` and `.coordination-kit/coordination/` paths.

`ck work list TEXT` finds an item's ID. Run `ck msg inbox` to collect queued messages.

With review off, the session reviews the candidate and integrates it through the
repository's existing fast-forward workflow on `origin/main`.
Run `make lint` and `make test`, then push with Git.

`ck work new ac-NNNN` writes a [work file][work-file]; commit it to `main`. Once the user agrees
to the work, take the item with `ck work take ID` before implementing, fill in Verification before
running checks, and commit the work file with the implementation.
Record the checked candidate with `ck work ready ID --summary TEXT --evidence REF`. Once
the work file on `main` says `done` and CI passes for that commit, close the item with
`ck work close ID`, which waits for CI. With `workSync` enabled, each work transition
publishes the journal to the `coordination-kit-work` branch; resolve a conflict with
`ck work sync --resolve ID=local|published`. [Coordination Kit workflow][workflow]

[store]: https://github.com/andornaut/coordination-kit/blob/v25.1.0/docs/reference/store.md#location
[work-file]: https://github.com/andornaut/coordination-kit/blob/v25.1.0/docs/reference/work-files.md
[workflow]: https://github.com/andornaut/coordination-kit/blob/v25.1.0/docs/guides/standalone.md
