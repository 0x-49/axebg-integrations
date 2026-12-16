"""LangChain (Python) example.

pip install langchain-core langchain-openai
export AXEBG_API_KEY=your_key_here
export OPENAI_API_KEY=your_key_here   # only for the agent part
python example.py https://example.com/product.jpg
"""

import os
import sys

from axebg_tool import remove_background


def direct_call(image_url: str) -> None:
    result = remove_background.invoke(
        {"image_url": image_url, "size": "full", "output_path": "cutout.png"}
    )
    print(result)


def agent_call(image_url: str) -> None:
    # Any chat model with tool calling works; swap the provider freely.
    from langchain_openai import ChatOpenAI

    model = ChatOpenAI(model=os.environ.get("AI_MODEL", "gpt-4o-mini"))
    model_with_tools = model.bind_tools([remove_background])
    response = model_with_tools.invoke(
        f"Remove the background from {image_url} at full size, "
        "save it to cutout.png, and tell me the dimensions."
    )
    print(response.tool_calls)
    # In a full agent loop (for example LangGraph create_react_agent)
    # the framework executes the tool call and feeds the result back.


if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else "https://example.com/product.jpg"
    direct_call(url)
    # agent_call(url)
