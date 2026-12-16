# AxeBG for AutoGen / AG2

Remove image backgrounds from an AutoGen agent.

Download 3 full-resolution images a day. No account, no watermark, no card.

## Which AutoGen?

Two lines share the name and have different APIs. Do not mix imports.

- AG2, the community fork: package `ag2`, import `autogen`. Tools are
  plain functions registered with `register_function(caller=...,
  executor=...)`. This folder targets AG2.
- Microsoft AutoGen 0.4+: package `autogen-agentchat`, import
  `autogen_agentchat`. Agents take `tools=[...]`. The plain
  `remove_background` function in `axebg_tool.py` works there too:

```python
from autogen_agentchat.agents import AssistantAgent
from autogen_core.tools import FunctionTool
from axebg_tool import remove_background

tool = FunctionTool(remove_background, description="Remove an image background with AxeBG.")
agent = AssistantAgent("assistant", model_client=model_client, tools=[tool])
```

## Quickstart (under 2 minutes, AG2)

```sh
pip install ag2
export AXEBG_API_KEY=your_key_here   # get a key at https://axebg.com/api
```

```python
from axebg_tool import register_remove_background

# assistant is the LLM agent that may suggest the call;
# user_proxy is the agent that runs the function.
register_remove_background(caller=assistant, executor=user_proxy)
```

Full runnable conversation in `example.py`. AG2 builds the tool schema
from the function type hints and `Annotated` descriptions.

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

The AG2 `register_function` import is mocked in the test, so no heavy
install is needed. The mock transport asserts the request URL, header
and payload shape.
