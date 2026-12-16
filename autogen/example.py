"""AutoGen / AG2 example.

pip install ag2
export AXEBG_API_KEY=your_key_here
export OPENAI_API_KEY=your_key_here   # or your AG2 LLM provider key
python example.py https://example.com/product.jpg

AG2 pattern: the assistant (caller) may suggest the tool call, the
user proxy (executor) runs the function.
"""

import os
import sys

from autogen import ConversableAgent, LLMConfig

from axebg_tool import register_remove_background


def main(image_url: str) -> None:
    llm_config = LLMConfig(
        {
            "api_type": "openai",
            "model": os.environ.get("AI_MODEL", "gpt-4o-mini"),
            "api_key": os.environ["OPENAI_API_KEY"],
        }
    )
    assistant = ConversableAgent(
        name="assistant",
        system_message="You edit product images. Use the remove_background tool.",
        llm_config=llm_config,
    )
    user_proxy = ConversableAgent(
        name="user_proxy",
        human_input_mode="NEVER",
        llm_config=False,
    )
    register_remove_background(caller=assistant, executor=user_proxy)

    user_proxy.initiate_chat(
        assistant,
        message=(
            f"Remove the background from {image_url} at full size, "
            "save the cutout to cutout.png, and tell me the dimensions."
        ),
        max_turns=4,
    )


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "https://example.com/product.jpg")
