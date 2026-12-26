FROM python:3.15-slim

ARG VERSION
RUN pip install --no-cache-dir "mcp-ollama-vllm==${VERSION}"

# The role runs it as its own account. This keeps a run without --user off root.
USER 65534:65534

# The command line serves stdio only. The bind address is set after the import, which keeps the
# server's default of answering only requests addressed to loopback.
ENTRYPOINT ["python", "-c", "from mcp_ollama_vllm.server import mcp; mcp.settings.host = '0.0.0.0'; mcp.settings.stateless_http = True; mcp.run(transport='streamable-http')"]
