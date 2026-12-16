# AxeBG Integrations

Prebuilt AxeBG background removal for every agent, editor, framework and automation platform. Copy, paste, swing.

![AxeBG mascot](https://axebg.com/email-assets/mascot.jpg)

Download 3 full-resolution images a day. No account, no watermark, no card.

- Tool: https://axebg.com
- API docs: https://axebg.com/background-remover-api
- MCP server: https://axebg.com/api/mcp (registry: `com.axebg/background-remover`)
- OpenAPI: https://axebg.com/openapi.json
- Get an API key: sign in at https://axebg.com and open your account page. Set it as `AXEBG_API_KEY`.

## Pick your platform

| Platform | Folder | One-line start |
|---|---|---|
| Muse | [muse/](muse/) | Copy connector + skill into your workspace |
| Instinct | [instinct/](instinct/) | Paste the instruction, key in Vault |
| ChatGPT | [chatgpt/](chatgpt/) | Import the Actions OpenAPI schema |
| Grok / xAI | [grok/](grok/) | Add the MCP connector or tool definition |
| Claude Code | [claude-code/](claude-code/) | Drop in `.mcp.json` |
| Claude desktop / claude.ai | [claude-desktop/](claude-desktop/) | Add custom connector, header `X-Api-Key` |
| OpenCode | [opencode/](opencode/) | Merge `opencode.json` |
| Hermes Agent | [hermes/](hermes/) | Add the `mcp_servers` block |
| Cursor | [cursor/](cursor/) | Copy `.cursor/mcp.json` |
| Windsurf / Devin | [windsurf/](windsurf/) | Merge `mcp_config.json` |
| VS Code Copilot | [vscode/](vscode/) | Copy `.mcp.json` |
| Cline | [cline/](cline/) | Merge `cline_mcp_settings.json` |
| Continue | [continue/](continue/) | Copy `.continue/mcpServers/axebg.yaml` |
| Zed | [zed/](zed/) | Merge `settings.json` context server |
| LangChain | [langchain/](langchain/) | Python and JS tools included |
| CrewAI | [crewai/](crewai/) | `AxeBGRemoveBackgroundTool()` |
| AutoGen / AG2 | [autogen/](autogen/) | `register_remove_background(...)` |
| LlamaIndex | [llamaindex/](llamaindex/) | `FunctionTool` included |
| Vercel AI SDK | [vercel-ai-sdk/](vercel-ai-sdk/) | `tool()` with zod schema |
| OpenAI Agents SDK | [openai-agents/](openai-agents/) | `@function_tool` included |
| Anthropic tool use | [anthropic-tools/](anthropic-tools/) | Tool JSON + handler |
| Python SDK | [python-sdk/](python-sdk/) | Zero dependencies, stdlib only |
| JS / TS SDK | [js-sdk/](js-sdk/) | Zero dependencies, fetch only |
| CLI | [cli/](cli/) | `axebg remove photo.jpg` |
| GitHub Action | [github-action/](github-action/) | Remove backgrounds in CI |
| Docker | [docker/](docker/) | One-liner CLI container |
| Postman | [postman/](postman/) | Import collection v2.1 |
| Bruno / Insomnia | [bruno/](bruno/) | Import collection |
| n8n | [n8n/](n8n/) | Import workflow JSON |
| Make / Zapier | [make-zapier/](make-zapier/) | HTTP module recipe |

Every folder has a README with a quickstart under two minutes and a working example.

## The API in 10 seconds

```bash
curl -X POST https://axebg.com/v1/removebg \
  -H "X-Api-Key: $AXEBG_API_KEY" \
  -F image_file=@photo.jpg \
  -F size=preview \
  -o cutout.png
```

Inputs: `image_file` (multipart), `image_file_b64`, or `image_url`. A remove.bg-compatible endpoint lives at `POST /v1.0/removebg`, so existing remove.bg code mostly just changes host and key. `GET /v1/account` shows credits, `GET /v1/health` needs no key.

## MCP in 10 seconds

Remote Streamable HTTP at `https://axebg.com/api/mcp`, header `X-Api-Key: $AXEBG_API_KEY`. Tools: `remove_background`, `get_credits`, `health`. Listed in the official MCP Registry as `com.axebg/background-remover`.

## Honest notes

- ChatGPT custom GPT Actions still work for editable GPTs; the ChatGPT plugin MCP form currently offers OAuth or no auth only, so key-protected tools cannot authenticate there yet. Details in [chatgpt/](chatgpt/).
- Instinct publishes no custom connector format; the pack teaches it the REST API honestly. Details in [instinct/](instinct/).
- The stdio npm package `axebg-mcp` is coming; every config here uses the live remote server.

MIT licence. Contributions welcome, see [CONTRIBUTING.md](CONTRIBUTING.md).
