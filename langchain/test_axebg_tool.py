"""Tests for the LangChain wrapper. Run: python3 test_axebg_tool.py

langchain_core and pydantic are MOCKED here (labelled mock): the real
packages are not installed, to avoid a heavy install. The mock tool
decorator mirrors the real shape used by axebg_tool.py: a tool object
with name, description, args_schema and invoke(dict). HTTP is a mock
transport, so no network and no real key are used.
"""

import base64
import json
import os
import sys
import tempfile
import types
import unittest

# --- Mock pydantic (only BaseModel + Field as used by the wrapper) ---
pydantic = types.ModuleType("pydantic")


class _BaseModel:
    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)


def _field(default=None, description=None, **kwargs):
    return default


pydantic.BaseModel = _BaseModel
pydantic.Field = _field
sys.modules["pydantic"] = pydantic

# --- Mock langchain_core.tools (tool decorator + StructuredTool) ---
langchain_core = types.ModuleType("langchain_core")
lc_tools = types.ModuleType("langchain_core.tools")


class _FakeTool:
    def __init__(self, func, name, description, args_schema):
        self.func = func
        self.name = name
        self.description = description
        self.args_schema = args_schema

    def invoke(self, args):
        return self.func(**args)


def _tool(name=None, args_schema=None, description=None):
    def decorator(func):
        return _FakeTool(func, name or func.__name__, description, args_schema)

    return decorator


class _StructuredTool(_FakeTool):
    @classmethod
    def from_function(cls, func, name, description, args_schema):
        return cls(func, name, description, args_schema)


lc_tools.tool = _tool
lc_tools.StructuredTool = _StructuredTool
langchain_core.tools = lc_tools
sys.modules["langchain_core"] = langchain_core
sys.modules["langchain_core.tools"] = lc_tools

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from axebg_client import AxeBGClient, AxeBGError, Response  # noqa: E402
import axebg_tool  # noqa: E402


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
            headers={
                "x-width": "800",
                "x-height": "600",
                "x-size": "full",
                "x-job-id": "job_test",
            },
            body=body,
        )

    return AxeBGClient(api_key="axe_test_placeholder", transport=transport)


class TestLangChainTool(unittest.TestCase):
    def test_tool_metadata(self):
        self.assertEqual(axebg_tool.remove_background.name, "remove_background")
        self.assertIn("0.25MP", axebg_tool.remove_background.description)

    def test_request_shape_and_result(self):
        calls = []
        tool = axebg_tool.make_remove_background_tool(make_client(calls))
        result = tool.invoke(
            {
                "image_url": "https://example.com/product.jpg",
                "size": "full",
                "bg_color": "FFFFFF",
            }
        )
        self.assertEqual(len(calls), 1)
        call = calls[0]
        self.assertEqual(call["method"], "POST")
        self.assertEqual(call["url"], "https://axebg.com/v1/removebg")
        self.assertEqual(call["headers"]["X-Api-Key"], "axe_test_placeholder")
        self.assertEqual(call["content_type"], "application/json")
        payload = json.loads(call["body"])
        self.assertEqual(payload["image_url"], "https://example.com/product.jpg")
        self.assertEqual(payload["size"], "full")
        self.assertEqual(payload["bg_color"], "FFFFFF")
        self.assertEqual(payload["format"], "png")
        self.assertEqual(result["width"], 800)
        self.assertEqual(result["height"], 600)
        self.assertEqual(base64.b64decode(result["result_b64"]), b"PNGDATA")

    def test_multipart_image_path_and_output_path(self):
        calls = []
        tool = axebg_tool.make_remove_background_tool(make_client(calls))
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, "in.jpg")
            out = os.path.join(tmp, "cutout.png")
            with open(src, "wb") as fh:
                fh.write(b"JPEGDATA")
            result = tool.invoke({"image_path": src, "output_path": out})
            with open(out, "rb") as fh:
                self.assertEqual(fh.read(), b"PNGDATA")
        call = calls[0]
        self.assertTrue(call["content_type"].startswith("multipart/form-data; boundary="))
        self.assertIn(b'name="image_file"; filename="in.jpg"', call["body"])
        self.assertIn(b"JPEGDATA", call["body"])
        self.assertIn(b'name="size"', call["body"])
        self.assertEqual(result["output_path"], out)
        self.assertNotIn("result_b64", result)

    def test_validation_and_error_mapping(self):
        calls = []
        tool = axebg_tool.make_remove_background_tool(make_client(calls))
        with self.assertRaises(ValueError):
            tool.invoke({})
        with self.assertRaises(ValueError):
            tool.invoke({"image_url": "https://x.test/a.jpg", "size": "huge"})
        self.assertEqual(calls, [])

        error_body = json.dumps(
            {"errors": [{"title": "Bad key", "code": "invalid_api_key", "detail": "nope"}]}
        ).encode()
        bad_tool = axebg_tool.make_remove_background_tool(
            make_client([], status=401, body=error_body)
        )
        with self.assertRaises(AxeBGError) as ctx:
            bad_tool.invoke({"image_url": "https://example.com/product.jpg"})
        self.assertEqual(ctx.exception.status, 401)
        self.assertEqual(ctx.exception.code, "invalid_api_key")


if __name__ == "__main__":
    unittest.main(verbosity=2)
