"""AxeBG background removal as an Anthropic (Claude) tool.

Install: pip install anthropic
Set AXEBG_API_KEY in the environment. Get a key at https://axebg.com/api
The Anthropic SDK itself reads ANTHROPIC_API_KEY for the model.

Anthropic tool form: pass a tool definition dict with name,
description and input_schema (JSON Schema) in the tools parameter of
messages.create. Claude replies with a tool_use block; run
handle_tool_use(block) and send the returned dict back as a
tool_result block in the next user message. The same definition is
in tool.json for non-Python use.
"""

from __future__ import annotations

import json
from typing import Any, Dict, Optional

from axebg_client import AxeBGClient, AxeBGError

TOOL_DEFINITION: Dict[str, Any] = {
    "name": "remove_background",
    "description": (
        "Remove the background from an image with AxeBG and return the cutout. "
        "Use this when the user wants a transparent background, a white "
        "background product photo, or a cutout of a person, product, car or "
        "logo. Provide exactly one image source: image_url (public http or "
        "https URL), image_file_b64 (base64 encoded image), or image_path "
        "(local file). size defaults to preview, a 0.25MP image; use size "
        "full for full resolution. Set bg_color to FFFFFF for a pure white "
        "background, or omit it for transparency. Set output_path to save "
        "the cutout to disk and get the path back; without output_path the "
        "cutout is returned as result_b64, which is large, so prefer "
        "output_path. The result includes width, height and size."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "image_url": {
                "type": "string",
                "description": "Public http(s) URL of the source image.",
            },
            "image_file_b64": {
                "type": "string",
                "description": "Base64 encoded source image.",
            },
            "image_path": {
                "type": "string",
                "description": "Path to a local source image file.",
            },
            "size": {
                "type": "string",
                "enum": [
                    "preview",
                    "small",
                    "regular",
                    "medium",
                    "hd",
                    "full",
                    "4k",
                    "auto",
                    "50MP",
                ],
                "default": "preview",
                "description": "preview is 0.25MP; use full for full resolution.",
            },
            "format": {
                "type": "string",
                "enum": ["png", "jpg", "webp", "auto"],
                "default": "png",
            },
            "bg_color": {
                "type": "string",
                "description": "Hex colour such as FFFFFF for white. Omit for transparent.",
            },
            "type": {
                "type": "string",
                "enum": ["auto", "person", "product", "car"],
                "default": "auto",
            },
            "output_path": {
                "type": "string",
                "description": "Where to save the cutout, for example cutout.png.",
            },
        },
        "required": [],
        "additionalProperties": False,
    },
}

# Ready to pass as tools=[...] to messages.create.
TOOLS = [TOOL_DEFINITION]

_ALLOWED_INPUTS = set(TOOL_DEFINITION["input_schema"]["properties"])


def run_remove_background(
    tool_input: Dict[str, Any],
    client: Optional[AxeBGClient] = None,
) -> Dict[str, Any]:
    """Run the tool from a Claude tool_use input dict."""
    unknown = set(tool_input) - _ALLOWED_INPUTS
    if unknown:
        raise ValueError(f"Unknown input fields: {', '.join(sorted(unknown))}")
    bound = client or AxeBGClient()
    return bound.remove_background(**tool_input)


def handle_tool_use(
    block: Any,
    client: Optional[AxeBGClient] = None,
) -> Dict[str, Any]:
    """Turn one Claude tool_use block into a tool_result block.

    Accepts an SDK content block (with .id, .name, .input) or a plain
    dict with the same keys. Errors are returned with is_error true
    so Claude can recover instead of the loop crashing.
    """
    if isinstance(block, dict):
        tool_use_id, name, tool_input = block["id"], block["name"], block.get("input") or {}
    else:
        tool_use_id, name, tool_input = block.id, block.name, block.input or {}

    if name != "remove_background":
        return {
            "type": "tool_result",
            "tool_use_id": tool_use_id,
            "content": f"Unknown tool: {name}",
            "is_error": True,
        }
    try:
        result = run_remove_background(dict(tool_input), client=client)
        return {
            "type": "tool_result",
            "tool_use_id": tool_use_id,
            "content": json.dumps(result),
        }
    except (AxeBGError, ValueError) as exc:
        return {
            "type": "tool_result",
            "tool_use_id": tool_use_id,
            "content": str(exc),
            "is_error": True,
        }
