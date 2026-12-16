// Grok plus AxeBG, xAI chat completions tool calling. Node 18 or later, no packages.
//
// Flow: send the user message with the tools from tools.json, Grok replies
// with tool_calls, this script executes the AxeBG call locally, sends the
// result back as a tool message, and prints Grok's final answer.
//
// Setup:
//   export XAI_API_KEY="your-xai-key"
//   export AXEBG_API_KEY="your-axebg-key"   // get one at https://axebg.com
//   node example.js "Remove the background from https://example.com/product.jpg"
//
// Download 3 full-resolution images a day. No account, no watermark, no card.
import { readFile, writeFile } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const XAI_URL = "https://api.x.ai/v1/chat/completions";
const AXEBG_BASE = "https://axebg.com";
const MODEL = process.env.XAI_MODEL || "grok-4";

async function removeBackground({ image_url, size = "preview", format = "png", bg_color, type = "auto", out = "cutout.png" }) {
  const payload = { image_url, size, format, type };
  if (bg_color) payload.bg_color = bg_color;
  const res = await fetch(`${AXEBG_BASE}/v1/removebg`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Api-Key": process.env.AXEBG_API_KEY },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error(`AxeBG ${res.status}: ${await res.text()}`);
  const data = Buffer.from(await res.arrayBuffer());
  await writeFile(out, data);
  return {
    saved: out,
    bytes: data.length,
    width: res.headers.get("x-width"),
    height: res.headers.get("x-height"),
    credits_charged: res.headers.get("x-credits-charged"),
  };
}

async function getCredits() {
  const res = await fetch(`${AXEBG_BASE}/v1/account`, {
    headers: { "X-Api-Key": process.env.AXEBG_API_KEY },
  });
  if (!res.ok) throw new Error(`AxeBG ${res.status}: ${await res.text()}`);
  return res.json();
}

async function health() {
  const res = await fetch(`${AXEBG_BASE}/v1/health`);
  return res.json();
}

const FUNCTIONS = { remove_background: removeBackground, get_credits: getCredits, health };

async function grok(messages, tools) {
  const res = await fetch(XAI_URL, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${process.env.XAI_API_KEY}`,
    },
    body: JSON.stringify({ model: MODEL, messages, tools, tool_choice: "auto" }),
  });
  if (!res.ok) throw new Error(`xAI ${res.status}: ${await res.text()}`);
  const body = await res.json();
  return body.choices[0].message;
}

const here = dirname(fileURLToPath(import.meta.url));
const tools = JSON.parse(await readFile(join(here, "tools.json"), "utf8"));
const prompt =
  process.argv[2] ||
  "Remove the background from https://example.com/product.jpg at preview size.";
const messages = [{ role: "user", content: prompt }];
const message = await grok(messages, tools);
const toolCalls = message.tool_calls || [];
if (toolCalls.length === 0) {
  console.log(message.content || "");
} else {
  messages.push(message);
  for (const call of toolCalls) {
    const name = call.function.name;
    const args = JSON.parse(call.function.arguments || "{}");
    const result = await FUNCTIONS[name](args);
    console.log(`tool ${name} -> ${JSON.stringify(result)}`);
    messages.push({
      role: "tool",
      tool_call_id: call.id,
      name,
      content: JSON.stringify(result),
    });
  }
  const final = await grok(messages, tools);
  console.log(final.content || "");
}
