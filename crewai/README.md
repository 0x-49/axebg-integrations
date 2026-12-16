# AxeBG for CrewAI

Remove image backgrounds from a CrewAI agent.

Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart (under 2 minutes)

```sh
pip install crewai
export AXEBG_API_KEY=your_key_here   # get a key at https://axebg.com/api
```

```python
from crewai import Agent
from axebg_tool import AxeBGRemoveBackgroundTool

image_editor = Agent(
    role="Product image editor",
    goal="Produce clean cutouts with transparent backgrounds",
    backstory="You prepare product photos for an online store.",
    tools=[AxeBGRemoveBackgroundTool()],
)
```

Then give the agent a task such as: remove the background from a product
photo at full size and save it to `cutout.png`. Full runnable crew in
`example.py`.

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

`AxeBGRemoveBackgroundTool` subclasses `crewai.tools.BaseTool` with a
pydantic `args_schema`. It calls `POST https://axebg.com/v1/removebg`
with your `X-Api-Key` header and returns the cutout plus `width`,
`height`, `size` and `job_id`. The client in `axebg_client.py` is
standard library only and also exposes `GET /v1/account` and
`GET /v1/health`.

Prefer MCP? Point any MCP client at `https://axebg.com/api/mcp` with an
`X-Api-Key` header. Tools: `remove_background`, `get_credits`, `health`.

## Tests

```sh
python3 test_axebg_tool.py
```

CrewAI and pydantic imports are mocked in the test, so no heavy install
is needed. The mock transport asserts the request URL, header and
payload shape.
