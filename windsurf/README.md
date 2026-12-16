# AxeBG for Windsurf

Remove image backgrounds from inside Windsurf Cascade. Setup takes under 2 minutes. Windsurf is now also called Devin Desktop. The editor and its MCP support carried over, and this config works for both names.

Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart

1. Create an API key at https://axebg.com/api and export it in the environment Windsurf starts from:

   ```sh
   export AXEBG_API_KEY="your-key-here"
   ```

2. Open the MCP config file from inside the editor so you edit the file Cascade actually reads: in the Cascade panel, open the **...** menu, then the **Open MCP config file** icon in the MCPs section. Current paths are `~/.config/devin/mcp_config.json` on macOS and Linux and `%APPDATA%\devin\mcp_config.json` on Windows. Older installs used `~/.codeium/windsurf/mcp_config.json`.
3. Merge the `axebg` entry from `mcp_config.json` in this folder into the `mcpServers` object, then save and press refresh in the MCP menu.
4. Check that `axebg` is on and lists `remove_background`, `get_credits`, and `health`.
5. Try it in Cascade:

   > Remove the background from photo.jpg

## Notes

- Windsurf remote entries use `serverUrl`, not `url`. Current versions also accept `url`, and the newer Devin Local agent documents only `url`, so if you use Devin Local, rename `serverUrl` to `url` and keep everything else the same.
- `${env:AXEBG_API_KEY}` is expanded when the server starts, so the file holds no secret. If the variable is unset it becomes an empty string and calls fail with an auth error. Quit and relaunch from a shell where the variable is set if that happens.
- Cascade caps the total tool count across servers, so disable servers you are not using if tools go missing.

## AxeBG details

- Remote MCP (Streamable HTTP): `https://axebg.com/api/mcp`
- Tools: `remove_background`, `get_credits`, `health`
- Auth: header `X-Api-Key` with your AxeBG API key. Create a key at https://axebg.com/api and keep it in the `AXEBG_API_KEY` environment variable where your client supports that.
- REST API: `POST https://axebg.com/v1/removebg`, health check `GET https://axebg.com/v1/health`, OpenAPI spec at https://axebg.com/openapi.json
- No key handy? Try the web tool first. Download 3 full-resolution images a day. No account, no watermark, no card.
- A local stdio MCP package (`axebg-mcp`) is coming. It is not published yet, so use the remote HTTP setup above.

Format source: Windsurf / Devin Desktop Cascade MCP documentation, now hosted under docs.devin.ai (the old docs.windsurf.com address redirects there), checked December 2026.
