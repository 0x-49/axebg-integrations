#!/usr/bin/env python3
"""Mocked transport test for bin/axebg.py. No network, no key, no charge."""
import email.message
import io
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "bin"))
os.environ["AXEBG_API_KEY"] = "placeholder-for-mock-test"
import axebg  # noqa: E402

PNG_BYTES = b"\x89PNG\r\n\x1a\nmock-cutout"


class FakeResponse(io.BytesIO):
    def __init__(self):
        super().__init__(PNG_BYTES)
        self.headers = email.message.Message()
        self.headers["X-Width"] = "500"
        self.headers["X-Height"] = "500"
        self.headers["X-Credits-Charged"] = "0"
        self.headers["X-Free-Call"] = "true"
        self.headers["X-Job-Id"] = "mock-job"

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


class FakeOpener:
    def __init__(self):
        self.request = None

    def open(self, request, timeout=None):
        self.request = request
        return FakeResponse()


def main():
    opener = FakeOpener()
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "cutout.png")
        result = axebg.removebg(
            image_url="https://example.com/product.jpg",
            size="preview",
            bg_color="FFFFFF",
            out=out,
            opener=opener,
        )
        saved = open(out, "rb").read()
    assert saved == PNG_BYTES, "saved bytes differ"
    assert result["width"] == "500" and result["job_id"] == "mock-job", result
    request = opener.request
    assert request.full_url == "https://axebg.com/v1/removebg", request.full_url
    assert request.get_method() == "POST"
    assert request.get_header("X-api-key") == "placeholder-for-mock-test"
    body = request.data.decode("utf-8", "replace")
    for field in ("image_url", "https://example.com/product.jpg", "preview", "FFFFFF"):
        assert field in body, "missing %s in multipart body" % field
    print("mocked removebg test passed:", result)


if __name__ == "__main__":
    main()
