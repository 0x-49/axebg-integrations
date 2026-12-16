# AxeBG for Cursor

Remove image backgrounds from inside Cursor. Setup takes under 2 minutes.

Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart

1. Create an API key at https://axebg.com/api and export it where Cursor can see it. On macOS and Linux, add the export to your shell profile and launch Cursor from a terminal, or restart the app after setting it. On Windows, add it to your user environment variables.

   ```sh
   export AXEBG_API_KEY="your-key-here"
   ```

2. Copy `.cursor/mcp.json` from this folder into your project root, so the path is `.cursor/mcp.json` in your repo. For every project instead, put the same content in `~/.cursor/mcp.json`. Cursor merges the two files, and the project entry wins if a name appears in both.
3. Open **Customize** in the sidebar and check that `axebg` is enabled and lists its tools: `remove_background`, `get_credits`, and `health`.
4. Try it in Agent chat:

   > Remove the background from photo.jpg

## Notes

- Cursor remote entries need only `url` plus `headers`. There is no `type` field to set.
- `${env:AXEBG_API_KEY}` keeps the key out of the file, so the project config is safe to commit. Remote servers cannot read an `envFile`, so the variable must be in Cursor's own environment.
- Cursor cloud agents do not read local `mcp.json` files. Add the server in your Cursor account settings if you want it there, with the key pasted into the header field.

## AxeBG details

- Remote MCP (Streamable HTTP): `https://axebg.com/api/mcp`
- Tools: `remove_background`, `get_credits`, `health`
- Auth: header `X-Api-Key` with your AxeBG API key. Create a key at https://axebg.com/api and keep it in the `AXEBG_API_KEY` environment variable where your client supports that.
- REST API: `POST https://axebg.com/v1/removebg`, health check `GET https://axebg.com/v1/health`, OpenAPI spec at https://axebg.com/openapi.json
- No key handy? Try the web tool first. Download 3 full-resolution images a day. No account, no watermark, no card.
- A local stdio MCP package (`axebg-mcp`) is coming. It is not published yet, so use the remote HTTP setup above.

Format source: Cursor docs, MCP page at cursor.com/docs/mcp, and the Cursor guide at https://cursor.com/guides/coding-agent-mcp (checked December 2026).
