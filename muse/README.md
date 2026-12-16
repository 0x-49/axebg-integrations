# AxeBG for Muse

Remove image backgrounds inside Muse with a custom connector and a skill.
Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart (under 2 minutes)

1. Get a key at https://axebg.com (account page).
2. Copy this folder to `~/workspace/custom-connectors/custom.axebg/` and copy `skill/` to `~/workspace/custom-skills/remove_backgrounds_axebg/`.
3. Ask Muse to connect AxeBG. Muse registers the key through its secure connection flow with provider `axebg`, scheme `api_key`, placement `custom_header:X-Api-Key`, host `axebg.com`. You paste the key once on the secure page, never in chat.
4. Ask Muse: "Remove the background from product.jpg at full size."

## Copy-paste config

`connector.yaml` beside `CONNECTOR.md` is the descriptor Muse reads:

```yaml
id: "custom.axebg"
title: "AxeBG"
description: "Remove image backgrounds, check credit balance and service health through the AxeBG API."
include_in_prompt: true
require_auth: true
aliases: ["background remover", "remove background", "removebg"]
```

## Example

```sh
python3 ~/workspace/custom-connectors/custom.axebg/bin/axebg.py health
python3 ~/workspace/custom-connectors/custom.axebg/bin/axebg.py account
python3 ~/workspace/custom-connectors/custom.axebg/bin/axebg.py removebg \
  --image-file product.jpg --size full --out cutout.png
```

Outside Muse, the same helper reads the key from the environment instead:

```sh
export AXEBG_API_KEY="your-key-here"
python3 bin/axebg.py removebg --image-url https://example.com/product.jpg --size preview --out cutout.png
```

The `preview` size is 0.25MP for a quick check. Use `full` for the publishable result. Add `--bg-color FFFFFF` for pure white, omit it for transparent.

## Files

- `connector.yaml` and `CONNECTOR.md`: the Muse custom connector, built to the template in `/opt/muse/skills/custom-connector-setup/`.
- `bin/axebg.py`: standard library helper. Inside Muse it uses the registered connection surrogate, so no key sits in a file or environment variable. Outside Muse it falls back to `AXEBG_API_KEY`.
- `skill/SKILL.md` and `skill/skill.yaml`: the matching skill. Install as `~/workspace/custom-skills/remove_backgrounds_axebg/`.
- `test_axebg.py`: mocked transport test for the removebg call.

## Tests

- Live: `python3 bin/axebg.py health` against https://axebg.com/v1/health.
- Mocked: `python3 test_axebg.py` fakes the removebg response and checks the request shape, saved bytes and printed metadata. No key and no charge.

AxeBG also serves a remote MCP server at https://axebg.com/api/mcp (tools `remove_background`, `get_credits`, `health`) if you prefer MCP over the REST helper.
