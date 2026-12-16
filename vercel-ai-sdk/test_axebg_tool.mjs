// Tests for the Vercel AI SDK tool.
// Run: node --experimental-loader ./mock-loader.mjs test_axebg_tool.mjs
// The "ai" and "zod" packages are mocked by mock-loader.mjs (labelled
// mock); fetch is a mock, so no network and no real key are used.
import assert from "node:assert/strict";

import { AxeBGClient } from "./axebg-client.ts";
import { makeRemoveBackgroundTool } from "./axebg-tool.ts";

function mockFetch(calls, { status = 200, body = "PNGDATA" } = {}) {
  return async (url, init) => {
    calls.push({ url, init });
    return new Response(body, {
      status,
      headers: {
        "x-width": "800",
        "x-height": "600",
        "x-size": "full",
        "x-job-id": "job_test",
      },
    });
  };
}

// Tool metadata and schema shape.
{
  const tool = makeRemoveBackgroundTool(
    new AxeBGClient({ apiKey: "axe_test_placeholder", fetchFn: mockFetch([]) }),
  );
  assert.match(tool.description, /0\.25MP/);
  assert.deepEqual(Object.keys(tool.inputSchema.shape).sort(), [
    "bg_color",
    "format",
    "image_file_b64",
    "image_url",
    "size",
    "type",
  ]);
  assert.equal(typeof tool.execute, "function");
}

// Request shape and result.
{
  const calls = [];
  const tool = makeRemoveBackgroundTool(
    new AxeBGClient({ apiKey: "axe_test_placeholder", fetchFn: mockFetch(calls) }),
  );
  const result = await tool.execute({
    image_url: "https://example.com/product.jpg",
    size: "full",
    bg_color: "FFFFFF",
  });
  assert.equal(calls.length, 1);
  assert.equal(calls[0].url, "https://axebg.com/v1/removebg");
  assert.equal(calls[0].init.method, "POST");
  assert.equal(calls[0].init.headers["X-Api-Key"], "axe_test_placeholder");
  assert.equal(calls[0].init.headers["Content-Type"], "application/json");
  const payload = JSON.parse(calls[0].init.body);
  assert.equal(payload.image_url, "https://example.com/product.jpg");
  assert.equal(payload.size, "full");
  assert.equal(payload.bg_color, "FFFFFF");
  assert.equal(payload.format, "png");
  assert.equal(result.width, 800);
  assert.equal(result.height, 600);
  assert.equal(Buffer.from(result.result_b64, "base64").toString(), "PNGDATA");
}

// Defaults: preview size when size is omitted.
{
  const calls = [];
  const client = new AxeBGClient({
    apiKey: "axe_test_placeholder",
    fetchFn: mockFetch(calls),
  });
  await client.removeBackground({ image_file_b64: "QUJD" });
  const payload = JSON.parse(calls[0].init.body);
  assert.equal(payload.size, "preview");
  assert.equal(payload.image_file_b64, "QUJD");
  assert.equal(payload.image_url, undefined);
}

// Validation happens before any request.
{
  const calls = [];
  const client = new AxeBGClient({
    apiKey: "axe_test_placeholder",
    fetchFn: mockFetch(calls),
  });
  await assert.rejects(() => client.removeBackground({}), /exactly one/);
  await assert.rejects(
    () =>
      client.removeBackground({
        image_url: "https://example.com/a.jpg",
        image_file_b64: "QUJD",
      }),
    /exactly one/,
  );
  assert.equal(calls.length, 0);
}

// API errors map to AxeBGError with status and code.
{
  const errorBody = JSON.stringify({
    errors: [{ title: "Bad key", code: "invalid_api_key", detail: "nope" }],
  });
  const client = new AxeBGClient({
    apiKey: "axe_test_placeholder",
    fetchFn: mockFetch([], { status: 401, body: errorBody }),
  });
  await assert.rejects(
    () => client.removeBackground({ image_url: "https://example.com/a.jpg" }),
    (err) => err.status === 401 && err.code === "invalid_api_key",
  );
}

// Health and account request shapes (mocked; live health is checked
// separately against https://axebg.com/v1/health).
{
  const calls = [];
  const client = new AxeBGClient({
    apiKey: "axe_test_placeholder",
    fetchFn: async (url, init) => {
      calls.push({ url, init });
      return new Response(JSON.stringify({ ok: true }), { status: 200 });
    },
  });
  await client.health();
  assert.equal(calls[0].url, "https://axebg.com/v1/health");
  assert.equal(calls[0].init.headers, undefined);
  await client.getAccount();
  assert.equal(calls[1].url, "https://axebg.com/v1/account");
  assert.equal(calls[1].init.headers["X-Api-Key"], "axe_test_placeholder");
}

console.log("vercel-ai-sdk: all tests passed");
