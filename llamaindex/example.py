"""LlamaIndex example.

pip install llama-index-core llama-index-llms-openai
export AXEBG_API_KEY=your_key_here
export OPENAI_API_KEY=your_key_here   # only for the agent part
python example.py https://example.com/product.jpg
"""

import asyncio
import os
import sys

from axebg_tool import remove_background_tool


def direct_call(image_url: str) -> None:
    result = remove_background_tool.call(
        image_url=image_url, size="full", output_path="cutout.png"
    )
    print(result)


async def agent_call(image_url: str) -> None:
    # Any tool-calling LLM works; swap the provider freely.
    from llama_index.core.agent.workflow import FunctionAgent
    from llama_index.llms.openai import OpenAI

    llm = OpenAI(model=os.environ.get("AI_MODEL", "gpt-4o-mini"))
    agent = FunctionAgent(tools=[remove_background_tool], llm=llm)
    response = await agent.run(
        user_msg=(
            f"Remove the background from {image_url} at full size, "
            "save it to cutout.png, and tell me the dimensions."
        )
    )
    print(response)


if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else "https://example.com/product.jpg"
    direct_call(url)
    # asyncio.run(agent_call(url))
