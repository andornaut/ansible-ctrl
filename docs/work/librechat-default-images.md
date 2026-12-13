# Keep image generation enabled in the default LibreChat preset

Task: librechat-default-images
Owner: maintainer
Approved: 2026-12-13

## Approved scope

Keep the Images MCP server on the default Unbound preset when LibreChat sends a saved per-chat tool selection.

## Verification

- Confirm a saved Brave-only or empty selection drops Images under the previous config
  and retains it under the new config using the pinned LibreChat request resolver.
- Run stock lint and tests. Verify hosted CI for the integrated commit.
- After deployment, repeat the resolver check against the live config and confirm LibreChat
  registers the Images tool.

## Outcome

<!-- Record exact-revision results and evidence when available. -->
