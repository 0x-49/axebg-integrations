"""Tests for the Anthropic tool wrapper. Run: python3 test_axebg_tool.py

No framework mock is needed: the handler accepts plain dicts as well
as Anthropic SDK blocks, so the anthropic package is not installed.
HTTP is a mock transport, so no network and no real key are used.
"""

import base64
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from axebg_client import AxeBGClient, Response  # noqa: E402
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


class TestAnthropicTool(unittest.TestCase):
    def test_tool_definition_shape(self):
        definition = axebg_tool.TOOL_DEFINITION
        self.assertEqual(definition["name"], "remove_background")
        self.assertIn("0.25MP", definition["description"])
        schema = definition["input_schema"]
        self.assertEqual(schema["type"], "object")
        self.assertFalse(schema["additionalProperties"])
        self.assertIn("full", schema["properties"]["size"]["enum"])
        # tool.json must match the Python definition exactly.
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tool.json")
        with open(path) as fh:
            self.assertEqual(json.load(fh), definition)

    def test_request_shape_and_tool_result(self):
        calls = []
        block = {
            "type": "tool_use",
            "id": "toolu_test",
            "name": "remove_background",
            "input": {
                "image_url": "https://example.com/product.jpg",
                "size": "full",
                "bg_color": "FFFFFF",
            },
        }
        result = axebg_tool.handle_tool_use(block, client=make_client(calls))
        self.assertEqual(result["type"], "tool_result")
        self.assertEqual(result["tool_use_id"], "toolu_test")
        self.assertNotIn("is_error", result)
        content = json.loads(result["content"])
        self.assertEqual(content["width"], 800)
        self.assertEqual(base64.b64decode(content["result_b64"]), b"PNGDATA")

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

    def test_errors_become_is_error_results(self):
        calls = []
        # Unknown tool name.
        result = axebg_tool.handle_tool_use(
            {"id": "toolu_1", "name": "other_tool", "input": {}},
            client=make_client(calls),
        )
        self.assertTrue(result["is_error"])
        # Missing image source.
        result = axebg_tool.handle_tool_use(
            {"id": "toolu_2", "name": "remove_background", "input": {}},
            client=make_client(calls),
        )
        self.assertTrue(result["is_error"])
        self.assertEqual(calls, [])
        # API error response.
        error_body = json.dumps(
            {"errors": [{"title": "Bad key", "code": "invalid_api_key"}]}
        ).encode()
        result = axebg_tool.handle_tool_use(
            {
                "id": "toolu_3",
                "name": "remove_background",
                "input": {"image_url": "https://example.com/product.jpg"},
            },
            client=make_client([], status=401, body=error_body),
        )
        self.assertTrue(result["is_error"])
        self.assertIn("invalid_api_key", result["content"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
