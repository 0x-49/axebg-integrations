# AxeBG for ChatGPT

Two routes: a GPT Action (OpenAPI) and an MCP server connection.
Download 3 full-resolution images a day. No account, no watermark, no card.

Read this first: OpenAI retired custom GPTs on the standard schedule on 11 December 2026, and custom actions do not carry over to the plugins that replace them. The Action schema in this folder still works in a GPT that remains editable in your account or workspace, and it is the route that supports an API key header today. For new setups, prefer the MCP route and read its auth limit below.

## Quickstart, GPT Action (under 2 minutes)

1. Get a key at https://axebg.com (account page).
2. Open your GPT in the GPT editor, go to Actions, select Create new action.
3. Set Authentication to API key, then Custom header, header name `X-Api-Key`, and paste your key. OpenAI stores it encrypted. The key belongs to the GPT builder, so every user of the GPT spends from that one account.
4. Paste the contents of `gpt-actions-openapi.yaml` as the schema.
5. Paste `custom-gpt-instructions.txt` into the GPT instructions.
6. Test with a public image URL at preview size.

## Quickstart, MCP server (under 2 minutes)

1. On ChatGPT web, open Plugins, select the plus button, then Add custom MCP server. No developer mode step is needed in the current flow.
2. Name it AxeBG and enter the server URL `https://axebg.com/api/mcp`.
3. Accept the risk warning and select Create as a plugin, then review the discovered tools: `remove_background`, `get_credits`, `health`.
4. In a conversation, type `@` and select the plugin.

Auth limit, stated plainly: the ChatGPT custom MCP form offers OAuth or no authentication, with no custom header field. AxeBG protects `remove_background` and `get_credits` with a key, so those tools cannot authenticate through that form today. `health` needs no key. Use the GPT Action route for key protected calls, or put an OAuth front in front of the MCP server. `mcp-connector.json` records the intended config, with the key named only as the `AXEBG_API_KEY` environment variable.

Plan limit: full custom MCP support is a Business and Enterprise or Edu workspace feature on the web. Check your plan if the option is missing.

## Example

Ask the GPT: "Remove the background from https://example.com/product.jpg, white background, preview first."

It calls `POST https://axebg.com/v1/removebg` with a JSON body:

```json
{ "image_url": "https://example.com/product.jpg", "size": "preview", "bg_color": "FFFFFF" }
```

The `preview` size is 0.25MP for a quick check. `full` is the publishable result. Prefer `image_url`: action request and response payloads are size limited, so large base64 images and large full size results can fail. The result URL expires fast, so download promptly.

## Files

- `gpt-actions-openapi.yaml`: actions safe trimmed schema with three operations, `removeBackground`, `getAccount`, `getHealth`, and `apiKey` auth in the `X-Api-Key` header.
- `mcp-connector.json`: MCP connection details and the auth limit note.
- `custom-gpt-instructions.txt`: paste into the GPT instructions field.

Full API spec: https://axebg.com/openapi.json
