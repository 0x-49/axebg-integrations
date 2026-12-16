# AxeBG for Grok

Give Grok a background removal tool, through function calling in your own
app or through MCP in the Grok app, CLI and API.
Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart, function calling (under 2 minutes)

1. Get an AxeBG key at https://axebg.com (account page) and an xAI key from the xAI console.
2. Set both keys and run the example:

```sh
export XAI_API_KEY="your-xai-key"
export AXEBG_API_KEY="your-axebg-key"
python3 example.py "Remove the background from https://example.com/product.jpg at preview size"
# or
node example.js "Remove the background from https://example.com/product.jpg at preview size"
```

3. The script sends your message with the tools from `tools.json` to `https://api.x.ai/v1/chat/completions`. Grok replies with `tool_calls`, the script runs the AxeBG call locally, saves `cutout.png`, returns the result as a `tool` message with the matching `tool_call_id`, and prints Grok's final answer.

The xAI API is OpenAI compatible, so the same `tools.json` drops into the OpenAI SDK pointed at `https://api.x.ai/v1`. Set `XAI_MODEL` if you want a model other than the default in the examples, and check the xAI console for current model names.

## Copy-paste config

Tool definitions live in `tools.json`. The core one:

```json
{
  "type": "function",
  "function": {
    "name": "remove_background",
    "description": "Remove the background from one image with AxeBG and save the cutout to a local file.",
    "parameters": {
      "type": "object",
      "properties": {
        "image_url": { "type": "string" },
        "size": { "type": "string", "enum": ["preview", "small", "regular", "medium", "hd", "full", "4k", "auto", "50MP"], "default": "preview" },
        "bg_color": { "type": "string", "description": "Hex such as FFFFFF, omit for transparent." }
      },
      "required": ["image_url"]
    }
  }
}
```

The `preview` size is 0.25MP for a quick check. Use `full` for the publishable result.

## Quickstart, MCP (under 2 minutes)

Grok supports remote MCP servers in three places. They do not share configuration, so add AxeBG in each surface you use.

- Grok app: go to grok.com/connectors, select New Connector, then Custom, enter `https://axebg.com/api/mcp` and complete the API key step with your AxeBG key. On Business and Enterprise plans an admin provisions the connector first.
- Grok CLI:

```sh
export AXEBG_API_KEY="your-axebg-key"
grok mcp add --transport http axebg https://axebg.com/api/mcp --header "X-Api-Key: ${AXEBG_API_KEY}"
```

- xAI API: add the remote MCP tool entry from `mcp-config.json` to the tools array of a Responses API request. xAI connects to the server and calls its tools server side. Keep `allowed_tools` tight, because the API path has no approval step.

Tools exposed over MCP: `remove_background`, `get_credits`, `health`. Registry name `com.axebg/background-remover`.

## Files

- `tools.json`: function definitions for chat completions tool calling.
- `example.py` and `example.js`: complete tool calling loops, standard library and Node built ins only.
- `mcp-config.json`: MCP setup for the Grok app, CLI and xAI API.

Full API spec: https://axebg.com/openapi.json
