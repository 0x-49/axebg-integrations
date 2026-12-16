# AxeBG

- `custom.axebg` connects Muse to AxeBG through its REST API. It authenticates with the registered `api_key` credential in the `X-Api-Key` header and calls only `axebg.com`.

- Helper `~/workspace/custom-connectors/custom.axebg/bin/axebg.py` checks health, reads the credit balance and removes backgrounds from an image URL or a local file. Install this folder as `~/workspace/custom-connectors/custom.axebg/` so the paths in this doc resolve.

- Download 3 full-resolution images a day. No account, no watermark, no card. Get a key at https://axebg.com (account page).

## Connect

- The connection is registered with `credentials.request_api_access` and these details. Reuse them to reconnect:

```json
{
  "provider": "axebg",
  "auth_scheme": "api_key",
  "placement": "custom_header:X-Api-Key",
  "api_hosts": ["axebg.com"]
}
```

- Before the first change in a conversation, prove access with a harmless read:

```text
python3 ~/workspace/custom-connectors/custom.axebg/bin/axebg.py health
python3 ~/workspace/custom-connectors/custom.axebg/bin/axebg.py account
```

## Credentials

- The registered connection holds the credential. Helpers import `/opt/muse/skills/custom-connector-setup/bin/dynamic_credentials.py`, which returns an `hsurr:` surrogate and places it where the provider reads the key. Muse swaps in the real credential only on an approved request to a registered host.

- Never put a key, token, password or cookie in this doc, a helper, a command argument, an environment variable or a log. Never ask the user to paste one in chat.

- Keep redirects disabled on authenticated requests.

- On a 401 or 403, check the request first. Confirm that the helper attached the credential, that the host is registered and that the placement and scopes match.

- Only when a request that carried the credential is still rejected, call `credentials.request_api_access` with the details above and `"reconnect": true`.

## Check health

- Read service status. No key is needed and nothing is charged.

```text
python3 ~/workspace/custom-connectors/custom.axebg/bin/axebg.py health
```

- A healthy reply is `{"ok": true}`.

## Read the credit balance

- Read the balance and free calls remaining before a batch of cutouts.

```text
python3 ~/workspace/custom-connectors/custom.axebg/bin/axebg.py account
```

- Read `data.attributes.credits` for the balance split and `data.attributes.api.free_calls` for free calls remaining.

## Remove a background

- Cut out the subject of one image and save the result to a local file. This changes account state because a successful call can charge credits.

```text
python3 ~/workspace/custom-connectors/custom.axebg/bin/axebg.py removebg --image-file product.jpg --size full --out cutout.png
python3 ~/workspace/custom-connectors/custom.axebg/bin/axebg.py removebg --image-url https://example.com/product.jpg --size preview --bg-color FFFFFF --out cutout.png
```

- Give exactly one of `--image-file` or `--image-url`. The `preview` size is 0.25MP and suits a quick check. Use `full` for the full resolution result.

- Optional flags are `--format` (png, jpg, webp, auto), `--bg-color` (hex such as FFFFFF, or a colour name, omit for transparent) and `--type` (auto, person, product, car).

- The helper prints JSON with the saved path, byte count, output width and height, credits charged and job id. Show the user the saved image rather than describing it from the JSON alone.

## Recover from errors

- A 401 `invalid_api_key` means the key is missing, malformed or revoked. Check placement and host first, then reconnect.

- A 402 `insufficient_credits` means the balance is too low for that size. Nothing was charged. Tell the user to top up at https://axebg.com or retry at `preview` size.

- A 429 `rate_limit_exceeded` means slow down and retry after the stated seconds. A refused call is never charged.

- A 400 means fix the request, for example a missing image or an unsupported parameter.

- After a failed or timed out cutout, check the balance with `account` before trying again, because the first request may have completed.

## Limits

- One image per call. Batch work is a loop of single calls, so check the balance first.

- The helper has no retry loop. Retry a 5xx once, because failed calls cost nothing.

- Health was verified live against https://axebg.com/v1/health. The removebg transport was verified with a mocked response. A live charged cutout is untested in this pack.

## Related skills

- [Remove Backgrounds With AxeBG](~/workspace/custom-skills/remove_backgrounds_axebg/SKILL.md)

- Use `muse.skill_search` to find other skills and `muse.connector_search` to find other connectors.
