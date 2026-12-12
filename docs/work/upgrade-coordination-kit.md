# Upgrade Coordination Kit to 11.2.0

Task: upgrade-coordination-kit
Owner: maintainer
Approved: 2026-12-12

## Approved scope

Update the standalone CLI, project startup pin, managed Codex skills and project guide.

## Verification

- Verify the release checksums and source commit, then confirm the installed version.
- Sync the managed Codex skills and start the existing maintainer session with the new CLI.
- Run `make lint` and `make test` in the stock containers. Verify hosted CI for the integrated revision.

## Outcome

The release checksums and source commit matched. Version 11.2.0 synced the managed Codex skills
and resumed the existing maintainer session.
