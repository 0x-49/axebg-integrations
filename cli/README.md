# AxeBG CLI

Remove backgrounds from the terminal. Node 18+ edition with zero
dependencies, plus a Python edition with the same commands.
Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart (under 2 minutes)

Get a key at https://axebg.com/api (start with an `axe_test_` key: always a
watermarked preview, never charged), then:

```sh
export AXEBG_API_KEY=axe_test_...
npm install -g @axebg/cli        # or run node bin/axebg.mjs directly

axebg remove product.jpg -o cutout.png --size full
axebg remove photo.jpg --bg-color FFFFFF          # pure white background
axebg remove --url https://example.com/photo.jpg -o cutout.png
axebg account                                     # balance and free calls
axebg health                                      # service status, no key needed
```

No `-o` means the output lands next to the input as `<name>-cutout.png`.
`--size` is one of preview, small, regular, medium, hd, full, 4k, auto,
50MP (default preview). `--format` is png, jpg, webp or auto. `--type` is
auto, person, product or car. The key is read from `AXEBG_API_KEY` only,
never from a flag, so it stays out of shell history and process lists.

Python edition (needs the sibling `../python-sdk/` folder):

```sh
python3 axebg_cli.py remove product.jpg -o cutout.png --size full
```

## Tests

```sh
npm test   # node test runner against a local mock API, both CLIs
```
