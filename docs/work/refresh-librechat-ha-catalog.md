# Refresh LibreChat after Home Assistant proxy changes

Task: refresh-librechat-ha-catalog
Owner: maintainer
Approved: 2026-12-13

## Approved scope

Recreate LibreChat when its Home Assistant proxy configuration changes so it reloads the current MCP tool catalogs.

## Verification

- Run containerized lint and tests.
- Verify that the proxy checksum updates LibreChat's Compose service labels.
- After deployment, verify that LibreChat was recreated and both Home Assistant catalogs expose writes.

## Outcome

LibreChat reconnects to Home Assistant when the private proxy configuration changes.
