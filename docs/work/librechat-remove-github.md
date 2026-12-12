# Remove the GitHub MCP from LibreChat

Task: librechat-remove-github
Owner: maintainer
Approved: 2026-12-12

## Approved scope

Remove the GitHub MCP registration and runtime from LibreChat. Preserve the other MCP integrations.

## Verification

Run stock lint and tests. Render the Compose and LibreChat configurations to compare their
services and tool entries against the previous revision. After deployment, check the running
stack and the remaining MCP registrations.

## Outcome

The configuration drops the GitHub MCP and its service. Compose removes the retired container.
