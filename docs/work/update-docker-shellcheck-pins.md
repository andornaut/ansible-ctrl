# Update the Docker Engine and shellcheck-py pins

Task: update-docker-shellcheck-pins
Owner: maintainer
Approved: 2026-12-16

## Approved scope

In Ansible Control, update .github/workflows/test.yml Docker Engine from v29.9.3 to v29.10.2 and requirements-dev.txt shellcheck-py from 0.11.0.1 to 0.12.0.1. Run stock container make lint and make test, repeat lint after commit, and verify exact hosted CI after publication. Source-only.

## Verification

Run `make lint` and `make test` separately in their stock containers. Expect all checks to pass, including the rendered-template ShellCheck phase with the updated dependency. Repeat `make lint` after committing. After publication, verify that the Test and AI attributions workflows pass for the exact published commit.

## Outcome

ShellCheck 0.12 reports SC2337 for the Minecraft launcher’s window-state check. The lookup now consumes the full `xwininfo` output so the pipeline preserves its failure status.
