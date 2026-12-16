# AxeBG for Continue

Remove image backgrounds from inside Continue in VS Code or JetBrains. Setup takes under 2 minutes.

Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart

1. Create an API key at https://axebg.com/api
2. Add the key to `~/.continue/.env` so it stays out of your config:

   ```
   AXEBG_API_KEY=your-key-here
   ```

3. Pick one config location:
   - Global: merge the `mcpServers` list from `config.yaml` in this folder into `~/.continue/config.yaml` (Windows: `%USERPROFILE%\.continue\config.yaml`), keeping your existing models and settings.
   - Per project: copy `.continue/mcpServers/axebg.yaml` from this folder into your workspace, so the path is `.continue/mcpServers/axebg.yaml`. A standalone block file needs the `name`, `version`, and `schema` fields at the top, which the sample already has.
4. Restart your editor or reload the Continue extension so it reads the new config.
5. Switch Continue to **Agent mode**. MCP tools only run in agent mode.
6. Try it:

   > Remove the background from photo.jpg

## Notes

- Continue `mcpServers` is a list, not an object. This is the most common copy-paste mistake from other clients.
- The transport value is `streamable-http` with a hyphen.
- Headers go under `requestOptions.headers`. A top-level `headers` key is ignored.
- `${{ secrets.AXEBG_API_KEY }}` reads the value from `~/.continue/.env`.
- Heads up: the Continue project is no longer actively maintained since its final release in mid 2026. The extensions still work, but expect no fixes if a future editor update breaks something.

## AxeBG details

- Remote MCP (Streamable HTTP): `https://axebg.com/api/mcp`
- Tools: `remove_background`, `get_credits`, `health`
- Auth: header `X-Api-Key` with your AxeBG API key. Create a key at https://axebg.com/api and keep it in the `AXEBG_API_KEY` environment variable where your client supports that.
- REST API: `POST https://axebg.com/v1/removebg`, health check `GET https://axebg.com/v1/health`, OpenAPI spec at https://axebg.com/openapi.json
- No key handy? Try the web tool first. Download 3 full-resolution images a day. No account, no watermark, no card.
- A local stdio MCP package (`axebg-mcp`) is coming. It is not published yet, so use the remote HTTP setup above.

Format source: Continue documentation at docs.continue.dev, MCP servers and config reference pages (checked December 2026).
