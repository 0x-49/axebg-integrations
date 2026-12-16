# AxeBG JavaScript / TypeScript SDK

Background removal with fetch. Zero dependencies, Node 18+, browsers, Deno,
Bun and edge runtimes.
Download 3 full-resolution images a day. No account, no watermark, no card.

## Quickstart (under 2 minutes)

Get a key at https://axebg.com/api (start with an `axe_test_` key: always a
watermarked preview, never charged), then:

```sh
export AXEBG_API_KEY=axe_test_...
npm install @axebg/sdk
```

```ts
import { AxeBG } from "@axebg/sdk";
import { readFile, writeFile } from "node:fs/promises";

const client = new AxeBG(); // reads AXEBG_API_KEY from the environment
const result = await client.removeBackground({
  imageFile: await readFile("product.jpg"),
  filename: "product.jpg",
  size: "full",
});
await writeFile("cutout.png", Buffer.from(result.image));
console.log("credits charged:", result.creditsCharged);
```

Other sources and options:

```ts
await client.removeBackground({ imageUrl: "https://example.com/product.jpg",
                                size: "full", bgColor: "FFFFFF", format: "png" });
await client.removeBackground({ imageFileB64: "<base64 string>", size: "preview" });
await client.account(); // credit balance and free calls remaining
await client.health();  // service status, no auth needed
```

`size` is one of preview, small, regular, medium, hd, full, 4k, auto, 50MP.
`format` is png, jpg, webp or auto. `type` is auto, person, product or car.
Errors throw `AxeBGError` with `.status`, `.code` and `.detail`. The endpoint
is remove.bg-compatible: `POST /v1/removebg` here, and `POST /v1.0/removebg`
with the same parameters if you are migrating.

## Build and test

```sh
npm run build   # tsc, emits dist/ with type declarations
npm test        # node test runner, mocked fetch plus one live health check
```

Tests import `src/index.ts` directly (Node type stripping), so they run
without a build step.
