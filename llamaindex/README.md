# AxeBG for LlamaIndex

Remove image backgrounds from a LlamaIndex agent.

Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart (under 2 minutes)

```sh
pip install llama-index-core
export AXEBG_API_KEY=your_key_here   # get a key at https://axebg.com/api
```

```python
from axebg_tool import remove_background_tool

result = remove_background_tool.call(
    image_url="https://example.com/product.jpg",
    size="full",
    output_path="cutout.png",
)
print(result)
```

Give it to an agent with
`FunctionAgent(tools=[remove_background_tool], llm=llm)`. See
`example.py` for a direct call and an agent call.

## Tool inputs

Exactly one image source: `image_url`, `image_file_b64`, or `image_path`
for a local file sent as multipart `image_file`.

| Input | Default | Notes |
|---|---|---|
| `size` | `preview` | `preview` is 0.25MP. Use `full` for full resolution. Also `small`, `regular`, `medium`, `hd`, `4k`, `auto`, `50MP`. |
| `format` | `png` | `png`, `jpg`, `webp`, `auto` |
| `bg_color` | transparent | Hex such as `FFFFFF` for pure white |
| `type` | `auto` | `auto`, `person`, `product`, `car` |
| `output_path` | none | Saves the cutout and returns the path. Without it the cutout returns as `result_b64`, which is large, so prefer `output_path`. |

## How it works

The tool is a `FunctionTool.from_defaults(...)` wrapper. It calls
`POST https://axebg.com/v1/removebg` with your `X-Api-Key` header and
returns the cutout plus `width`, `height`, `size` and `job_id`. The
client in `axebg_client.py` is standard library only and also exposes
`GET /v1/account` and `GET /v1/health`.

Prefer MCP? Point any MCP client at `https://axebg.com/api/mcp` with an
`X-Api-Key` header. Tools: `remove_background`, `get_credits`, `health`.

## Tests

```sh
python3 test_axebg_tool.py
```

The LlamaIndex import is mocked in the test, so no heavy install is
needed. The mock transport asserts the request URL, header and payload
shape.
