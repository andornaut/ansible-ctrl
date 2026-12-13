# Upgrade standalone Coordination Kit to 14.1.0

Task: upgrade-coordination-kit-14-1
Owner: maintainer
Approved: 2026-12-13

## Approved scope

Qualify and adopt the standalone release while preserving the live journal, registry and pending work. Update the project guide and managed skills.

## Verification

- Verify the release archive digests and source commit.
- Replay an independent copy of the current store in a container. Compare tasks, inbox records,
  questions, holds, and the registered role with the existing CLI.
- Verify managed skill sync and session startup on the installed pin.
- Run stock lint and tests, then verify hosted CI on the integrated revision.

## Outcome

The release archive and source commit matched the public release. The isolated restore replayed
35 tasks and 10 retained or delivered inbox records with the same registry binding. Both CLI
versions reported zero pending questions and zero active holds. Version 14.1 omits legacy inbox
decision markers that have no recorded prompt.
