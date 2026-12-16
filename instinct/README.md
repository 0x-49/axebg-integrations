# AxeBG for Instinct

Remove image backgrounds through your Instinct assistant.
Download 3 full-resolution images a day. No account, no watermark, no card.

## The honest format note

Instinct (instinct.com, Spear Street Technology) publishes no developer docs, no custom connector format and no MCP settings as of December 2026. Its public pages name Connected Services such as Google Workspace, plus logins you store in its Vault. There is no documented way to register a third party tool with it.

So this pack does not pretend to be an Instinct connector. It uses the two routes that do exist:

1. Instinct runs on its own cloud computer with a browser and can make web calls. You teach it the AxeBG API once with a paste in instruction, and it calls the REST API like any other agent with a shell.
2. AxeBG serves a standard remote MCP server and an OpenAPI spec. The config files here work in any MCP or OpenAPI client today, and in Instinct unchanged if it documents support later.

## Quickstart (under 2 minutes)

1. Get a key at https://axebg.com (account page).
2. Store the key in Instinct's Vault under the name `AXEBG_API_KEY`. Do not paste the key into a normal chat thread if the Vault route is available in your account.
3. Send Instinct the contents of `instinct-instructions.txt`.
4. Ask: "Remove the background from this product photo at full size and send me the PNG."

## Copy-paste config

MCP config, for any MCP client (`mcp-config.json`):

```json
{
  "mcpServers": {
    "axebg": {
      "url": "https://axebg.com/api/mcp",
      "transport": "streamable_http",
      "headers": { "X-Api-Key": "${AXEBG_API_KEY}" }
    }
  }
}
```

REST call Instinct makes from its computer:

```sh
curl -H "X-Api-Key: $AXEBG_API_KEY" -H "Content-Type: application/json" \
  -d '{"image_url": "https://example.com/product.jpg", "size": "preview"}' \
  https://axebg.com/v1/removebg -o cutout.png
```

The `preview` size is 0.25MP for a quick check. Use `full` for the publishable result. Add `"bg_color": "FFFFFF"` for pure white, omit it for transparent.

## Example

```sh
export AXEBG_API_KEY="your-axebg-key"
python3 example.py https://example.com/product.jpg
```

`example.py` is standard library only. It checks health, then saves `cutout.png` and prints the output dimensions and credits charged.

## Files

- `instinct-instructions.txt`: paste in instruction that teaches Instinct the API, the Vault key name and the error rules.
- `mcp-config.json`: generic MCP client config for https://axebg.com/api/mcp, tools `remove_background`, `get_credits`, `health`, registry name `com.axebg/background-remover`.
- `openapi.json`: trimmed OpenAPI 3.1 spec with the removebg, account and health operations. Full live spec: https://axebg.com/openapi.json
- `example.py`: runnable REST example.
