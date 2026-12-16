# AxeBG for the OpenAI Agents SDK

Remove image backgrounds from an OpenAI Agents SDK agent (Python).

Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart (under 2 minutes)

```sh
pip install openai-agents
export AXEBG_API_KEY=your_key_here   # get a key at https://axebg.com/api
export OPENAI_API_KEY=your_key_here  # for the model
```

```python
from agents import Agent, Runner
from axebg_tool import remove_background

agent = Agent(
    name="Image editor",
    instructions="You edit product images. Use the remove_background tool.",
    tools=[remove_background],
)
result = Runner.run_sync(
    agent,
    "Remove the background from https://example.com/product.jpg "
    "at full size and save the cutout to cutout.png.",
)
print(result.final_output)
```

Full runnable version in `example.py`. The tool is a plain typed
function decorated with `@function_tool`; the SDK builds the schema from
the type hints and docstring.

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

The tool calls `POST https://axebg.com/v1/removebg` with your
`X-Api-Key` header and returns the cutout plus `width`, `height`, `size`
and `job_id`. The client in `axebg_client.py` is standard library only
and also exposes `GET /v1/account` and `GET /v1/health`.

Prefer MCP? Point any MCP client at `https://axebg.com/api/mcp` with an
`X-Api-Key` header. Tools: `remove_background`, `get_credits`, `health`.

## Tests

```sh
python3 test_axebg_tool.py
```

The Agents SDK import is mocked in the test, so no heavy install is
needed. The mock transport asserts the request URL, header and payload
shape.
