"""Thin typed AxeBG client. Standard library only, zero dependencies."""
from __future__ import annotations

import json
import mimetypes
import os
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import IO, Any, Callable, Literal, Mapping, Optional, Union
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

Size = Literal["preview", "small", "regular", "medium", "hd", "full", "4k", "auto", "50MP"]
Format = Literal["png", "jpg", "webp", "auto"]
ImageType = Literal["auto", "person", "product", "car"]

DEFAULT_BASE_URL = "https://axebg.com"


class AxeBGError(Exception):
    """Raised for any non-2xx API response or transport failure."""

    def __init__(self, message: str, *, status: Optional[int] = None,
                 code: Optional[str] = None, detail: Optional[str] = None) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.detail = detail


@dataclass
class RemoveResult:
    image: bytes
    headers: Mapping[str, str] = field(default_factory=dict)

    @property
    def credits_charged(self) -> Optional[str]:
        return _header(self.headers, "X-Credits-Charged")

    @property
    def free_call(self) -> Optional[str]:
        return _header(self.headers, "X-Free-Call")

    @property
    def width(self) -> Optional[str]:
        return _header(self.headers, "X-Width")

    @property
    def height(self) -> Optional[str]:
        return _header(self.headers, "X-Height")

    def save(self, path: Union[str, Path]) -> Path:
        target = Path(path)
        target.write_bytes(self.image)
        return target


def _header(headers: Mapping[str, str], name: str) -> Optional[str]:
    for key, value in headers.items():
        if key.lower() == name.lower():
            return value
    return None


# Transport: callable(Request, timeout) -> response with .read(), .headers, .status
Transport = Callable[[Request, float], Any]


class AxeBG:
    """Client for the AxeBG background removal API.

    The API key is read from the AXEBG_API_KEY environment variable unless
    passed explicitly. Use an axe_test_ key while developing: it always
    returns a watermarked preview and is never charged.
    """

    def __init__(self, api_key: Optional[str] = None,
                 base_url: str = DEFAULT_BASE_URL,
                 timeout: float = 60.0,
                 transport: Optional[Transport] = None) -> None:
        self.api_key = api_key if api_key is not None else os.environ.get("AXEBG_API_KEY")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._transport = transport or (lambda req, timeout: urlopen(req, timeout=timeout))

    def health(self) -> dict:
        """GET /v1/health. No auth needed."""
        return self._get_json("/v1/health", auth=False)

    def account(self) -> dict:
        """GET /v1/account. Credit balance and free calls remaining."""
        return self._get_json("/v1/account", auth=True)

    def remove_background(
        self,
        image_file: Union[str, Path, bytes, IO[bytes], None] = None,
        *,
        image_url: Optional[str] = None,
        image_file_b64: Optional[str] = None,
        size: Optional[Size] = None,
        bg_color: Optional[str] = None,
        format: Optional[Format] = None,
        type: Optional[ImageType] = None,
    ) -> RemoveResult:
        """POST /v1/removebg with exactly one image source.

        image_file: a path, raw bytes, or a binary file object.
        Returns the cutout image bytes plus response headers
        (X-Credits-Charged, X-Width, X-Height, and friends).
        """
        sources = [s for s in (image_file, image_url, image_file_b64) if s is not None]
        if len(sources) != 1:
            raise ValueError("Pass exactly one of image_file, image_url, image_file_b64.")
        params = {k: v for k, v in
                  (("size", size), ("bg_color", bg_color), ("format", format), ("type", type))
                  if v is not None}
        if image_file is not None:
            filename, data = self._read_file(image_file)
            body, content_type = _multipart(params, filename, data)
        else:
            payload = dict(params)
            if image_url is not None:
                payload["image_url"] = image_url
            else:
                payload["image_file_b64"] = image_file_b64
            body = json.dumps(payload).encode("utf-8")
            content_type = "application/json"
        status, headers, raw = self._request("POST", "/v1/removebg", body, content_type)
        if status >= 400:
            raise _error_from(status, raw)
        return RemoveResult(image=raw, headers=headers)

    # -- internals ---------------------------------------------------------

    @staticmethod
    def _read_file(image_file: Union[str, Path, bytes, IO[bytes]]) -> tuple:
        if isinstance(image_file, (str, Path)):
            path = Path(image_file)
            return path.name, path.read_bytes()
        if isinstance(image_file, (bytes, bytearray)):
            return "image", bytes(image_file)
        name = getattr(image_file, "name", "image")
        return Path(str(name)).name, image_file.read()

    def _get_json(self, path: str, *, auth: bool) -> dict:
        status, _headers, raw = self._request("GET", path, None, None, auth=auth)
        if status >= 400:
            raise _error_from(status, raw)
        return json.loads(raw.decode("utf-8"))

    def _request(self, method: str, path: str, body: Optional[bytes],
                 content_type: Optional[str], auth: bool = True) -> tuple:
        headers = {"User-Agent": "axebg-python-sdk/0.1.0"}
        if auth:
            if not self.api_key:
                raise AxeBGError("No API key. Set the AXEBG_API_KEY environment variable.")
            headers["X-Api-Key"] = self.api_key
        if content_type:
            headers["Content-Type"] = content_type
        request = Request(self.base_url + path, data=body, headers=headers, method=method)
        try:
            response = self._transport(request, self.timeout)
            return response.status, dict(response.headers.items()), response.read()
        except HTTPError as exc:
            return exc.code, dict(exc.headers.items()) if exc.headers else {}, exc.read()
        except URLError as exc:
            raise AxeBGError("Network error contacting AxeBG: %s" % exc.reason) from exc


def _multipart(params: Mapping[str, str], filename: str, data: bytes) -> tuple:
    boundary = "axebg-" + uuid.uuid4().hex
    mime = mimetypes.guess_type(filename)[0] or "application/octet-stream"
    chunks = []
    for key, value in params.items():
        chunks.append(("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n"
                       % (boundary, key, value)).encode("utf-8"))
    chunks.append(("--%s\r\nContent-Disposition: form-data; name=\"image_file\"; "
                   "filename=\"%s\"\r\nContent-Type: %s\r\n\r\n"
                   % (boundary, filename, mime)).encode("utf-8"))
    chunks.append(data)
    chunks.append(("\r\n--%s--\r\n" % boundary).encode("utf-8"))
    return b"".join(chunks), "multipart/form-data; boundary=" + boundary


def _error_from(status: int, raw: bytes) -> AxeBGError:
    code = detail = None
    title = "AxeBG request failed with HTTP %d" % status
    try:
        errors = json.loads(raw.decode("utf-8")).get("errors") or []
        if errors:
            title = errors[0].get("title") or title
            code = errors[0].get("code")
            detail = errors[0].get("detail")
    except (ValueError, UnicodeDecodeError, AttributeError):
        pass
    return AxeBGError(title, status=status, code=code, detail=detail)
