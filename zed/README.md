# AxeBG for Zed

Remove image backgrounds from the Zed Agent. Setup takes under 2 minutes. Zed calls MCP servers "context servers".

Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart

1. Create an API key at https://axebg.com/api
2. Open your Zed settings file with the command palette action **zed: open settings file**. User settings live at `~/.config/zed/settings.json` on macOS and Linux, and `%APPDATA%\Zed\settings.json` on Windows.
3. Merge the `context_servers` block from `settings.json` in this folder into your settings, and replace `YOUR_AXEBG_API_KEY` with your key.
4. Check the server under **Settings**, then **AI**, then **MCP Servers**. The `axebg` entry should show as running with `remove_background`, `get_credits`, and `health`.
5. Try it in the Agent Panel:

   > Remove the background from photo.jpg

You can also skip the file editing: in **Settings**, **AI**, **MCP Servers**, click **Add Server**, choose **Add Remote Server**, and enter the name `axebg`, the URL `https://axebg.com/api/mcp`, and an `X-Api-Key` header with your key. Zed writes the same `context_servers` entry for you.

## Notes

- Zed does not document environment variable expansion in `headers`, so the key is a literal value in the file. Keep it in your user settings, not in a project `.zed/settings.json` that you commit.
- A remote entry needs only `url` and `headers`. There is no `type` field.
- If a remote server has no auth header, Zed may start an OAuth flow. The `X-Api-Key` header avoids that.
- Project level `.zed/settings.json` also works for shared setups, subject to Zed worktree trust. Do not put a real key in a committed project file.

## AxeBG details

- Remote MCP (Streamable HTTP): `https://axebg.com/api/mcp`
- Tools: `remove_background`, `get_credits`, `health`
- Auth: header `X-Api-Key` with your AxeBG API key. Create a key at https://axebg.com/api and keep it in the `AXEBG_API_KEY` environment variable where your client supports that.
- REST API: `POST https://axebg.com/v1/removebg`, health check `GET https://axebg.com/v1/health`, OpenAPI spec at https://axebg.com/openapi.json
- No key handy? Try the web tool first. Download 3 full-resolution images a day. No account, no watermark, no card.
- A local stdio MCP package (`axebg-mcp`) is coming. It is not published yet, so use the remote HTTP setup above.

Format source: Zed documentation, Model Context Protocol and Agent Settings pages at zed.dev/docs (checked December 2026).
