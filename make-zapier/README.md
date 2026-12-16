# AxeBG in Make and Zapier

No app install needed: one HTTP module or webhook step does it.
Download 3 full-resolution images a day. No account, no watermark, no card.

Get a key at https://axebg.com/api first (start with an `axe_test_` key:
always a watermarked preview, never charged). The key goes in a header,
never in the URL.

## The request (same for both tools)

| Field | Value |
|---|---|
| Method | POST |
| URL | `https://axebg.com/v1/removebg` |
| Header | `X-Api-Key: <your key>` |
| Body (JSON) | see below |

JSON body, pick exactly one image source:

```json
{ "image_url": "https://example.com/product.jpg", "size": "full" }
```

| JSON field | Values | Notes |
|---|---|---|
| `image_url` | public http(s) URL | Or use `image_file_b64` with a base64 string |
| `size` | preview, small, regular, medium, hd, full, 4k, auto, 50MP | Default preview; full is full resolution |
| `bg_color` | hex, e.g. `FFFFFF` | Omit for transparent |
| `format` | png, jpg, webp, auto | Default png |
| `type` | auto, person, product, car | Default auto |

The response body is the cutout image itself (binary). Credits and size are
in the `X-Credits-Charged`, `X-Width` and `X-Height` response headers. If
your tool handles binary awkwardly, add header `Accept: application/json`
and read `data.result_b64` (base64 cutout), `data.width`, `data.height` and
`data.credits_charged` from the JSON instead. Download results promptly;
result URLs are not storage.

## Make recipe

1. Add the HTTP app, "Make a request" module.
2. URL `https://axebg.com/v1/removebg`, Method POST.
3. Headers: add `X-Api-Key` with your key. For the JSON route also add
   `Accept` = `application/json`.
4. Body type: Raw, Content type: JSON (application/json). Body:
   `{ "image_url": "{{1.image_url}}", "size": "full" }` mapped from your
   trigger module.
5. Turn on "Parse response" if you used the JSON route, then map
   `data.result_b64` into your next module (for example Google Drive
   "Upload a file" with the base64 decoded, or an email attachment).
   Without the JSON route, the module output `Data` is the image file
   itself; map it straight into an upload module.
6. File upload variant: Body type Multipart/form-data, add a file field
   `image_file` mapped from a previous module, plus text fields `size`,
   `bg_color`, `format` as needed.

## Zapier recipe

1. Add "Webhooks by Zapier", event "Custom Request".
2. Method POST, URL `https://axebg.com/v1/removebg`.
3. Headers: `X-Api-Key` = your key, `Content-Type` = `application/json`,
   and `Accept` = `application/json` (Zapier handles the JSON route best).
4. Data: `{ "image_url": "<mapped URL field>", "size": "full" }`.
   Set "Unflatten" to No so the JSON goes out as written.
5. The step output gives you `data.result_b64`, `data.width`,
   `data.height`, `data.credits_charged`. To turn base64 into a file for
   the next step, use a "Formatter by Zapier" or Code step, or send it to
   a storage step that accepts base64. If the next app wants a URL, use
   `data.result_url` immediately in the same Zap run; it expires fast and
   is not storage.
6. Test the step with an `axe_test_` key first, check the output fields,
   then swap in your live key.

## Balance and health checks

- GET `https://axebg.com/v1/account` with the `X-Api-Key` header returns
  credit balance and free calls remaining.
- GET `https://axebg.com/v1/health` needs no key; handy as a first step to
  confirm connectivity.
- Errors return `{ "errors": [{ "title", "code", "detail" }] }` with HTTP
  400 (fix the request), 401 (bad key), 402 (insufficient credits) or 429
  (slow down). Add an error handler or filter on the status code so one bad
  image does not fail the whole run.
