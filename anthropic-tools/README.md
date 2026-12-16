# AxeBG for Anthropic (Claude) tool use

Remove image backgrounds with Claude tool use, using the plain
Messages API tool format. No agent framework required.

Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart (under 2 minutes)

```sh
pip install anthropic
export AXEBG_API_KEY=your_key_here      # get a key at https://axebg.com/api
export ANTHROPIC_API_KEY=your_key_here  # for the model
export ANTHROPIC_MODEL=your_model_id_here
```

```python
import anthropic
from axebg_tool import TOOLS, handle_tool_use

client = anthropic.Anthropic()
messages = [{"role": "user", "content":
    "Remove the background from https://example.com/product.jpg "
    "at full size and save the cutout to cutout.png."}]

response = client.messages.create(
    model="your_model_id_here", max_tokens=1024, tools=TOOLS, messages=messages,
)
# When stop_reason is "tool_use", run each tool_use block through
# handle_tool_use and send the tool_result blocks back. The full loop
# is in example.py.
```

`tool.json` holds the same tool definition as pure JSON for non-Python
use: `name`, `description`, and `input_schema` (JSON Schema).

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

Errors come back as a `tool_result` with `is_error: true`, so Claude can
recover instead of the loop crashing.

## How it works

The handler calls `POST https://axebg.com/v1/removebg` with your
`X-Api-Key` header and returns the cutout plus `width`, `height`, `size`
and `job_id` as JSON in the `tool_result`. The client in
`axebg_client.py` is standard library only and also exposes
`GET /v1/account` and `GET /v1/health`.

Prefer MCP? Point any MCP client at `https://axebg.com/api/mcp` with an
`X-Api-Key` header. Tools: `remove_background`, `get_credits`, `health`.

## Tests

```sh
python3 test_axebg_tool.py
```

No Anthropic SDK install is needed for the test: the handler takes plain
dicts as well as SDK blocks. The mock transport asserts the request URL,
header and payload shape.
