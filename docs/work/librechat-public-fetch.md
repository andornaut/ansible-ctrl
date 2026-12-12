# Add direct public URL fetch to LibreChat

Task: librechat-public-fetch
Owner: maintainer
Approved: 2026-12-12

## Approved scope

Add an isolated read-only public web fetch MCP to the default local model alongside Brave Search. Verify scoped egress and tool availability.

## Verification

Run stock lint and tests. Check MCP tool discovery, public text extraction, and rejection of private
destinations with the pinned image. After deployment, check the LibreChat listener and both MCP servers.

## Outcome

The default model preset includes Brave Search and the public web fetch MCP. The fetch service uses
the pinned LibreChat image and dedicated networks.
