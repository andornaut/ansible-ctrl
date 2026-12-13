# Enable LibreChat writes to local Home Assistant

Task: librechat-local-ha-write
Owner: maintainer
Approved: 2026-12-13

## Approved scope

Expose write-capable ha-mcp tools through the existing private LibreChat proxy for the local Home Assistant instance.

## Verification

- Run containerized lint and tests.
- Verify the rendered local route uses the write-capable catalog and the second route uses the read-only catalog.
- After deployment, check both tool catalogs from LibreChat without calling a write tool.

## Outcome

The local instance opts in to writes through the LibreChat proxy.
