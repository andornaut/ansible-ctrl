# Keep fetch attached to the default Qwen preset

Task: librechat-pin-fetch
Owner: maintainer
Approved: 2026-12-12

## Approved scope

Keep the fetch MCP available to the default Qwen preset when an existing LibreChat conversation has a saved MCP selection. Preserve optional MCP selections.

## Verification

Run stock lint and tests. Exercise LibreChat's shipped tool resolver with a saved Brave-only
selection and a saved selection that also includes Playwright. Verify the live fetch tool.

## Outcome

The shipped agent loader reproduced the missing tool with a saved Brave-only selection. With
fetch pinned to the default preset, it supplied the tool for both empty and Brave-only selections.
It also preserved an explicit Playwright selection.
