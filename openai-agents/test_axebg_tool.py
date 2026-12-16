"""Tests for the OpenAI Agents SDK wrapper. Run: python3 test_axebg_tool.py

The agents module is MOCKED here (labelled mock): the real
openai-agents package is not installed, to avoid a heavy install. The
mock function_tool decorator records the function name and exposes
.call(**kwargs) for the test only; in the real SDK the Runner invokes
the tool. HTTP is a mock transport, so no network and no real key are
used.
"""

import base64
import json
import os
import sys
import types
import unittest

# --- Mock agents.function_tool ---
agents = types.ModuleType("agents")


class _FakeFunctionTool:
    def __init__(self, fn, name):
        self.fn = fn
        self.name = name

    def call(self, **kwargs):  # test-only direct invocation
        return self.fn(**kwargs)


def _function_tool(func=None, name_override=None, **kwargs):
    if func is not None:  # bare @function_tool
        return _FakeFunctionTool(func, name_override or func.__name__)

    def decorator(fn):
        return _FakeFunctionTool(fn, name_override or fn.__name__)

    return decorator


agents.function_tool = _function_tool
sys.modules["agents"] = agents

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
            headers={"x-width": "800", "x-height": "600", "x-size": "full"},
            body=body,
        )

    return AxeBGClient(api_key="axe_test_placeholder", transport=transport)


class TestOpenAIAgentsTool(unittest.TestCase):
    def test_tool_metadata(self):
        self.assertEqual(axebg_tool.remove_background.name, "remove_background")
        self.assertIn("0.25MP", axebg_tool.remove_background.fn.__doc__)

    def test_request_shape_and_result(self):
        calls = []
        tool = axebg_tool.make_remove_background_tool(make_client(calls))
        self.assertEqual(tool.name, "remove_background")
        result = tool.call(
            image_url="https://example.com/product.jpg",
            size="full",
            type="product",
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
        self.assertEqual(payload["type"], "product")
        self.assertEqual(result["width"], 800)
        self.assertEqual(base64.b64decode(result["result_b64"]), b"PNGDATA")

    def test_validation_and_error_mapping(self):
        calls = []
        tool = axebg_tool.make_remove_background_tool(make_client(calls))
        with self.assertRaises(ValueError):
            tool.call(type="landscape", image_url="https://example.com/a.jpg")
        self.assertEqual(calls, [])

        error_body = json.dumps(
            {"errors": [{"title": "Bad key", "code": "invalid_api_key"}]}
        ).encode()
        bad_tool = axebg_tool.make_remove_background_tool(
            make_client([], status=401, body=error_body)
        )
        with self.assertRaises(AxeBGError) as ctx:
            bad_tool.call(image_url="https://example.com/product.jpg")
        self.assertEqual(ctx.exception.status, 401)
        self.assertEqual(ctx.exception.code, "invalid_api_key")


if __name__ == "__main__":
    unittest.main(verbosity=2)
