"""OpenAI Agents SDK example.

pip install openai-agents
export AXEBG_API_KEY=your_key_here
export OPENAI_API_KEY=your_key_here
python example.py https://example.com/product.jpg
"""

import sys

from agents import Agent, Runner

from axebg_tool import remove_background


def main(image_url: str) -> None:
    agent = Agent(
        name="Image editor",
        instructions=(
            "You edit product images. Use the remove_background tool, "
            "then report the saved path and dimensions."
        ),
        tools=[remove_background],
    )
    result = Runner.run_sync(
        agent,
        f"Remove the background from {image_url} at full size and "
        "save the cutout to cutout.png.",
    )
    print(result.final_output)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "https://example.com/product.jpg")
