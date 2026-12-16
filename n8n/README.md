# AxeBG in n8n

Importable workflow: health check, then background removal, cutout as a
binary file ready for the next node (Drive, S3, email, Slack).
Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart (under 2 minutes)

1. Get a key at https://axebg.com/api (start with an `axe_test_` key: always
   a watermarked preview, never charged).
2. In n8n: Workflows, Import from File, pick `axebg-workflow.json`.
3. Open the "AxeBG remove background" node and create the credential it asks
   for: a Header Auth credential named `AxeBG API Key` with header name
   `X-Api-Key` and your key as the value. The workflow ships with a
   placeholder, no key inside.
4. Replace the example `image_url` in the JSON body with your image (or map
   it from a previous node with an expression), then Execute workflow. The
   cutout arrives as binary data named `cutout`.

## Variations

- File upload instead of URL: set Body Content Type to Form-Data, add a
  file field `image_file` from the previous node's binary data, plus text
  fields `size` and optionally `bg_color` (hex, FFFFFF = pure white; omit
  for transparent) and `format` (png, jpg, webp, auto).
- `size` is one of preview, small, regular, medium, hd, full, 4k, auto,
  50MP. Default is preview; use full for full resolution.
- Add `Accept: application/json` as a header if you want JSON back
  (`data.result_b64`, `data.width`, `data.credits_charged`) instead of
  binary. Download results promptly; result URLs are not storage.
- Balance check: add an HTTP Request node, GET `https://axebg.com/v1/account`,
  same credential.
- Errors come back as `{ "errors": [{ "title", "code", "detail" }] }` with
  HTTP 400, 401, 402 or 429. Turn on "Continue On Fail" plus an IF node on
  the status if a failed image should not stop the batch.
