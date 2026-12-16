# AxeBG Python SDK

Background removal in three lines. Standard library only, zero dependencies.
Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart (under 2 minutes)

Get a key at https://axebg.com/api (start with an `axe_test_` key: always a
watermarked preview, never charged), then:

```sh
export AXEBG_API_KEY=axe_test_...
pip install .   # from this folder, or just copy the axebg/ package
```

```python
from axebg import AxeBG

client = AxeBG()  # reads AXEBG_API_KEY from the environment
result = client.remove_background("product.jpg", size="full")
result.save("cutout.png")
print("credits charged:", result.credits_charged)
```

Other sources and options:

```python
client.remove_background(image_url="https://example.com/product.jpg", size="full",
                         bg_color="FFFFFF", format="png")   # pure white background
client.remove_background(image_file_b64="<base64 string>", size="preview")
client.account()   # credit balance and free calls remaining
client.health()    # service status, no auth needed
```

`image_file` also accepts raw bytes or a binary file object. `size` is one of
preview, small, regular, medium, hd, full, 4k, auto, 50MP. `format` is png,
jpg, webp or auto. `type` is auto, person, product or car. Errors raise
`AxeBGError` with `.status`, `.code` and `.detail` from the API error shape.
The endpoint is remove.bg-compatible: `POST /v1/removebg` here, and
`POST /v1.0/removebg` with the same parameters if you are migrating.

## Tests

```sh
python3 -m unittest discover -s tests -v
```

Mocked transport tests plus one live `GET /v1/health` check (no auth, no charge).
