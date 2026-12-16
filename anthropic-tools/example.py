"""Anthropic (Claude) tool use example: the full tool loop.

pip install anthropic
export AXEBG_API_KEY=your_key_here
export ANTHROPIC_API_KEY=your_key_here
export ANTHROPIC_MODEL=your_model_id_here
python example.py https://example.com/product.jpg
"""

import os
import sys

import anthropic

from axebg_tool import TOOLS, handle_tool_use


def main(image_url: str) -> None:
    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY
    model = os.environ["ANTHROPIC_MODEL"]
    messages = [
        {
            "role": "user",
            "content": (
                f"Remove the background from {image_url} at full size, "
                "save the cutout to cutout.png, and tell me the dimensions."
            ),
        }
    ]

    for _ in range(5):  # cap the loop so a stuck tool cannot run forever
        response = client.messages.create(
            model=model,
            max_tokens=1024,
            tools=TOOLS,
            messages=messages,
        )
        if response.stop_reason != "tool_use":
            print("".join(b.text for b in response.content if b.type == "text"))
            return
        # Append the assistant turn exactly as returned, then send one
        # tool_result per tool_use block in a single user message.
        messages.append({"role": "assistant", "content": response.content})
        messages.append(
            {
                "role": "user",
                "content": [
                    handle_tool_use(block)
                    for block in response.content
                    if block.type == "tool_use"
                ],
            }
        )
    raise RuntimeError("Tool loop did not finish within 5 turns")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "https://example.com/product.jpg")
