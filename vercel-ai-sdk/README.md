# AxeBG for the Vercel AI SDK

Remove image backgrounds from a TypeScript agent built with the AI SDK.

Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart (under 2 minutes)

```sh
npm install ai zod
export AXEBG_API_KEY=your_key_here   # get a key at https://axebg.com/api
```

```ts
import { generateText, isStepCount } from "ai";
import { removeBackgroundTool } from "./axebg-tool.js";

const result = await generateText({
  model: yourModel,
  tools: { remove_background: removeBackgroundTool },
  stopWhen: isStepCount(5),
  prompt: "Remove the background from https://example.com/product.jpg at full size.",
});
console.log(result.text);
```

Two runnable examples: `example-agent.ts` (Node script that saves the
cutout) and `example-route.ts` (Next.js route handler). Keep
`AXEBG_API_KEY` server-side only.

Version note: the tool schema key is `inputSchema` in current AI SDK
versions (older 4.x called it `parameters`), and the step limit helper
is `isStepCount` (called `stepCountIs` in AI SDK 5/6). Always set a step
limit with tools, or `generateText` stops after one step and never feeds
the tool result back to the model.

## Tool inputs

Exactly one image source: `image_url` or `image_file_b64`.

| Input | Default | Notes |
|---|---|---|
| `size` | `preview` | `preview` is 0.25MP. Use `full` for full resolution. Also `small`, `regular`, `medium`, `hd`, `4k`, `auto`, `50MP`. |
| `format` | `png` | `png`, `jpg`, `webp`, `auto` |
| `bg_color` | transparent | Hex such as `FFFFFF` for pure white |
| `type` | `auto` | `auto`, `person`, `product`, `car` |

The result includes `result_b64` (the cutout), `width`, `height`, `size`
and `job_id`. Decode and save `result_b64` promptly; do not treat
`result_url` as storage.

## How it works

The tool is `tool({ description, inputSchema, execute })` from the `ai`
package with a zod schema. It calls `POST https://axebg.com/v1/removebg`
with your `X-Api-Key` header. The client in `axebg-client.ts` uses only
global `fetch` and also exposes account and health checks:
`GET /v1/account` and `GET /v1/health`.

Prefer MCP? Point any MCP client at `https://axebg.com/api/mcp` with an
`X-Api-Key` header. Tools: `remove_background`, `get_credits`, `health`.

## Tests

```sh
node --experimental-loader ./mock-loader.mjs test_axebg_tool.mjs
```

The `ai` and `zod` imports are mocked in the test, so no install is
needed. The mock fetch asserts the request URL, header and payload shape.
