import io
import json
import os
import sys
import unittest
from email.message import Message
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from axebg import AxeBG, AxeBGError  # noqa: E402


class FakeResponse:
    def __init__(self, status, body, headers=None):
        self.status = status
        self._body = body
        self.headers = Message()
        for key, value in (headers or {}).items():
            self.headers[key] = value

    def read(self):
        return self._body


def recording_transport(response, calls):
    def transport(request, timeout):
        calls.append(request)
        return response
    return transport


class TestClient(unittest.TestCase):
    def make(self, response, calls):
        return AxeBG(api_key="axe_test_fake", transport=recording_transport(response, calls))

    def test_remove_from_bytes_multipart(self):
        calls = []
        client = self.make(FakeResponse(200, b"PNGDATA", {"X-Credits-Charged": "0",
                                                           "X-Width": "800"}), calls)
        result = client.remove_background(b"\xff\xd8jpeg", size="full", bg_color="FFFFFF")
        self.assertEqual(result.image, b"PNGDATA")
        self.assertEqual(result.credits_charged, "0")
        self.assertEqual(result.width, "800")
        request = calls[0]
        self.assertEqual(request.full_url, "https://axebg.com/v1/removebg")
        self.assertEqual(request.get_header("X-api-key"), "axe_test_fake")
        self.assertIn(b'name="image_file"', request.data)
        self.assertIn(b'name="size"\r\n\r\nfull', request.data)
        self.assertIn(b"\xff\xd8jpeg", request.data)

    def test_remove_from_url_json(self):
        calls = []
        client = self.make(FakeResponse(200, b"PNG"), calls)
        client.remove_background(image_url="https://example.com/a.jpg", size="preview",
                                 format="webp")
        payload = json.loads(calls[0].data.decode())
        self.assertEqual(payload, {"size": "preview", "format": "webp",
                                   "image_url": "https://example.com/a.jpg"})

    def test_remove_from_b64(self):
        calls = []
        client = self.make(FakeResponse(200, b"PNG"), calls)
        client.remove_background(image_file_b64="aGVsbG8=")
        self.assertEqual(json.loads(calls[0].data)["image_file_b64"], "aGVsbG8=")

    def test_exactly_one_source(self):
        client = AxeBG(api_key="axe_test_fake", transport=lambda r, t: None)
        with self.assertRaises(ValueError):
            client.remove_background()
        with self.assertRaises(ValueError):
            client.remove_background(b"x", image_url="https://example.com/a.jpg")

    def test_account_and_health(self):
        calls = []
        client = self.make(FakeResponse(200, b'{"ok": true}'), calls)
        self.assertEqual(client.health(), {"ok": True})
        self.assertIsNone(calls[0].get_header("X-api-key"))
        calls.clear()
        client2 = self.make(FakeResponse(200, b'{"data": {"attributes": {}}}'), calls)
        self.assertIn("data", client2.account())
        self.assertEqual(calls[0].get_header("X-api-key"), "axe_test_fake")

    def test_error_shape(self):
        body = json.dumps({"errors": [{"title": "Invalid API key",
                                        "code": "invalid_api_key",
                                        "detail": "Check the key."}]}).encode()
        client = self.make(FakeResponse(401, body), [])
        with self.assertRaises(AxeBGError) as ctx:
            client.account()
        self.assertEqual(ctx.exception.status, 401)
        self.assertEqual(ctx.exception.code, "invalid_api_key")

    def test_key_from_env_and_missing_key(self):
        os.environ["AXEBG_API_KEY"] = "axe_test_from_env"
        try:
            self.assertEqual(AxeBG().api_key, "axe_test_from_env")
        finally:
            del os.environ["AXEBG_API_KEY"]
        with self.assertRaises(AxeBGError):
            AxeBG(api_key=None, transport=lambda r, t: None).account()

    def test_live_health(self):
        # Hits the real API. No auth, no charge.
        self.assertEqual(AxeBG(api_key="unused").health().get("ok"), True)


if __name__ == "__main__":
    unittest.main()
