"use strict";

const express = require("express");
const { McpServer } = require("@modelcontextprotocol/sdk/server/mcp.js");
const {
  StreamableHTTPServerTransport,
} = require("@modelcontextprotocol/sdk/server/streamableHttp.js");
const { z } = require("zod");

const diffusion = "http://127.0.0.1:1234/sdapi/v1";
const app = express();
app.use(express.json({ limit: "32kb" }));

app.get("/health", async (_request, response) => {
  try {
    const upstream = await fetch(`${diffusion}/sd-models`, {
      signal: AbortSignal.timeout(2000),
    });
    await upstream.body?.cancel();
    response.sendStatus(upstream.ok ? 200 : 503);
  } catch {
    response.sendStatus(503);
  }
});

function toolError(text) {
  return { isError: true, content: [{ type: "text", text }] };
}

let generating = false;
app.post("/mcp", async (request, response) => {
  const server = new McpServer({ name: "local-images", version: "1.0.0" });
  const transport = new StreamableHTTPServerTransport({
    enableJsonResponse: true,
  });
  server.registerTool(
    "generate_image",
    {
      description:
        "Create one new image from a visual description using local Stable Diffusion.",
      inputSchema: { prompt: z.string().trim().min(1).max(2000) },
      annotations: { openWorldHint: false, destructiveHint: false },
    },
    async ({ prompt }) => {
      if (generating)
        return toolError(
          "The image generator is busy. Try again after the current image finishes.",
        );
      generating = true;
      try {
        const upstream = await fetch(`${diffusion}/txt2img`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            prompt,
            width: 768,
            height: 768,
            steps: 12,
            cfg_scale: 5,
          }),
          signal: AbortSignal.timeout(585_000),
        });
        if (!upstream.ok) {
          await upstream.body?.cancel();
          return toolError(
            `Image generation failed (HTTP ${upstream.status}).`,
          );
        }
        const { images } = await upstream.json();
        const data = images?.[0];
        if (typeof data !== "string" || !data.startsWith("iVBORw0KGgo")) {
          return toolError("The image generator returned no PNG.");
        }
        return { content: [{ type: "image", data, mimeType: "image/png" }] };
      } catch {
        return toolError(
          "The local image generator did not finish the request.",
        );
      } finally {
        generating = false;
      }
    },
  );
  response.on("close", () => void server.close());
  await server.connect(transport);
  await transport.handleRequest(request, response, request.body);
});
app.all("/mcp", (_request, response) => response.sendStatus(405));
app.listen(8080, "0.0.0.0");
