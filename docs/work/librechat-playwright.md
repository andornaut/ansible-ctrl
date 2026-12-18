# Add Playwright MCP to LibreChat

Task: librechat-playwright
Owner: maintainer
Approved: 2026-12-12

## Approved scope

Reuse the existing Playwright MCP image for an opt-in LibreChat browser on the controller. Verify public navigation and isolation from private destinations.

## Verification

Run stock lint and tests. Test discovery and public browser navigation on isolated container networks.
Verify that the browser cannot use the proxy to reach private destinations. After deployment, verify
LibreChat starts and discovers Playwright alongside Brave and fetch.

## Outcome

Playwright uses the existing harness image with an isolated browser profile and a public HTTPS proxy.
The isolated MCP test discovered the browser tool, loaded a public HTTPS page in Chromium, and
blocked navigation to a private address. LibreChat exposes it in the tool picker.
