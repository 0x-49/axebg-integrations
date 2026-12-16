"""Tests for the LlamaIndex wrapper. Run: python3 test_axebg_tool.py

llama_index is MOCKED here (labelled mock): the real package is not
installed, to avoid a heavy install. The mock FunctionTool mirrors the
real shape used by axebg_tool.py: from_defaults(fn, name, description)
and call(**kwargs). HTTP is a mock transport, so no network and no
real key are used.
"""

import base64
import json
import os
import sys
import types
import unittest

# --- Mock llama_index.core.tools.FunctionTool ---
llama_index = types.ModuleType("llama_index")
core = types.ModuleType("llama_index.core")
tools_mod = types.ModuleType("llama_index.core.tools")


class _FunctionTool:
    def __init__(self, fn, name, description):
        self.fn = fn
        self.metadata = types.SimpleNamespace(name=name, description=description)

    @classmethod
    def from_defaults(cls, fn=None, name=None, description=None, **kwargs):
        return cls(fn, name or fn.__name__, description)

    def call(self, **kwargs):
        return self.fn(**kwargs)


tools_mod.FunctionTool = _FunctionTool
core.tools = tools_mod
llama_index.core = core
sys.modules["llama_index"] = llama_index
sys.modules["llama_index.core"] = core
sys.modules["llama_index.core.tools"] = tools_mod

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
            headers={"x-width": "800", "x-height": "600", "x-size": "preview"},
            body=body,
        )

    return AxeBGClient(api_key="axe_test_placeholder", transport=transport)


class TestLlamaIndexTool(unittest.TestCase):
    def test_tool_metadata(self):
        tool = axebg_tool.remove_background_tool
        self.assertEqual(tool.metadata.name, "remove_background")
        self.assertIn("0.25MP", tool.metadata.description)

    def test_request_shape_and_result(self):
        calls = []
        tool = axebg_tool.make_remove_background_tool(make_client(calls))
        result = tool.call(image_file_b64="QUJD", size="preview")
        self.assertEqual(len(calls), 1)
        call = calls[0]
        self.assertEqual(call["method"], "POST")
        self.assertEqual(call["url"], "https://axebg.com/v1/removebg")
        self.assertEqual(call["headers"]["X-Api-Key"], "axe_test_placeholder")
        self.assertEqual(call["content_type"], "application/json")
        payload = json.loads(call["body"])
        self.assertEqual(payload["image_file_b64"], "QUJD")
        self.assertEqual(payload["size"], "preview")
        self.assertNotIn("image_url", payload)
        self.assertEqual(result["height"], 600)
        self.assertEqual(base64.b64decode(result["result_b64"]), b"PNGDATA")

    def test_validation_and_error_mapping(self):
        calls = []
        tool = axebg_tool.make_remove_background_tool(make_client(calls))
        with self.assertRaises(ValueError):
            tool.call(format="tiff", image_url="https://example.com/a.jpg")
        self.assertEqual(calls, [])

        error_body = json.dumps(
            {"errors": [{"title": "Bad image", "code": "invalid_image"}]}
        ).encode()
        bad_tool = axebg_tool.make_remove_background_tool(
            make_client([], status=400, body=error_body)
        )
        with self.assertRaises(AxeBGError) as ctx:
            bad_tool.call(image_url="https://example.com/product.jpg")
        self.assertEqual(ctx.exception.status, 400)
        self.assertEqual(ctx.exception.code, "invalid_image")


if __name__ == "__main__":
    unittest.main(verbosity=2)
