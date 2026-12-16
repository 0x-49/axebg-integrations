"""Tests for the AutoGen / AG2 wrapper. Run: python3 test_axebg_tool.py

The AG2 autogen module is MOCKED here (labelled mock): the real package
is not installed, to avoid a heavy install. The mock register_function
captures its arguments so the registration shape can be asserted. HTTP
is a mock transport, so no network and no real key are used.
"""

import base64
import json
import os
import sys
import types
import unittest

# --- Mock autogen.register_function ---
autogen = types.ModuleType("autogen")
registrations = []


def _register_function(func, caller, executor, name, description):
    registrations.append(
        {
            "func": func,
            "caller": caller,
            "executor": executor,
            "name": name,
            "description": description,
        }
    )


autogen.register_function = _register_function
sys.modules["autogen"] = autogen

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


class TestAutoGenTool(unittest.TestCase):
    def test_registration_shape(self):
        registrations.clear()
        caller, executor = object(), object()
        axebg_tool.register_remove_background(
            caller=caller, executor=executor, client=make_client([])
        )
        self.assertEqual(len(registrations), 1)
        reg = registrations[0]
        self.assertIs(reg["caller"], caller)
        self.assertIs(reg["executor"], executor)
        self.assertEqual(reg["name"], "remove_background")
        self.assertIn("0.25MP", reg["description"])
        self.assertTrue(callable(reg["func"]))

    def test_request_shape_and_result(self):
        calls = []
        func = axebg_tool.make_remove_background(make_client(calls))
        result = func(
            image_url="https://example.com/product.jpg",
            size="full",
            bg_color="FFFFFF",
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
        self.assertEqual(result["width"], 800)
        self.assertEqual(base64.b64decode(result["result_b64"]), b"PNGDATA")

    def test_validation_and_error_mapping(self):
        calls = []
        func = axebg_tool.make_remove_background(make_client(calls))
        with self.assertRaises(ValueError):
            func()
        self.assertEqual(calls, [])

        error_body = json.dumps(
            {"errors": [{"title": "No credits", "code": "insufficient_credits"}]}
        ).encode()
        bad_func = axebg_tool.make_remove_background(
            make_client([], status=402, body=error_body)
        )
        with self.assertRaises(AxeBGError) as ctx:
            bad_func(image_url="https://example.com/product.jpg")
        self.assertEqual(ctx.exception.status, 402)
        self.assertEqual(ctx.exception.code, "insufficient_credits")


if __name__ == "__main__":
    unittest.main(verbosity=2)
