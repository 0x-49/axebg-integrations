# AxeBG for VS Code and GitHub Copilot

Remove image backgrounds from Copilot agent mode in VS Code. Setup takes under 2 minutes.

Download 3 full-resolution images a day. No account, no watermark, no card.

VS Code currently reads two MCP config formats. Both are in this folder. Pick one.

## Option A: portable format (recommended for new setups)

Current VS Code docs recommend the portable `mcpServers` format for the Copilot harness.

1. Create an API key at https://axebg.com/api and export it:

   ```sh
   export AXEBG_API_KEY="your-key-here"
   ```

2. Copy `.mcp.json` from this folder into your workspace root to share it with your team, or merge its `axebg` entry into `~/.copilot/mcp-config.json` for your own machine. The user file is shared with Copilot CLI.
3. Open Copilot Chat in agent mode and check the tools list for the AxeBG tools.

## Option B: editor format

`.vscode/mcp.json` in this folder uses the editor format: a top-level `servers` key, plus an `inputs` entry so VS Code prompts for your key once and stores it securely instead of putting it in the file.

1. Copy the `.vscode` folder from here into your workspace root, or merge the entry into your existing `.vscode/mcp.json`.
2. Start the server from the file or with the **MCP: List Servers** command, and paste your key when prompted.
3. Open Copilot Chat in agent mode. MCP tools only run in agent mode.

Note: VS Code calls the editor format the deprecated Local harness format and plans to remove it, while existing entries are forwarded to Copilot sessions in the meantime. Input prompts are not forwarded, which is another reason to prefer Option A for new setups.

## Try it

> Remove the background from photo.jpg

## Notes

- The top-level key differs by format: `mcpServers` in the portable file, `servers` in `.vscode/mcp.json`. Mixing them up fails silently.
- `"type": "http"` means Streamable HTTP. AxeBG does not need the legacy `sse` type.
- Workspace config only activates in a trusted workspace.

## AxeBG details

- Remote MCP (Streamable HTTP): `https://axebg.com/api/mcp`
- Tools: `remove_background`, `get_credits`, `health`
- Auth: header `X-Api-Key` with your AxeBG API key. Create a key at https://axebg.com/api and keep it in the `AXEBG_API_KEY` environment variable where your client supports that.
- REST API: `POST https://axebg.com/v1/removebg`, health check `GET https://axebg.com/v1/health`, OpenAPI spec at https://axebg.com/openapi.json
- No key handy? Try the web tool first. Download 3 full-resolution images a day. No account, no watermark, no card.
- A local stdio MCP package (`axebg-mcp`) is coming. It is not published yet, so use the remote HTTP setup above.

Format source: VS Code docs, "MCP configuration reference", https://code.visualstudio.com/docs/agents/reference/mcp-configuration (checked December 2026).
