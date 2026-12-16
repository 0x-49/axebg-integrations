#!/usr/bin/env python3
"""Grok plus AxeBG, xAI chat completions tool calling. Standard library only.

Flow: send the user message with the tools from tools.json, Grok replies
with tool_calls, this script executes the AxeBG call locally, sends the
result back as a tool message, and prints Grok's final answer.

Setup:
  export XAI_API_KEY="your-xai-key"
  export AXEBG_API_KEY="your-axebg-key"   # get one at https://axebg.com
  python3 example.py "Remove the background from https://example.com/product.jpg"

Download 3 full-resolution images a day. No account, no watermark, no card.
"""
import json
import os
import sys
import urllib.request

XAI_URL = "https://api.x.ai/v1/chat/completions"
AXEBG_BASE = "https://axebg.com"
MODEL = os.environ.get("XAI_MODEL", "grok-4")


def post_json(url, payload, headers):
    request = urllib.request.Request(
        url, data=json.dumps(payload).encode(), method="POST"
    )
    request.add_header("Content-Type", "application/json")
    for name, value in headers.items():
        request.add_header(name, value)
    with urllib.request.urlopen(request, timeout=120) as response:
        return json.loads(response.read().decode()), response.headers


def remove_background(image_url, size="preview", format="png", bg_color=None,
                      type="auto", out="cutout.png"):
    payload = {"image_url": image_url, "size": size, "format": format, "type": type}
    if bg_color:
        payload["bg_color"] = bg_color
    request = urllib.request.Request(
        AXEBG_BASE + "/v1/removebg", data=json.dumps(payload).encode(), method="POST"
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


def get_credits():
    request = urllib.request.Request(AXEBG_BASE + "/v1/account")
    request.add_header("X-Api-Key", os.environ["AXEBG_API_KEY"])
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode())


def health():
    with urllib.request.urlopen(AXEBG_BASE + "/v1/health", timeout=30) as response:
        return json.loads(response.read().decode())


FUNCTIONS = {
    "remove_background": remove_background,
    "get_credits": get_credits,
    "health": health,
}


def grok(messages, tools):
    body, _ = post_json(
        XAI_URL,
        {"model": MODEL, "messages": messages, "tools": tools, "tool_choice": "auto"},
        {"Authorization": "Bearer " + os.environ["XAI_API_KEY"]},
    )
    return body["choices"][0]["message"]


def main():
    prompt = sys.argv[1] if len(sys.argv) > 1 else (
        "Remove the background from https://example.com/product.jpg at preview size."
    )
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "tools.json")) as handle:
        tools = json.load(handle)
    messages = [{"role": "user", "content": prompt}]
    message = grok(messages, tools)
    tool_calls = message.get("tool_calls") or []
    if not tool_calls:
        print(message.get("content", ""))
        return 0
    messages.append(message)
    for call in tool_calls:
        name = call["function"]["name"]
        args = json.loads(call["function"]["arguments"] or "{}")
        result = FUNCTIONS[name](**args)
        print("tool %s -> %s" % (name, json.dumps(result)))
        messages.append({
            "role": "tool",
            "tool_call_id": call["id"],
            "name": name,
            "content": json.dumps(result),
        })
    final = grok(messages, tools)
    print(final.get("content", ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
