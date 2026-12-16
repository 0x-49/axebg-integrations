# AxeBG for Hermes Agent

Remove image backgrounds from inside Hermes Agent. Setup takes under 2 minutes.

Download 3 full-resolution images a day. No account, no watermark, no card.

## Which Hermes this is

"Hermes" is an ambiguous name. This folder covers **Hermes Agent by Nous Research** (https://github.com/NousResearch/hermes-agent), the self-improving open source agent that runs on your own machine or server. It is not the Hermes family of language models, although Hermes Agent can use those models like any other provider. If you meant a different Hermes, the generic remote MCP details at the bottom still apply to any MCP client.

## Quickstart

1. Create an API key at https://axebg.com/api
2. Put the key in `~/.hermes/.env`:

   ```
   AXEBG_API_KEY=your-key-here
   ```

3. Merge the `mcp_servers` block from `config.yaml` in this folder into `~/.hermes/config.yaml`. If you use a non-default Hermes profile, edit that profile's `config.yaml` instead, or the change silently does nothing.
4. Make sure MCP support is installed. The standard install script includes it. If tools do not appear, install the `mcp` Python package into the Hermes environment.
5. Start Hermes, or run `/reload-mcp` in a running session. Check the server with:

   ```sh
   hermes mcp test axebg
   ```

   You should see the tools `remove_background`, `get_credits`, and `health`. Hermes registers MCP tools with a server prefix, so expect names along the lines of `mcp_axebg_remove_background`. Exact prefix style has changed between versions, so trust the `hermes mcp test` output.

6. Try it:

   > Remove the background from photo.jpg

## Notes

- A Hermes MCP entry is either stdio (`command`) or HTTP (`url`), never both. This one is HTTP, so nothing runs locally.
- `${AXEBG_API_KEY}` in the YAML is expanded from your environment, including values in `~/.hermes/.env`, so the config file holds no secret.
- You can also add the server with `hermes mcp add axebg --url https://axebg.com/api/mcp` and then add the header in the YAML.

## AxeBG details

- Remote MCP (Streamable HTTP): `https://axebg.com/api/mcp`
- Tools: `remove_background`, `get_credits`, `health`
- Auth: header `X-Api-Key` with your AxeBG API key. Create a key at https://axebg.com/api and keep it in the `AXEBG_API_KEY` environment variable where your client supports that.
- REST API: `POST https://axebg.com/v1/removebg`, health check `GET https://axebg.com/v1/health`, OpenAPI spec at https://axebg.com/openapi.json
- No key handy? Try the web tool first. Download 3 full-resolution images a day. No account, no watermark, no card.
- A local stdio MCP package (`axebg-mcp`) is coming. It is not published yet, so use the remote HTTP setup above.

Format source: Hermes Agent documentation, MCP feature page at hermes-agent.nousresearch.com/docs, and the NousResearch/hermes-agent repository (checked December 2026).
