"""Tests for the CrewAI wrapper. Run: python3 test_axebg_tool.py

crewai and pydantic are MOCKED here (labelled mock): the real packages
are not installed, to avoid a heavy install. The mock BaseTool mirrors
the real shape used by axebg_tool.py: name, description, args_schema
class attributes and a _run method. HTTP is a mock transport, so no
network and no real key are used.
"""

import base64
import json
import os
import sys
import types
import unittest

# --- Mock pydantic (BaseModel, Field, PrivateAttr as used) ---
pydantic = types.ModuleType("pydantic")


class _BaseModel:
    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)


def _field(default=None, description=None, **kwargs):
    return default


def _private_attr(default=None):
    return default


pydantic.BaseModel = _BaseModel
pydantic.Field = _field
pydantic.PrivateAttr = _private_attr
sys.modules["pydantic"] = pydantic

# --- Mock crewai.tools.BaseTool ---
crewai = types.ModuleType("crewai")
crewai_tools = types.ModuleType("crewai.tools")


class _BaseTool:
    name = ""
    description = ""
    args_schema = None

    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)


crewai_tools.BaseTool = _BaseTool
crewai.tools = crewai_tools
sys.modules["crewai"] = crewai
sys.modules["crewai.tools"] = crewai_tools

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from axebg_client import AxeBGClient, AxeBGError, Response  # noqa: E402
from axebg_tool import AxeBGRemoveBackgroundTool, RemoveBackgroundInput  # noqa: E402


def make_client(calls, status=200, body=b"PNGDATA"):
    def transport(method, url, headers, payload, content_type):
        calls.append(
            {
                "method": method,
                "url": url,
                "headers": headers,
                "body": payload,
                "content_type": content_type,
            }
        )
        return Response(
            status=status,
            headers={"x-width": "800", "x-height": "600", "x-size": "preview"},
            body=body,
        )

    return AxeBGClient(api_key="axe_test_placeholder", transport=transport)


class TestCrewAITool(unittest.TestCase):
    def test_tool_metadata(self):
        tool = AxeBGRemoveBackgroundTool()
        self.assertEqual(tool.name, "remove_background")
        self.assertIn("0.25MP", tool.description)
        self.assertIs(tool.args_schema, RemoveBackgroundInput)

    def test_request_shape_and_result(self):
        calls = []
        tool = AxeBGRemoveBackgroundTool(client=make_client(calls))
        result = tool._run(image_url="https://example.com/product.jpg")
        self.assertEqual(len(calls), 1)
        call = calls[0]
        self.assertEqual(call["method"], "POST")
        self.assertEqual(call["url"], "https://axebg.com/v1/removebg")
        self.assertEqual(call["headers"]["X-Api-Key"], "axe_test_placeholder")
        self.assertEqual(call["content_type"], "application/json")
        payload = json.loads(call["body"])
        self.assertEqual(payload["image_url"], "https://example.com/product.jpg")
        self.assertEqual(payload["size"], "preview")
        self.assertEqual(result["width"], 800)
        self.assertEqual(base64.b64decode(result["result_b64"]), b"PNGDATA")

    def test_validation_and_error_mapping(self):
        calls = []
        tool = AxeBGRemoveBackgroundTool(client=make_client(calls))
        with self.assertRaises(ValueError):
            tool._run()
        with self.assertRaises(ValueError):
            tool._run(
                image_url="https://example.com/a.jpg",
                image_file_b64="AAAA",
            )
        self.assertEqual(calls, [])

        error_body = json.dumps(
            {"errors": [{"title": "Slow down", "code": "rate_limit_exceeded"}]}
        ).encode()
        bad_tool = AxeBGRemoveBackgroundTool(
            client=make_client([], status=429, body=error_body)
        )
        with self.assertRaises(AxeBGError) as ctx:
            bad_tool._run(image_url="https://example.com/product.jpg")
        self.assertEqual(ctx.exception.status, 429)
        self.assertEqual(ctx.exception.code, "rate_limit_exceeded")


if __name__ == "__main__":
    unittest.main(verbosity=2)
