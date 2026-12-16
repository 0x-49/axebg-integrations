# AxeBG Postman collection

Every endpoint, ready to send.
Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart (under 2 minutes)

1. In Postman: Import, then pick `axebg.postman_collection.json` and
   `axebg.postman_environment.json` from this folder.
2. Select the AxeBG environment and set `axebg_api_key` to your key from
   https://axebg.com/api (start with an `axe_test_` key: always a
   watermarked preview, never charged). The variable is marked secret.
3. Send "Health" (no auth), then "Remove background (file upload)": pick an
   image for `image_file`, keep `size=full`, and save the response body as
   your cutout. Credits and dimensions come back in the `X-Credits-Charged`,
   `X-Width` and `X-Height` response headers.

Included: health, account, removebg by file, URL and base64, plus the
remove.bg-compatible `/v1.0/removebg` and `/v1.0/account`. `size` is one of
preview, small, regular, medium, hd, full, 4k, auto, 50MP; `format` is png,
jpg, webp or auto; `bg_color` is hex (FFFFFF = pure white), omit it for
transparent; `type` is auto, person, product or car.
