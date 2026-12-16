"""AxeBG background removal as a LangChain (Python) tool.

Install: pip install langchain-core
Set AXEBG_API_KEY in the environment. Get a key at https://axebg.com/api

Two equivalent forms are provided:
  remove_background        the @tool decorator form, ready to bind
  make_remove_background_tool(client)   StructuredTool factory, useful
                           when you want to inject a configured client
                           (for example a mock transport in tests)
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from langchain_core.tools import StructuredTool, tool
from pydantic import BaseModel, Field

from axebg_client import AxeBGClient

DESCRIPTION = (
    "Remove the background from an image with AxeBG and return the cutout. "
    "Provide exactly one image source: image_url (public http or https URL), "
    "image_file_b64 (base64 encoded image), or image_path (local file). "
    "size defaults to preview, a 0.25MP image; use size full for full "
    "resolution. Set bg_color to FFFFFF for a pure white background, or "
    "leave it empty for transparency. Set output_path to save the cutout "
    "to disk and get the path back; without output_path the cutout is "
    "returned as result_b64, which is large, so prefer output_path."
)


class RemoveBackgroundInput(BaseModel):
    image_url: Optional[str] = Field(
        default=None, description="Public http(s) URL of the source image."
    )
    image_file_b64: Optional[str] = Field(
        default=None, description="Base64 encoded source image."
    )
    image_path: Optional[str] = Field(
        default=None, description="Path to a local source image file."
    )
    size: str = Field(
        default="preview",
        description="preview (0.25MP), medium, hd, or full for full resolution.",
    )
    format: str = Field(default="png", description="png, jpg, webp, or auto.")
    bg_color: Optional[str] = Field(
        default=None,
        description="Hex colour such as FFFFFF for white. Omit for transparent.",
    )
    type: str = Field(
        default="auto", description="auto, person, product, or car."
    )
    output_path: Optional[str] = Field(
        default=None,
        description="Where to save the cutout, for example cutout.png.",
    )


def _run(client: AxeBGClient, **kwargs: Any) -> Dict[str, Any]:
    return client.remove_background(**kwargs)


@tool("remove_background", args_schema=RemoveBackgroundInput, description=DESCRIPTION)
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
    """Remove an image background with AxeBG. See DESCRIPTION."""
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


def make_remove_background_tool(
    client: Optional[AxeBGClient] = None,
) -> StructuredTool:
    """Build the same tool around a specific client instance."""
    bound = client or AxeBGClient()

    def _tool_fn(**kwargs: Any) -> Dict[str, Any]:
        return _run(bound, **kwargs)

    return StructuredTool.from_function(
        func=_tool_fn,
        name="remove_background",
        description=DESCRIPTION,
        args_schema=RemoveBackgroundInput,
    )
