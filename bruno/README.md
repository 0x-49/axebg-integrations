# AxeBG Bruno collection

Every endpoint as plain-text .bru files you can commit to git.
Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart (under 2 minutes)

1. In Bruno: Open Collection, pick this folder.
2. Select the Local environment and set `axebg_api_key` to your key from
   https://axebg.com/api (start with an `axe_test_` key: always a
   watermarked preview, never charged). Keep real keys out of git: use a
   Bruno secret variable or an uncommitted environment.
3. Send Health (no auth), then Remove background (file upload): attach an
   image to `image_file` and save the response body as your cutout. Credits
   and dimensions are in the `X-Credits-Charged`, `X-Width` and `X-Height`
   response headers.

Included: health, account, removebg by file, URL and base64, plus the
remove.bg-compatible `/v1.0/removebg`. `size` is one of preview, small,
regular, medium, hd, full, 4k, auto, 50MP; `format` is png, jpg, webp or
auto; `bg_color` is hex (FFFFFF = pure white), omit for transparent.

Prefer Insomnia? `insomnia-export.json` in this folder imports the same
requests (Insomnia, Import, From File).
