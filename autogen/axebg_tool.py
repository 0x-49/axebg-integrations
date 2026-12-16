"""AxeBG background removal as an AutoGen / AG2 function tool.

Install: pip install ag2
Set AXEBG_API_KEY in the environment. Get a key at https://axebg.com/api

Which AutoGen? There are two lines with different APIs:
  AG2 (the community fork, package "ag2", import "autogen") uses
  ConversableAgent plus register_function(caller=..., executor=...).
  That is the pattern in this file.
  Microsoft AutoGen 0.4+ (package "autogen-agentchat", import
  "autogen_agentchat") instead takes tools=[...] on AssistantAgent.
  The plain remove_background function below works in both: wrap it
  in autogen_core.tools.FunctionTool for the Microsoft line. See the
  README for that snippet. Do not mix imports from the two lines.
"""

from __future__ import annotations

from typing import Annotated, Any, Dict, Optional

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


def make_remove_background(client: Optional[AxeBGClient] = None):
    """Return the tool function, optionally bound to a client.

    AG2 builds the tool schema from the type hints and the Annotated
    descriptions, so keep both accurate.
    """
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


# Ready to register: reads AXEBG_API_KEY from the environment.
remove_background = make_remove_background()


def register_remove_background(caller: Any, executor: Any, client: Optional[AxeBGClient] = None) -> None:
    """Register the tool with an AG2 caller and executor pair.

    The caller is the LLM agent that may suggest the call; the
    executor is the agent that actually runs the function.
    """
    from autogen import register_function

    register_function(
        make_remove_background(client),
        caller=caller,
        executor=executor,
        name="remove_background",
        description=DESCRIPTION,
    )
