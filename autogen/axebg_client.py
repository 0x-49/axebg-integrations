"""Minimal AxeBG client shared by the agent framework examples.

Standard library only, so the examples add no dependency of their own.
The API key is read from the AXEBG_API_KEY environment variable. Never
hardcode a key. Get a key at https://axebg.com/api

API contract (see https://axebg.com/api):
  POST https://axebg.com/v1/removebg   header X-Api-Key: <key>
       exactly one of image_file (multipart), image_file_b64, image_url
       size=preview is 0.25MP; size=full is full resolution
       returns raw image bytes plus X-Width / X-Height / X-Size headers
  GET  https://axebg.com/v1/account    credit balance, same header
  GET  https://axebg.com/v1/health     no auth
  MCP  https://axebg.com/api/mcp       tools remove_background,
                                       get_credits, health
"""

from __future__ import annotations

import base64
import json
import mimetypes
import os
import urllib.error
import urllib.request
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, Optional

BASE_URL = "https://axebg.com"
SIZES = ("preview", "small", "regular", "medium", "hd", "full", "4k", "auto", "50MP")
FORMATS = ("png", "jpg", "webp", "auto")
TYPES = ("auto", "person", "product", "car")


class AxeBGError(RuntimeError):
    """Raised when AxeBG returns an error response."""

    def __init__(self, status: int, code: str, detail: str) -> None:
        super().__init__(f"AxeBG error {status} ({code}): {detail}")
        self.status = status
        self.code = code
        self.detail = detail


@dataclass
class Response:
    status: int
    headers: Dict[str, str] = field(default_factory=dict)
    body: bytes = b""


# A transport takes (method, url, headers, body, content_type) and
# returns a Response. Tests inject a mock transport; production code
# uses urllib below. This keeps every wrapper testable offline.
Transport = Callable[[str, str, Dict[str, str], Optional[bytes], Optional[str]], Response]


def urllib_transport(
    method: str,
    url: str,
    headers: Dict[str, str],
    body: Optional[bytes],
    content_type: Optional[str],
) -> Response:
    all_headers = dict(headers)
    if content_type:
        all_headers["Content-Type"] = content_type
    request = urllib.request.Request(url, data=body, headers=all_headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=120) as resp:
            return Response(
                status=resp.status,
                headers={k.lower(): v for k, v in resp.headers.items()},
                body=resp.read(),
            )
    except urllib.error.HTTPError as exc:
        return Response(
            status=exc.code,
            headers={k.lower(): v for k, v in exc.headers.items()} if exc.headers else {},
            body=exc.read(),
        )


class AxeBGClient:
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = BASE_URL,
        transport: Transport = urllib_transport,
    ) -> None:
        self.api_key = api_key if api_key is not None else os.environ.get("AXEBG_API_KEY", "")
        self.base_url = base_url.rstrip("/")
        self.transport = transport

    def _auth_headers(self) -> Dict[str, str]:
        if not self.api_key:
            raise AxeBGError(
                401,
                "missing_api_key",
                "Set the AXEBG_API_KEY environment variable. "
                "Get a key at https://axebg.com/api",
            )
        return {"X-Api-Key": self.api_key}

    @staticmethod
    def _raise_for_error(resp: Response) -> None:
        if resp.status < 400:
            return
        code, detail = "http_error", resp.body[:300].decode("utf-8", "replace")
        try:
            errors = json.loads(resp.body).get("errors") or []
            if errors:
                code = errors[0].get("code", code)
                detail = errors[0].get("detail") or errors[0].get("title") or detail
        except (ValueError, AttributeError):
            pass
        raise AxeBGError(resp.status, code, detail)

    def health(self) -> Dict[str, Any]:
        resp = self.transport("GET", f"{self.base_url}/v1/health", {}, None, None)
        self._raise_for_error(resp)
        return json.loads(resp.body or b"{}")

    def get_account(self) -> Dict[str, Any]:
        resp = self.transport(
            "GET", f"{self.base_url}/v1/account", self._auth_headers(), None, None
        )
        self._raise_for_error(resp)
        return json.loads(resp.body or b"{}")

    def remove_background(
        self,
        image_url: Optional[str] = None,
        image_file_b64: Optional[str] = None,
        image_path: Optional[str] = None,
        size: str = "preview",
        format: str = "png",
        bg_color: Optional[str] = None,
        type: str = "auto",
        output_path: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Remove an image background and return a JSON-safe result dict.

        Exactly one of image_url, image_file_b64, image_path is required.
        size="preview" (the default) returns a 0.25MP image; use
        size="full" for full resolution. If output_path is given the
        cutout bytes are written there and the path is returned;
        otherwise the cutout is returned as result_b64. Prefer
        output_path for large images so base64 does not flood the
        agent context.
        """
        sources = [s for s in (image_url, image_file_b64, image_path) if s]
        if len(sources) != 1:
            raise ValueError(
                "Provide exactly one of image_url, image_file_b64, image_path."
            )
        if size not in SIZES:
            raise ValueError(f"size must be one of {', '.join(SIZES)}; got {size!r}")
        if format not in FORMATS:
            raise ValueError(f"format must be one of {', '.join(FORMATS)}; got {format!r}")
        if type not in TYPES:
            raise ValueError(f"type must be one of {', '.join(TYPES)}; got {type!r}")

        fields: Dict[str, str] = {"size": size, "format": format, "type": type}
        if bg_color:
            fields["bg_color"] = bg_color

        if image_path:
            body, content_type = _multipart_body(Path(image_path), fields)
        else:
            payload: Dict[str, str] = dict(fields)
            if image_url:
                payload["image_url"] = image_url
            else:
                payload["image_file_b64"] = image_file_b64 or ""
            body = json.dumps(payload).encode("utf-8")
            content_type = "application/json"

        resp = self.transport(
            "POST",
            f"{self.base_url}/v1/removebg",
            self._auth_headers(),
            body,
            content_type,
        )
        self._raise_for_error(resp)

        result: Dict[str, Any] = {
            "size": resp.headers.get("x-size", size),
            "format": format,
            "width": _int_or_none(resp.headers.get("x-width")),
            "height": _int_or_none(resp.headers.get("x-height")),
            "job_id": resp.headers.get("x-job-id"),
            "result_url": resp.headers.get("x-result-url"),
        }
        if output_path:
            Path(output_path).write_bytes(resp.body)
            result["output_path"] = output_path
            result["bytes"] = len(resp.body)
        else:
            result["result_b64"] = base64.b64encode(resp.body).decode("ascii")
        return result


def _int_or_none(value: Optional[str]) -> Optional[int]:
    try:
        return int(value) if value is not None else None
    except ValueError:
        return None


def _multipart_body(path: Path, fields: Dict[str, str]) -> tuple[bytes, str]:
    boundary = f"axebg-{uuid.uuid4().hex}"
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    chunks: list[bytes] = []
    for name, value in fields.items():
        chunks.append(
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{name}"\r\n\r\n'
            f"{value}\r\n".encode("utf-8")
        )
    chunks.append(
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="image_file"; '
        f'filename="{path.name}"\r\n'
        f"Content-Type: {mime}\r\n\r\n".encode("utf-8")
    )
    chunks.append(path.read_bytes())
    chunks.append(f"\r\n--{boundary}--\r\n".encode("utf-8"))
    return b"".join(chunks), f"multipart/form-data; boundary={boundary}"
