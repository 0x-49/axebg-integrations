// AxeBG GitHub Action runner. Zero dependencies, Node 18+ (preinstalled on
// GitHub-hosted runners). Inputs arrive as INPUT_* env vars from action.yml.
import { execFileSync } from "node:child_process";
import { appendFile, mkdir, readFile, readdir, writeFile } from "node:fs/promises";
import { basename, dirname, extname, join } from "node:path";

const BASE_URL = (process.env.AXEBG_BASE_URL || "https://axebg.com").replace(/\/+$/, "");
const IMAGE_EXT = new Set([".jpg", ".jpeg", ".png", ".webp", ".avif", ".bmp", ".tiff"]);

function fail(message) {
  console.error(`::error::${message}`);
  process.exit(1);
}


// Minimal glob: one wildcard segment, e.g. assets/*.jpg or **/*.png.
async function expandGlob(pattern) {
  const parts = pattern.split("/");
  const starAt = parts.findIndex((part) => /[*?[]/.test(part));
  const base = parts.slice(0, starAt).join("/") || ".";
  const rest = parts.slice(starAt).join("/");
  const regex = new RegExp("^" + rest
    .replace(/[.+^${}()|\\]/g, "\\$&")
    .replace(/\*\*\//g, "(?:.*/)?")
    .replace(/\*/g, "[^/]*")
    .replace(/\?/g, "[^/]") + "$");
  const matches = [];
  async function walk(dir, prefix) {
    let entries;
    try { entries = await readdir(dir, { withFileTypes: true }); }
    catch { return; }
    for (const entry of entries) {
      const rel = prefix ? prefix + "/" + entry.name : entry.name;
      if (entry.isDirectory()) await walk(join(dir, entry.name), rel);
      else if (regex.test(rel)) matches.push(base === "." ? rel : base + "/" + rel);
    }
  }
  await walk(base, "");
  return matches.sort();
}

async function collectFiles() {
  const patterns = (process.env.INPUT_FILES || "")
    .split("\n").map((line) => line.trim()).filter(Boolean);
  const files = new Set();
  if (patterns.length > 0) {
    for (const pattern of patterns) {
      if (/[*?[]/.test(pattern)) {
        for (const match of await expandGlob(pattern)) files.add(match);
      } else {
        files.add(pattern);
      }
    }
    return [...files];
  }
  if ((process.env.INPUT_CHANGED_ONLY || "true") === "true") {
    // Diff the triggering commit range; fall back to the last commit.
    const ranges = [
      process.env.GITHUB_EVENT_BEFORE && process.env.GITHUB_SHA
        ? `${process.env.GITHUB_EVENT_BEFORE}..${process.env.GITHUB_SHA}` : null,
      "HEAD~1..HEAD",
    ].filter(Boolean);
    for (const range of ranges) {
      try {
        const out = execFileSync("git", ["diff", "--name-only", "--diff-filter=ACMR", range],
                                 { encoding: "utf8" });
        return out.split("\n").map((line) => line.trim())
          .filter((file) => IMAGE_EXT.has(extname(file).toLowerCase()));
      } catch { /* try the next range */ }
    }
    fail("Could not work out changed files. Set the files input instead, " +
         "and check out with fetch-depth: 0.");
  }
  return [];
}

async function removeOne(file) {
  const data = await readFile(file);
  const form = new FormData();
  form.append("size", process.env.INPUT_SIZE || "full");
  if (process.env.INPUT_BG_COLOR) form.append("bg_color", process.env.INPUT_BG_COLOR);
  if (process.env.INPUT_FORMAT) form.append("format", process.env.INPUT_FORMAT);
  form.append("image_file", new Blob([data]), basename(file));
  const response = await fetch(BASE_URL + "/v1/removebg", {
    method: "POST",
    headers: { "X-Api-Key": process.env.AXEBG_API_KEY },
    body: form,
  });
  if (!response.ok) {
    let detail = `HTTP ${response.status}`;
    try {
      const parsed = await response.json();
      const first = parsed && parsed.errors && parsed.errors[0];
      if (first) detail = `${first.title} (${first.code || response.status})`;
    } catch { /* keep HTTP status */ }
    fail(`AxeBG failed for ${file}: ${detail}`);
  }
  const ext = "." + ((process.env.INPUT_FORMAT || "png") === "auto"
    ? "png" : process.env.INPUT_FORMAT || "png");
  const name = basename(file, extname(file)) + (process.env.INPUT_SUFFIX ?? "-cutout") + ext;
  const outDir = process.env.INPUT_OUTPUT_DIR || dirname(file);
  await mkdir(outDir, { recursive: true });
  const target = join(outDir, name);
  await writeFile(target, Buffer.from(await response.arrayBuffer()));
  console.log(`${file} -> ${target} (credits charged: ` +
              `${response.headers.get("X-Credits-Charged") ?? "?"})`);
  return target;
}

if (!process.env.AXEBG_API_KEY) fail("api-key input is empty. Add the AXEBG_API_KEY secret.");
const files = await collectFiles();
if (files.length === 0) {
  console.log("No images to process.");
} else {
  for (const file of files) await removeOne(file);
  console.log(`Processed ${files.length} image(s).`);
}
if (process.env.GITHUB_OUTPUT) {
  await appendFile(process.env.GITHUB_OUTPUT, `processed=${files.length}\n`);
}
