"""CrewAI example.

pip install crewai
export AXEBG_API_KEY=your_key_here
export OPENAI_API_KEY=your_key_here   # or your CrewAI LLM provider key
python example.py https://example.com/product.jpg
"""

import sys

from crewai import Agent, Crew, Task

from axebg_tool import AxeBGRemoveBackgroundTool


def main(image_url: str) -> None:
    image_editor = Agent(
        role="Product image editor",
        goal="Produce clean cutouts with transparent backgrounds",
        backstory="You prepare product photos for an online store.",
        tools=[AxeBGRemoveBackgroundTool()],
        verbose=True,
    )
    task = Task(
        description=(
            f"Remove the background from {image_url} at full size, "
            "save the cutout to cutout.png, and report its dimensions."
        ),
        expected_output="The saved file path and the cutout dimensions.",
        agent=image_editor,
    )
    crew = Crew(agents=[image_editor], tasks=[task])
    print(crew.kickoff())


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "https://example.com/product.jpg")
