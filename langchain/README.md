# AxeBG for LangChain

Remove image backgrounds from a LangChain agent, in Python or TypeScript.

Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart (under 2 minutes)

Python:

```sh
pip install langchain-core
export AXEBG_API_KEY=your_key_here   # get a key at https://axebg.com/api
```

```python
from axebg_tool import remove_background

result = remove_background.invoke({
    "image_url": "https://example.com/product.jpg",
    "size": "full",
    "output_path": "cutout.png",
})
print(result)  # {"output_path": "cutout.png", "width": ..., "height": ...}
```

Bind it to a model or agent with `model.bind_tools([remove_background])`.
See `example.py` for a direct call and a model call.

TypeScript:

```sh
npm install @langchain/core zod
export AXEBG_API_KEY=your_key_here
```

```ts
import { removeBackgroundTool } from "./axebg-tool.js";

const json = await removeBackgroundTool.invoke({
  image_url: "https://example.com/product.jpg",
  size: "full",
});
```

See `example.ts`. The `.js` import extension is the NodeNext convention;
adjust it if your tsconfig uses bundler resolution.

## Tool inputs

Exactly one image source: `image_url`, `image_file_b64`, or (Python only)
`image_path` for a local file sent as multipart `image_file`.

| Input | Default | Notes |
|---|---|---|
| `size` | `preview` | `preview` is 0.25MP. Use `full` for full resolution. Also `small`, `regular`, `medium`, `hd`, `4k`, `auto`, `50MP`. |
| `format` | `png` | `png`, `jpg`, `webp`, `auto` |
| `bg_color` | transparent | Hex such as `FFFFFF` for pure white |
| `type` | `auto` | `auto`, `person`, `product`, `car` |
| `output_path` | none | Python only. Saves the cutout and returns the path. Without it the cutout returns as `result_b64`, which is large, so prefer `output_path`. |

## How it works

The tool calls `POST https://axebg.com/v1/removebg` with your
`X-Api-Key` header and returns the cutout plus `width`, `height`, `size`
and `job_id`. The client in `axebg_client.py` / `axebg-client.ts` has no
dependencies of its own and also exposes account and health checks:
`GET /v1/account` and `GET /v1/health`.

Prefer MCP? Point any MCP client at `https://axebg.com/api/mcp` with an
`X-Api-Key` header. Tools: `remove_background`, `get_credits`, `health`.

## Tests

```sh
python3 test_axebg_tool.py
node --experimental-loader ./mock-loader.mjs test_axebg_tool.mjs
```

Framework imports are mocked in the tests, so no heavy install is needed.
The mock transport asserts the request URL, header and payload shape.
