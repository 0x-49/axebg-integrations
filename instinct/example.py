#!/usr/bin/env python3
"""AxeBG from any computer with Python. Standard library only.

This is the exact call an agent with a shell, such as Instinct on its
cloud computer, makes after reading instinct-instructions.txt.

  export AXEBG_API_KEY="your-axebg-key"   # get one at https://axebg.com
  python3 example.py https://example.com/product.jpg

Download 3 full-resolution images a day. No account, no watermark, no card.
"""
import json
import os
import sys
import urllib.request

BASE = "https://axebg.com"


def health():
    with urllib.request.urlopen(BASE + "/v1/health", timeout=30) as response:
        return json.loads(response.read().decode())


def remove_background(image_url, size="preview", out="cutout.png"):
    payload = {"image_url": image_url, "size": size}
    request = urllib.request.Request(
        BASE + "/v1/removebg", data=json.dumps(payload).encode(), method="POST"
    )
    request.add_header("Content-Type", "application/json")
    request.add_header("X-Api-Key", os.environ["AXEBG_API_KEY"])
    with urllib.request.urlopen(request, timeout=120) as response:
        data = response.read()
        headers = response.headers
    with open(out, "wb") as handle:
        handle.write(data)
    return {
        "saved": out,
        "bytes": len(data),
        "width": headers.get("X-Width"),
        "height": headers.get("X-Height"),
        "credits_charged": headers.get("X-Credits-Charged"),
    }


if __name__ == "__main__":
    print("health:", health())
    url = sys.argv[1] if len(sys.argv) > 1 else "https://example.com/product.jpg"
    print(json.dumps(remove_background(url), indent=2))
