import assert from "node:assert/strict";
import { test } from "node:test";
import { AxeBG, AxeBGError } from "../src/index.ts";

function mockFetch(handler: (url: string, init: any) => Response, calls: any[]) {
  return async (url: any, init: any) => {
    calls.push({ url: String(url), init });
    return handler(String(url), init);
  };
}

test("removeBackground with imageUrl sends JSON and parses headers", async () => {
  const calls: any[] = [];
  const client = new AxeBG({
    apiKey: "axe_test_fake",
    fetch: mockFetch(
      () => new Response(new Uint8Array([1, 2, 3]), {
        status: 200,
        headers: { "X-Credits-Charged": "0", "X-Width": "800" },
      }),
      calls,
    ) as any,
  });
  const result = await client.removeBackground({
    imageUrl: "https://example.com/a.jpg", size: "full", bgColor: "FFFFFF",
  });
  assert.equal(result.creditsCharged, "0");
  assert.equal(result.width, "800");
  assert.equal(new Uint8Array(result.image).length, 3);
  assert.equal(calls[0].url, "https://axebg.com/v1/removebg");
  assert.equal(calls[0].init.headers["X-Api-Key"], "axe_test_fake");
  assert.deepEqual(JSON.parse(calls[0].init.body), {
    size: "full", bg_color: "FFFFFF", image_url: "https://example.com/a.jpg",
  });
});

test("removeBackground with imageFile sends multipart", async () => {
  const calls: any[] = [];
  const client = new AxeBG({
    apiKey: "axe_test_fake",
    fetch: mockFetch(() => new Response(new Uint8Array([9]), { status: 200 }), calls) as any,
  });
  await client.removeBackground({ imageFile: new Uint8Array([255, 216]), filename: "a.jpg",
                                  size: "preview" });
  const form = calls[0].init.body as FormData;
  assert.ok(form instanceof FormData);
  assert.equal(form.get("size"), "preview");
  const file = form.get("image_file") as File;
  assert.equal(file.name, "a.jpg");
});

test("exactly one source is enforced", async () => {
  const client = new AxeBG({ apiKey: "axe_test_fake" });
  await assert.rejects(() => client.removeBackground({}), /exactly one/);
  await assert.rejects(
    () => client.removeBackground({ imageUrl: "https://x/y.jpg", imageFileB64: "AA==" }),
    /exactly one/,
  );
});

test("account and health", async () => {
  const calls: any[] = [];
  const client = new AxeBG({
    apiKey: "axe_test_fake",
    fetch: mockFetch(
      (url) => new Response(JSON.stringify(url.endsWith("/v1/health") ? { ok: true } : { data: {} }),
                            { status: 200, headers: { "Content-Type": "application/json" } }),
      calls,
    ) as any,
  });
  assert.deepEqual(await client.health(), { ok: true });
  assert.equal(calls[0].init.headers["X-Api-Key"], undefined);
  await client.account();
  assert.equal(calls[1].init.headers["X-Api-Key"], "axe_test_fake");
});

test("API errors raise AxeBGError with code", async () => {
  const client = new AxeBG({
    apiKey: "axe_test_fake",
    fetch: (async () => new Response(
      JSON.stringify({ errors: [{ title: "Invalid API key", code: "invalid_api_key" }] }),
      { status: 401, headers: { "Content-Type": "application/json" } },
    )) as any,
  });
  await assert.rejects(() => client.account(), (err: any) => {
    assert.ok(err instanceof AxeBGError);
    assert.equal(err.status, 401);
    assert.equal(err.code, "invalid_api_key");
    return true;
  });
});

test("live health", async () => {
  const client = new AxeBG({ apiKey: "unused" });
  assert.equal((await client.health()).ok, true);
});
