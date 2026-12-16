# AxeBG for OpenCode

Remove image backgrounds from inside OpenCode. Setup takes under 2 minutes.

Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart: remote MCP server

1. Create an API key at https://axebg.com/api and export it:

   ```sh
   export AXEBG_API_KEY="your-key-here"
   ```

2. Copy `opencode.json` from this folder into your project root, or merge its `mcp` block into `~/.config/opencode/opencode.json` to use AxeBG in every project. The two files merge, so a project file can add servers on top of your global one.

   Or add it from the CLI:

   ```sh
   opencode mcp add axebg --url https://axebg.com/api/mcp --header "X-Api-Key=$AXEBG_API_KEY"
   ```

3. Check the connection:

   ```sh
   opencode mcp list
   ```

   You should see `axebg` connected. Its tools appear with the server name as a prefix, such as `axebg_remove_background`.

4. Try it:

   > Remove the background from photo.jpg

## Custom tool alternative

`.opencode/tools/axebg.ts` in this folder is a native OpenCode custom tool that calls the AxeBG REST API directly. Copy it to `.opencode/tools/axebg.ts` in your project, or to `~/.config/opencode/tools/axebg.ts` for every project. The filename becomes the tool name. It reads a local file path and writes the cutout beside the source, which suits local photos better than passing base64 through the prompt. Pick either the MCP server or the custom tool. You do not need both.

## Notes

- OpenCode remote entries use `"type": "remote"`, not `http`. The `type` and `url` fields are both required.
- `{env:AXEBG_API_KEY}` is filled in from your environment, so the config file is safe to commit. An unset variable becomes an empty string, which shows up as an auth error, so check the export if calls fail.
- `"oauth": false` stops OpenCode from starting an OAuth login flow. AxeBG uses an API key header instead.

## AxeBG details

- Remote MCP (Streamable HTTP): `https://axebg.com/api/mcp`
- Tools: `remove_background`, `get_credits`, `health`
- Auth: header `X-Api-Key` with your AxeBG API key. Create a key at https://axebg.com/api and keep it in the `AXEBG_API_KEY` environment variable where your client supports that.
- REST API: `POST https://axebg.com/v1/removebg`, health check `GET https://axebg.com/v1/health`, OpenAPI spec at https://axebg.com/openapi.json
- No key handy? Try the web tool first. Download 3 full-resolution images a day. No account, no watermark, no card.
- A local stdio MCP package (`axebg-mcp`) is coming. It is not published yet, so use the remote HTTP setup above.

Format source: OpenCode docs, "MCP servers", https://opencode.ai/v1/docs/mcp-servers/ and "Custom Tools" on opencode.ai (checked December 2026).
