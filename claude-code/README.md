# AxeBG for Claude Code

Remove image backgrounds from inside Claude Code. Setup takes under 2 minutes.

Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart

1. Create an API key at https://axebg.com/api and export it:

   ```sh
   export AXEBG_API_KEY="your-key-here"
   ```

2. Add the remote MCP server. Either run one command:

   ```sh
   claude mcp add --transport http axebg https://axebg.com/api/mcp --header "X-Api-Key: $AXEBG_API_KEY"
   ```

   Or copy the `.mcp.json` file in this folder into your project root. It reads the key from the `AXEBG_API_KEY` environment variable, so the file is safe to commit. Claude Code asks you to approve project servers from `.mcp.json` the first time.

3. Check the connection with `claude mcp list`, or run `/mcp` inside a session. You should see `axebg` connected with the tools `remove_background`, `get_credits`, and `health`.

4. Try it:

   > Remove the background from photo.jpg

## Skill

Copy `skills/axebg/` into `.claude/skills/` in your project, or into `~/.claude/skills/` for every project. The skill teaches Claude when and how to use the AxeBG tools, including base64 encoding local files for the remote server. Invoke it directly with `/axebg`, or just ask for a background removal and Claude loads it when relevant. Skills and slash commands share one format in current Claude Code, so the skill is also the command.

## Plugin

The `plugin/` folder is a ready made Claude Code plugin: a manifest at `plugin/.claude-plugin/plugin.json`, the MCP server in `plugin/.mcp.json`, and the skill under `plugin/skills/axebg/`. Install it through your usual plugin route, or copy the pieces out by hand. Plugin skills are namespaced, so this one runs as `/axebg:axebg`.

## Notes

- The `type` field matters. A remote entry with `url` but no `"type": "http"` is treated as a local server and skipped.
- `${AXEBG_API_KEY}` in `.mcp.json` expands from your environment. Keep the real key out of git.

## AxeBG details

- Remote MCP (Streamable HTTP): `https://axebg.com/api/mcp`
- Tools: `remove_background`, `get_credits`, `health`
- Auth: header `X-Api-Key` with your AxeBG API key. Create a key at https://axebg.com/api and keep it in the `AXEBG_API_KEY` environment variable where your client supports that.
- REST API: `POST https://axebg.com/v1/removebg`, health check `GET https://axebg.com/v1/health`, OpenAPI spec at https://axebg.com/openapi.json
- No key handy? Try the web tool first. Download 3 full-resolution images a day. No account, no watermark, no card.
- A local stdio MCP package (`axebg-mcp`) is coming. It is not published yet, so use the remote HTTP setup above.

Format source: Anthropic, "Connect Claude Code to tools via MCP", https://code.claude.com/docs/en/mcp-quickstart and the MCP reference on code.claude.com. Skill and plugin layout checked against the Claude Code skills and plugins docs on code.claude.com, December 2026.
