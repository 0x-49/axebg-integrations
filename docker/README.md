# AxeBG CLI in Docker

The CLI with nothing to install locally.
Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart (under 2 minutes)

Get a key at https://axebg.com/api (start with an `axe_test_` key: always a
watermarked preview, never charged), build once from the integrations root,
then run against the current folder:

```sh
docker build -f docker/Dockerfile -t axebg .
docker run --rm -e AXEBG_API_KEY=axe_test_... -v "$PWD:/work" axebg \
  remove product.jpg -o cutout.png --size full
docker run --rm -e AXEBG_API_KEY=axe_test_... axebg account
docker run --rm axebg health
```

The key is passed by environment variable only, never baked into the image.
The container runs as the non-root `node` user with `/work` as its working
directory, so outputs land in the folder you mount. Same commands and flags
as the CLI in `../cli/` (`axebg --help` lists them).
