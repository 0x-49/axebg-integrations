#!/usr/bin/env node
// AxeBG CLI. Zero dependencies, Node 18+. Key from AXEBG_API_KEY only.
import { readFile, writeFile } from "node:fs/promises";
import { basename, extname } from "node:path";

const BASE_URL = (process.env.AXEBG_BASE_URL || "https://axebg.com").replace(/\/+$/, "");
const SIZES = ["preview", "small", "regular", "medium", "hd", "full", "4k", "auto", "50MP"];

const HELP = `axebg - remove image backgrounds from the command line

Usage:
  axebg remove <input.jpg> [-o out.png] [--size full] [--bg-color FFFFFF]
                           [--format png|jpg|webp] [--type auto|person|product|car]
  axebg remove --url https://example.com/photo.jpg -o out.png
  axebg account            Show credit balance and free calls remaining
  axebg health             Show service status (no key needed)
  axebg --help             This help

Options:
  -o, --output <file>      Output file (default: <input>-cutout.png)
      --url <url>          Source image URL instead of a local file
      --size <size>        ${SIZES.join(", ")} (default: preview)
      --bg-color <hex>     Background colour, e.g. FFFFFF for pure white
      --format <format>    png, jpg, webp or auto (default: png)
      --type <type>        auto, person, product or car (default: auto)

Environment:
  AXEBG_API_KEY            Your API key (required except for health).
                           Use an axe_test_ key while developing: always a
                           watermarked preview, never charged.
  AXEBG_BASE_URL           Override the API base URL (default https://axebg.com).

Download 3 full-resolution images a day. No account, no watermark, no card.
Get a key at https://axebg.com/api
`;

function fail(message) {
  console.error("axebg: " + message);
  process.exit(1);
}

function parseArgs(argv) {
  const positional = [];
  const flags = {};
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === "-o" || arg === "--output") flags.output = argv[++i];
    else if (arg.startsWith("--")) {
      const [name, inline] = arg.slice(2).split("=", 2);
      flags[name] = inline !== undefined ? inline : argv[++i];
    } else positional.push(arg);
  }
  return { positional, flags };
}

async function apiError(response) {
  try {
    const data = await response.json();
    const first = data && data.errors && data.errors[0];
    if (first) return `${first.title}${first.code ? ` (${first.code})` : ""}` +
      (first.detail ? `: ${first.detail}` : "");
  } catch { /* fall through */ }
  return `HTTP ${response.status}`;
}

function requireKey() {
  const key = process.env.AXEBG_API_KEY;
  if (!key) fail("AXEBG_API_KEY is not set. Get a key at https://axebg.com/api");
  return key;
}

async function remove(positional, flags) {
  const input = positional[0];
  if (!input && !flags.url) fail("give an input file or --url. See axebg --help");
  if (flags.size && !SIZES.includes(flags.size)) {
    fail(`unknown --size "${flags.size}". Use one of: ${SIZES.join(", ")}`);
  }
  const params = {};
  if (flags.size) params.size = flags.size;
  if (flags["bg-color"]) params.bg_color = flags["bg-color"];
  if (flags.format) params.format = flags.format;
  if (flags.type) params.type = flags.type;

  let body;
  const headers = { "X-Api-Key": requireKey() };
  if (flags.url) {
    body = JSON.stringify({ ...params, image_url: flags.url });
    headers["Content-Type"] = "application/json";
  } else {
    const data = await readFile(input).catch(() => fail(`cannot read ${input}`));
    const form = new FormData();
    for (const [key, value] of Object.entries(params)) form.append(key, value);
    form.append("image_file", new Blob([data]), basename(input));
    body = form;
  }
  const response = await fetch(BASE_URL + "/v1/removebg", { method: "POST", headers, body })
    .catch((err) => fail(`network error: ${err.message}`));
  if (!response.ok) fail(await apiError(response));

  const output = flags.output ||
    (input ? input.slice(0, input.length - extname(input).length) + "-cutout.png" : "cutout.png");
  await writeFile(output, Buffer.from(await response.arrayBuffer()));
  const charged = response.headers.get("X-Credits-Charged");
  const size = [response.headers.get("X-Width"), response.headers.get("X-Height")]
    .filter(Boolean).join("x");
  console.log(`Wrote ${output}${size ? ` (${size})` : ""}` +
    (charged !== null ? `, credits charged: ${charged}` : ""));
}

async function getJson(path, auth) {
  const headers = auth ? { "X-Api-Key": requireKey() } : {};
  const response = await fetch(BASE_URL + path, { headers })
    .catch((err) => fail(`network error: ${err.message}`));
  if (!response.ok) fail(await apiError(response));
  console.log(JSON.stringify(await response.json(), null, 2));
}

const [command, ...rest] = process.argv.slice(2);
if (!command || command === "--help" || command === "-h" || command === "help") {
  console.log(HELP);
} else if (command === "remove") {
  const { positional, flags } = parseArgs(rest);
  await remove(positional, flags);
} else if (command === "account") {
  await getJson("/v1/account", true);
} else if (command === "health") {
  await getJson("/v1/health", false);
} else {
  fail(`unknown command "${command}". See axebg --help`);
}
