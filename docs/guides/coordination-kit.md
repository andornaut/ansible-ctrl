# Coordination Kit

`package.json` pins Coordination Kit 21.0.0 as a devDependency on its release tarball, and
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
ck role join ansible-ctrl
```

The project is a single-role app at `.`, addressed as `ansible-ctrl`, with review off.
`role join ansible-ctrl` binds the session; `role join` alone resumes the binding and
rewrites the kit's managed skills in `.agents/skills`, which `.claude/skills` links to. To
move the role between Claude Code and Codex, use `handoff open --harness`, then `role join`
from the target session and `handoff complete`. Keep the registry and the
[filesystem journal][store] in the primary checkout under the ignored
`.coordination-kit/registry.json` and `.coordination-kit/coordination/` paths.

The bundled skills let you ask to start, resume, or check the status of an item by
description. `work list TEXT` finds the item ID. Run `ck msg inbox` to collect queued
messages.

With review off, the role reviews the candidate and integrates it through the
repository's existing fast-forward workflow on `origin/main`.
Run `make lint` and `make test` before pushing.

`ck work new` writes a [work file][work-file] and its index row and commits them to `main`.
Record the user's build approval with `ck work start ID` before implementing, fill in
Verification before running checks, and commit the work file with the implementation.
Record the checked candidate with `ck work ready ID --summary TEXT --evidence REF`. Once
the work file on `main` says `done` and CI passes for that commit, close the item with
`ck work verify ID`. Run `ck work sync` to publish the journal to the `coordination-kit-work`
branch. [Standalone workflow][workflow]

[store]: https://github.com/andornaut/coordination-kit/blob/v21.0.0/docs/reference/store.md#location
[work-file]: https://github.com/andornaut/coordination-kit/blob/v21.0.0/docs/reference/work-files.md
[workflow]: https://github.com/andornaut/coordination-kit/blob/v21.0.0/docs/guides/standalone.md
