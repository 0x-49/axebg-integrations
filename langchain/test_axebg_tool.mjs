// Tests for the LangChain.js tool.
// Run: node --experimental-loader ./mock-loader.mjs test_axebg_tool.mjs
// "@langchain/core/tools" and "zod" are mocked by mock-loader.mjs
// (labelled mock); fetch is a mock, so no network and no real key
// are used.
import assert from "node:assert/strict";

import { AxeBGClient } from "./axebg-client.ts";
import { makeRemoveBackgroundTool } from "./axebg-tool.ts";

function mockFetch(calls, { status = 200, body = "PNGDATA" } = {}) {
  return async (url, init) => {
    calls.push({ url, init });
    return new Response(body, {
      status,
      headers: { "x-width": "800", "x-height": "600", "x-size": "full" },
    });
  };
}

// Tool metadata and schema shape.
{
  const tool = makeRemoveBackgroundTool(
    new AxeBGClient({ apiKey: "axe_test_placeholder", fetchFn: mockFetch([]) }),
  );
  assert.equal(tool.name, "remove_background");
  assert.match(tool.description, /0\.25MP/);
  assert.deepEqual(Object.keys(tool.schema.shape).sort(), [
    "bg_color",
    "format",
    "image_file_b64",
    "image_url",
    "size",
    "type",
  ]);
}

// Request shape and result (tool returns a JSON string to the model).
{
  const calls = [];
  const tool = makeRemoveBackgroundTool(
    new AxeBGClient({ apiKey: "axe_test_placeholder", fetchFn: mockFetch(calls) }),
  );
  const json = await tool.invoke({
    image_url: "https://example.com/product.jpg",
    size: "full",
  });
  assert.equal(calls.length, 1);
  assert.equal(calls[0].url, "https://axebg.com/v1/removebg");
  assert.equal(calls[0].init.method, "POST");
  assert.equal(calls[0].init.headers["X-Api-Key"], "axe_test_placeholder");
  const payload = JSON.parse(calls[0].init.body);
  assert.equal(payload.image_url, "https://example.com/product.jpg");
  assert.equal(payload.size, "full");
  const result = JSON.parse(json);
  assert.equal(result.width, 800);
  assert.equal(Buffer.from(result.result_b64, "base64").toString(), "PNGDATA");
}

// Validation and API error mapping.
{
  const calls = [];
  const client = new AxeBGClient({
    apiKey: "axe_test_placeholder",
    fetchFn: mockFetch(calls),
  });
  await assert.rejects(() => client.removeBackground({}), /exactly one/);
  assert.equal(calls.length, 0);

  const errorBody = JSON.stringify({
    errors: [{ title: "Slow down", code: "rate_limit_exceeded" }],
  });
  const badClient = new AxeBGClient({
    apiKey: "axe_test_placeholder",
    fetchFn: mockFetch([], { status: 429, body: errorBody }),
  });
  await assert.rejects(
    () => badClient.removeBackground({ image_url: "https://example.com/a.jpg" }),
    (err) => err.status === 429 && err.code === "rate_limit_exceeded",
  );
}

console.log("langchain (JS): all tests passed");
