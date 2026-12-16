"""AxeBG background removal as a LlamaIndex tool.

Install: pip install llama-index-core
Set AXEBG_API_KEY in the environment. Get a key at https://axebg.com/api

LlamaIndex tool form: FunctionTool.from_defaults(fn, name=...,
description=...). The schema is inferred from the function signature
and Annotated descriptions. Pass the tool to an agent, for example
FunctionAgent(tools=[remove_background_tool], llm=...).
"""

from __future__ import annotations

from typing import Annotated, Any, Dict, Optional

from llama_index.core.tools import FunctionTool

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


def make_remove_background_fn(client: Optional[AxeBGClient] = None):
    bound = client or AxeBGClient()

    def remove_background(
        image_url: Annotated[
            Optional[str], "Public http(s) URL of the source image."
        ] = None,
        image_file_b64: Annotated[
            Optional[str], "Base64 encoded source image."
        ] = None,
        image_path: Annotated[
            Optional[str], "Path to a local source image file."
        ] = None,
        size: Annotated[
            str, "preview (0.25MP), medium, hd, or full for full resolution."
        ] = "preview",
        format: Annotated[str, "png, jpg, webp, or auto."] = "png",
        bg_color: Annotated[
            Optional[str],
            "Hex colour such as FFFFFF for white. Omit for transparent.",
        ] = None,
        type: Annotated[str, "auto, person, product, or car."] = "auto",
        output_path: Annotated[
            Optional[str], "Where to save the cutout, for example cutout.png."
        ] = None,
    ) -> Dict[str, Any]:
        """Remove an image background with AxeBG."""
        return bound.remove_background(
            image_url=image_url,
            image_file_b64=image_file_b64,
            image_path=image_path,
            size=size,
            format=format,
            bg_color=bg_color,
            type=type,
            output_path=output_path,
        )

    return remove_background


def make_remove_background_tool(
    client: Optional[AxeBGClient] = None,
) -> FunctionTool:
    return FunctionTool.from_defaults(
        fn=make_remove_background_fn(client),
        name="remove_background",
        description=DESCRIPTION,
    )


# Ready to use: reads AXEBG_API_KEY from the environment.
remove_background_tool = make_remove_background_tool()
