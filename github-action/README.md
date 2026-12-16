# AxeBG GitHub Action

Remove backgrounds from images in your repo, on every push or on demand.
Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart (under 2 minutes)

1. Get a key at https://axebg.com/api and add it as a repository secret
   named `AXEBG_API_KEY` (Settings, Secrets and variables, Actions). Start
   with an `axe_test_` key: always a watermarked preview, never charged.
2. Copy `examples/workflow.yml` to `.github/workflows/remove-backgrounds.yml`
   and point `uses:` at the repo that hosts this action folder.
3. Push an image under `assets/`. The cutout is committed to
   `assets/cutouts/` with a `-cutout` suffix.

## Inputs

| Input | Default | Meaning |
|---|---|---|
| `api-key` | required | AxeBG API key, from a secret |
| `files` | empty | Paths or globs, one per line. Empty means changed images |
| `changed-only` | `true` | With no `files`, process images changed in the push or PR |
| `output-dir` | next to source | Folder for cutouts |
| `suffix` | `-cutout` | Added before the extension |
| `size` | `full` | preview, small, regular, medium, hd, full, 4k, auto, 50MP |
| `bg-color` | transparent | Hex colour, for example `FFFFFF` |
| `format` | `png` | png, jpg, webp or auto |

Output: `processed`, the number of images processed. Changed-file mode
needs `fetch-depth: 0` on checkout so the diff range exists. The action is
a composite action running `index.mjs` on the runner's Node, no build step
and no dependencies.
