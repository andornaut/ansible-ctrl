# Coordination Kit

`package.json` pins Coordination Kit 20.5.0 as a devDependency on its release tarball, and
`package-lock.json` records the tarball's integrity hash. `npm ci` installs it under the ignored
`node_modules/`. To upgrade, change the tarball version in `package.json` and run `npm install`.
Run the CLI with the primary checkout as `--root`, including from a linked worktree.

In the agent session that will own the role, start from the primary checkout.

```sh
primary="$(pwd -P)"
npm ci
ck() {
    node "$primary/node_modules/@andornaut/coordination-kit/dist/cli.js" --root "$primary" "$@"
}
ck --version
ck init --project ansible-ctrl
ck join ansible-ctrl
```

The project is a single-role app at `.`, addressed as `ansible-ctrl`, with review off.
`join ansible-ctrl` binds the session; `join` alone resumes the binding and syncs the
managed skills after an upgrade. Review any skill conflicts it reports before replacing
local copies. To move the role between Claude Code and Codex, use `handoff open`, then
`join` from the target session and `handoff complete`. Keep the registry and the
[filesystem journal][store] in the primary checkout under the ignored
`.coordination-kit/registry.json` and `.coordination-kit/coordination/` paths.

The bundled skills let you ask to start, resume, or check the status of an item by
description. `work list TEXT` finds the item ID. Run `ck msg inbox` to collect queued
messages.

With review off, the role reviews the candidate and integrates it through the
repository's existing fast-forward workflow on `origin/main`.
Run `make lint` and `make test` before pushing.

Record the user's build approval with `ck work start ID` before implementing. Then run
`ck work file ID --write`, which writes the [work file][work-file] and its index row in the
item's worktree. Fill in Verification before implementing and commit the file with the
implementation. Record the checked candidate with `ck work ready ID`. Once CI passes for
the integrated commit, record its evidence with `ck work verify ID`. [Standalone workflow][workflow]

[store]: https://github.com/andornaut/coordination-kit/blob/v20.5.0/docs/reference/store.md#location
[work-file]: https://github.com/andornaut/coordination-kit/blob/v20.5.0/docs/reference/work-files.md
[workflow]: https://github.com/andornaut/coordination-kit/blob/v20.5.0/docs/guides/standalone.md
