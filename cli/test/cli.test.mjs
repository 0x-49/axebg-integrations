import assert from "node:assert/strict";
import { execFile } from "node:child_process";
import { mkdtemp, readFile, writeFile } from "node:fs/promises";
import { createServer } from "node:http";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test, before, after } from "node:test";
import { promisify } from "node:util";

const run = promisify(execFile);
const CLI = new URL("../bin/axebg.mjs", import.meta.url).pathname;
const PYCLI = new URL("../axebg_cli.py", import.meta.url).pathname;
let server;
let baseUrl;
const seen = [];

before(async () => {
  server = createServer((req, res) => {
    const chunks = [];
    req.on("data", (chunk) => chunks.push(chunk));
    req.on("end", () => {
      seen.push({ method: req.method, url: req.url, key: req.headers["x-api-key"],
                  body: Buffer.concat(chunks).toString("latin1") });
      if (req.url === "/v1/health") {
        res.writeHead(200, { "Content-Type": "application/json" });
        res.end(JSON.stringify({ ok: true }));
      } else if (req.url === "/v1/account") {
        res.writeHead(200, { "Content-Type": "application/json" });
        res.end(JSON.stringify({ data: { attributes: { api: { free_calls: 47 } } } }));
      } else if (req.url === "/v1/removebg") {
        res.writeHead(200, { "Content-Type": "image/png", "X-Credits-Charged": "0",
                             "X-Width": "800", "X-Height": "600" });
        res.end(Buffer.from([137, 80, 78, 71]));
      } else {
        res.writeHead(404, { "Content-Type": "application/json" });
        res.end(JSON.stringify({ errors: [{ title: "Not found", code: "not_found" }] }));
      }
    });
  });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  baseUrl = `http://127.0.0.1:${server.address().port}`;
});

after(() => server.close());

function env() {
  return { ...process.env, AXEBG_API_KEY: "axe_test_fake", AXEBG_BASE_URL: baseUrl };
}

test("--help lists commands", async () => {
  const { stdout } = await run("node", [CLI, "--help"]);
  assert.match(stdout, /axebg remove/);
  assert.match(stdout, /AXEBG_API_KEY/);
});

test("remove a local file against the mock API", async () => {
  const dir = await mkdtemp(join(tmpdir(), "axebg-cli-"));
  const input = join(dir, "input.jpg");
  const output = join(dir, "out.png");
  await writeFile(input, Buffer.from([255, 216, 255]));
  const { stdout } = await run("node", [CLI, "remove", input, "-o", output, "--size", "full"],
                               { env: env() });
  assert.match(stdout, /credits charged: 0/);
  assert.deepEqual([...(await readFile(output))], [137, 80, 78, 71]);
  const call = seen.find((entry) => entry.url === "/v1/removebg");
  assert.equal(call.key, "axe_test_fake");
  assert.match(call.body, /name="size"\r\n\r\nfull/);
  assert.match(call.body, /name="image_file"; filename="input\.jpg"/);
});

test("remove --url, account and health", async () => {
  const dir = await mkdtemp(join(tmpdir(), "axebg-cli-"));
  const output = join(dir, "out.png");
  await run("node", [CLI, "remove", "--url", "https://example.com/a.jpg", "-o", output],
            { env: env() });
  const { stdout: account } = await run("node", [CLI, "account"], { env: env() });
  assert.match(account, /free_calls/);
  const { stdout: health } = await run("node", [CLI, "health"], { env: env() });
  assert.match(health, /"ok": true/);
});

test("missing key fails clearly", async () => {
  const noKey = { ...process.env, AXEBG_BASE_URL: baseUrl };
  delete noKey.AXEBG_API_KEY;
  await assert.rejects(run("node", [CLI, "account"], { env: noKey }),
                       /AXEBG_API_KEY is not set/);
});

test("python CLI --help and mocked remove", async () => {
  const { stdout } = await run("python3", [PYCLI, "--help"]);
  assert.match(stdout, /remove/);
  const dir = await mkdtemp(join(tmpdir(), "axebg-pycli-"));
  const input = join(dir, "input.jpg");
  const output = join(dir, "out.png");
  await writeFile(input, Buffer.from([255, 216, 255]));
  const { stdout: removed } = await run(
    "python3", [PYCLI, "remove", input, "-o", output, "--size", "preview"], { env: env() });
  assert.match(removed, /credits charged: 0/);
  assert.deepEqual([...(await readFile(output))], [137, 80, 78, 71]);
});
