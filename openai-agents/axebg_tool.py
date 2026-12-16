"""AxeBG background removal as an OpenAI Agents SDK tool.

Install: pip install openai-agents
Set AXEBG_API_KEY in the environment. Get a key at https://axebg.com/api
The Agents SDK itself reads OPENAI_API_KEY for the model.

OpenAI Agents SDK tool form: decorate a typed function with
@function_tool. The SDK builds the schema from the type hints and
reads the description from the docstring, including the Args section.
Pass it in Agent(tools=[remove_background]).
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from agents import function_tool

from axebg_client import AxeBGClient


def _run(client: AxeBGClient, **kwargs: Any) -> Dict[str, Any]:
    return client.remove_background(**kwargs)


@function_tool
def remove_background(
    image_url: Optional[str] = None,
    image_file_b64: Optional[str] = None,
    image_path: Optional[str] = None,
    size: str = "preview",
    format: str = "png",
    bg_color: Optional[str] = None,
    type: str = "auto",
    output_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Remove the background from an image with AxeBG and return the cutout.

    Provide exactly one image source. size defaults to preview, a
    0.25MP image; use size full for full resolution. Set bg_color to
    FFFFFF for a pure white background, or leave it empty for
    transparency. Set output_path to save the cutout to disk and get
    the path back; without output_path the cutout is returned as
    result_b64, which is large, so prefer output_path.

    Args:
        image_url: Public http(s) URL of the source image.
        image_file_b64: Base64 encoded source image.
        image_path: Path to a local source image file.
        size: preview (0.25MP), medium, hd, or full for full resolution.
        format: png, jpg, webp, or auto.
        bg_color: Hex colour such as FFFFFF for white. Omit for transparent.
        type: auto, person, product, or car.
        output_path: Where to save the cutout, for example cutout.png.
    """
    return _run(
        AxeBGClient(),
        image_url=image_url,
        image_file_b64=image_file_b64,
        image_path=image_path,
        size=size,
        format=format,
        bg_color=bg_color,
        type=type,
        output_path=output_path,
    )


def make_remove_background_tool(client: Optional[AxeBGClient] = None):
    """Build the same tool around a specific client instance.

    Useful for tests with a mock transport, or for per-tenant keys.
    """
    bound = client or AxeBGClient()

    @function_tool(name_override="remove_background")
    def _tool(
        image_url: Optional[str] = None,
        image_file_b64: Optional[str] = None,
        image_path: Optional[str] = None,
        size: str = "preview",
        format: str = "png",
        bg_color: Optional[str] = None,
        type: str = "auto",
        output_path: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Remove the background from an image with AxeBG.

        Args:
            image_url: Public http(s) URL of the source image.
            image_file_b64: Base64 encoded source image.
            image_path: Path to a local source image file.
            size: preview (0.25MP), medium, hd, or full for full resolution.
            format: png, jpg, webp, or auto.
            bg_color: Hex colour such as FFFFFF for white. Omit for transparent.
            type: auto, person, product, or car.
            output_path: Where to save the cutout, for example cutout.png.
        """
        return _run(
            bound,
            image_url=image_url,
            image_file_b64=image_file_b64,
            image_path=image_path,
            size=size,
            format=format,
            bg_color=bg_color,
            type=type,
            output_path=output_path,
        )

    return _tool
