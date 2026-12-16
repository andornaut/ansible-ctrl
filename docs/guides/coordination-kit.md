# Coordination Kit

Install the standalone Coordination Kit 17.0.3 CLI from the verified release archive.
Run it from the primary checkout. From a linked worktree, pass the primary checkout
path with `--root`. [Installation guide][install]

In the Codex session that will own the maintainer role, start from the primary
checkout.

```sh
primary="$(pwd -P)"
ck() {
    node "$HOME/.local/share/coordination-kit/17.0.3/package/dist/cli.js" --root "$primary" "$@"
}
ck --version
ck init --project ansible-ctrl --role maintainer --review off
ck project register --role maintainer --harness codex --native-id "${CODEX_THREAD_ID:?}"
ck session start
```

Supply `--native-project-id` if Codex reports a separate project ID. Registration
syncs the lifecycle, status, handoff, and recovery skills for Codex. For an existing
registration, run `ck skills sync --harness codex --scope project` to update the managed
skills. Review any conflicts before approving replacements. Keep the registry
and the [filesystem journal][store] in the primary checkout under the ignored
`.coordination-kit/registry.json` and `.coordination-kit/coordination/` paths.

The bundled skills let you ask to start, resume, or check the status of a task by
description. Codex uses `task find` to look up the task ID. Run `ck msg inbox` to collect queued
messages, including notices that show the older `ck inbox` syntax.

For a wake targeting an archived Codex conversation, the kit can move the maintainer
binding to the single live conversation with the same title and project checkout.
With several live matches, the kit reports the ambiguity and keeps the message queued.

With `review: off`, the maintainer reviews the candidate and integrates it
through the repository's existing fast-forward workflow on `origin/main`.
Run `make lint` and `make test` before pushing.

Record the user's build approval before starting a task. Generate its
[work file][work-file] with `ck task work-file TASK_ID > docs/work/TASK_ID.md`.
Fill in Verification before implementing and commit the file with the implementation.
Record the checked candidate's exact head and evidence with `task ready`.
Once CI passes for the integrated commit, record its evidence with
`ck task verify TASK_ID --evidence REF`. [Standalone workflow][workflow]

[install]: https://github.com/andornaut/coordination-kit/blob/v17.0.3/docs/guides/getting-started.md#get-the-cli
[store]: https://github.com/andornaut/coordination-kit/blob/v17.0.3/docs/reference/store.md#location-and-settings
[work-file]: https://github.com/andornaut/coordination-kit/blob/v17.0.3/docs/reference/work-files.md
[workflow]: https://github.com/andornaut/coordination-kit/blob/v17.0.3/docs/guides/standalone.md
