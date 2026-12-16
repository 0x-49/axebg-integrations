---
name: axebg
description: Remove image backgrounds with the AxeBG MCP tools. Use when the user asks to remove, cut out, or make transparent the background of a photo, product shot, portrait, or any image, or asks about their AxeBG credit balance.
---

# AxeBG background removal

Use the AxeBG MCP server tools. The server is named `axebg` in the config that ships with this skill, so the tools appear as `mcp__axebg__remove_background`, `mcp__axebg__get_credits`, and `mcp__axebg__health`.

## Workflow

1. If the user gives an image URL, pass it as `image_url`.
2. If the user gives a local file such as `photo.jpg`, read the file, base64 encode it, and pass it as `image_base64`. The remote server cannot read local paths.
3. Call `remove_background`. Defaults are fine for a first pass: transparent PNG output.
4. Save the returned cutout next to the source file with a clear name such as `photo-cutout.png`, and tell the user the path. If the result includes a temporary result URL, you may also share that.
5. Show or describe the result so the user can check the edges before you overwrite anything. Never overwrite the original image.

## Options worth knowing

- `format`: `png` or `webp` keep transparency. `jpg` flattens onto `bg_color`, or white when no colour is given.
- `bg_color`: hex such as `FFFFFF` or a colour name, when the user wants a solid background instead of transparency.
- `size`: `preview` is the default small output. Ask for a larger size such as `full` when the user needs the cutout at working resolution.
- `type`: `auto`, `person`, `product`, or `car` when the subject is known.

## Credits and health

- Call `get_credits` when the user asks about balance or remaining free calls.
- Call `health` to check the service. It needs no API key.
- If a call fails with an auth error, the `AXEBG_API_KEY` environment variable is probably unset or wrong. Say so plainly and point the user to https://axebg.com/api to create a key. Never ask the user to paste a key into chat.

## REST fallback

Without MCP, the same service is at `POST https://axebg.com/v1/removebg` with header `X-Api-Key`, accepting `image_file`, `image_file_b64`, or `image_url`. Spec: https://axebg.com/openapi.json

No key handy? The web tool works without one. Download 3 full-resolution images a day. No account, no watermark, no card.
