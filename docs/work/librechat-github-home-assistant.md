# Connect GitHub and Home Assistant MCPs to LibreChat

Task: librechat-github-home-assistant
Owner: maintainer
Approved: 2026-12-12

## Approved scope

Add read-only GitHub and Home Assistant MCP connections to LibreChat. Use per-user GitHub credentials and reuse the existing Home Assistant read-only endpoints.

## Verification

Run stock lint and tests. Verify MCP discovery, that GitHub requires a user's credential, and that
the Home Assistant proxy only forwards to the read-only routes.

## Outcome

GitHub has a separate read-only service with per-user authentication. The Home Assistant entries
connect through a private proxy that exposes only the existing servers' read-only endpoints.
The isolated check confirmed LibreChat accepts the per-user GitHub configuration, unauthenticated
GitHub requests are rejected, and both Home Assistant paths reach the read-only upstream routes.
