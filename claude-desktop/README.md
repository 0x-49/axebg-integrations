# AxeBG for Claude Desktop and claude.ai

Remove image backgrounds in Claude chat. Setup takes under 2 minutes. The same custom connector works in Claude Desktop, on claude.ai, and in the mobile apps, because Claude connects to it from Anthropic's cloud.

Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart: custom connector (recommended)

1. Create an API key at https://axebg.com/api
2. In Claude, open **Customize**, then **Connectors**. On Team and Enterprise plans an Owner does this in **Organization settings**, then **Connectors**.
3. Click **Add**, then **Add custom connector**. If the menu asks for a type, choose **Web**.
4. Name it `AxeBG` and paste the server URL:

   ```
   https://axebg.com/api/mcp
   ```

5. For sign-in, choose **API key** if offered, enter your key, and set **Send as** to the `X-Api-Key` header. If there is no API key option, choose **No sign-in** and add a request header instead: name `X-Api-Key`, value your key, marked required. The header name `x-api-key` is on Anthropic's standard list.
6. Click **Add**. If the connector shows **Connect**, click it.
7. In a chat, turn the AxeBG connector on with the **+** button, then try:

   > Remove the background from photo.jpg

   Attach the photo to the chat, or give Claude an image URL.

## Local config file (coming soon)

`claude_desktop_config.json` in this folder is for the local stdio package. That package, `axebg-mcp`, is not published yet, so this file will not work today. It is included so the shape is ready: merge the `axebg` entry into the `mcpServers` object of your existing file (macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`, Windows: `%APPDATA%\Claude\claude_desktop_config.json`), replace `YOUR_AXEBG_API_KEY` with your key, then quit Claude Desktop completely and reopen it. Note that this file does not expand environment variables, and remote URLs do not belong in it. Remote servers go through the connector steps above.

## Notes

- On the Free plan you can add one custom connector.
- To change the URL or key later, remove the connector and add it again.
- On Team and Enterprise plans, everyone using the connector shares the key you enter.

## AxeBG details

- Remote MCP (Streamable HTTP): `https://axebg.com/api/mcp`
- Tools: `remove_background`, `get_credits`, `health`
- Auth: header `X-Api-Key` with your AxeBG API key. Create a key at https://axebg.com/api and keep it in the `AXEBG_API_KEY` environment variable where your client supports that.
- REST API: `POST https://axebg.com/v1/removebg`, health check `GET https://axebg.com/v1/health`, OpenAPI spec at https://axebg.com/openapi.json
- No key handy? Try the web tool first. Download 3 full-resolution images a day. No account, no watermark, no card.
- A local stdio MCP package (`axebg-mcp`) is coming. It is not published yet, so use the remote HTTP setup above.

Format source: Anthropic, "Add a connector that isn't in the directory", https://claude.com/docs/connectors/custom/add-unlisted (checked December 2026), including the request header and API key sign-in options.
