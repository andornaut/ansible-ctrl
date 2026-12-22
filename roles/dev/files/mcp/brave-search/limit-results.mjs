// Loaded into the Brave Search MCP server, which has no setting for the size of its results.
// Extra excerpts make up most of a response, so none are requested.
const MAX_RESULTS = { "/res/v1/news/search": 5, "/res/v1/web/search": 10 };
const send = globalThis.fetch;

globalThis.fetch = (address, options) => {
  const url = new URL(address);
  const max = MAX_RESULTS[url.pathname];
  if (max) {
    url.searchParams.set(
      "count",
      Math.min(Number(url.searchParams.get("count")) || max, max),
    );
    url.searchParams.set("extra_snippets", "false");
  }
  return send(url, options);
};
