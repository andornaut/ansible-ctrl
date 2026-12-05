# Install LibreChat as the default AI web interface

Task: librechat-default
Owner: maintainer
Approved: 2026-12-05

## Approved scope

Stage LibreChat with the local model and embedding endpoints and Brave search, make it the default at the existing HTTPS address, and preserve Open WebUI and its data for rollback.

## Verification

Run stock lint and tests. Check that LibreChat and its private dependencies start, the local model and embedding endpoints respond, Brave is available as a tool, and the HTTPS route reaches LibreChat after cutover.

## Outcome

LibreChat uses the local llama.cpp router and Brave MCP search. Its user and document data use separate local databases. The old Open WebUI instance remains available for rollback.
