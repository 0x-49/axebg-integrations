# AxeBG for Cline

Remove image backgrounds from inside Cline. Setup takes under 2 minutes.

Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart

1. Create an API key at https://axebg.com/api and export it where your editor can see it:

   ```sh
   export AXEBG_API_KEY="your-key-here"
   ```

2. Open the settings file from Cline itself: click the **MCP Servers** icon in the Cline toolbar, open the **Configure** tab, then click **Configure MCP Servers**. On disk the file is `~/.cline/data/settings/cline_mcp_settings.json`, shared by the extension, the CLI, and the SDK.
3. Merge the `axebg` entry from `cline_mcp_settings.json` in this folder into the `mcpServers` object and save.
4. Check that `axebg` connects and lists `remove_background`, `get_credits`, and `health`.
5. Try it:

   > Remove the background from photo.jpg

Or add it from the terminal:

```sh
cline mcp add axebg https://axebg.com/api/mcp --transport http --header "X-Api-Key: $AXEBG_API_KEY"
```

## Notes

- `"type": "streamableHttp"` is required in the JSON file, with that exact casing. Leaving `type` out defaults to the legacy SSE transport, which will not connect to AxeBG.
- The editor expands `${env:AXEBG_API_KEY}` in headers. If you use the Cline CLI and the variable is not expanded there, pass the header with `--header` from a shell where the variable is set, as above.
- `autoApprove` in the sample covers the two read-only tools. `remove_background` still asks first, which is the right default for a call that spends credits.

## AxeBG details

- Remote MCP (Streamable HTTP): `https://axebg.com/api/mcp`
- Tools: `remove_background`, `get_credits`, `health`
- Auth: header `X-Api-Key` with your AxeBG API key. Create a key at https://axebg.com/api and keep it in the `AXEBG_API_KEY` environment variable where your client supports that.
- REST API: `POST https://axebg.com/v1/removebg`, health check `GET https://axebg.com/v1/health`, OpenAPI spec at https://axebg.com/openapi.json
- No key handy? Try the web tool first. Download 3 full-resolution images a day. No account, no watermark, no card.
- A local stdio MCP package (`axebg-mcp`) is coming. It is not published yet, so use the remote HTTP setup above.

Format source: Cline MCP documentation at docs.cline.bot, MCP overview page (checked December 2026).
