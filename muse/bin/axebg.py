#!/usr/bin/env python3
"""AxeBG helper for Muse. Python standard library only.

Commands:
  health                       GET /v1/health (no key needed)
  account                      GET /v1/account
  removebg --image-url URL     POST /v1/removebg, save the cutout
  removebg --image-file PATH   POST /v1/removebg as multipart upload

Key handling, in order:
  1. Muse registered connection custom.axebg, through the surrogate
     helper in /opt/muse/skills/custom-connector-setup/bin. This is the
     normal route inside Muse. No key is stored in any file.
  2. AXEBG_API_KEY environment variable, for use outside Muse.

Get a key at https://axebg.com (account page).
Download 3 full-resolution images a day. No account, no watermark, no card.
"""
import argparse
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
import uuid

BASE = "https://axebg.com"
CONNECTOR_ID = "custom.axebg"
API_HOSTS = ["axebg.com"]


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise RuntimeError("redirect refused, verify the endpoint")


def _attach_key(request):
    """Attach the AxeBG key. Returns the route used, never the key."""
    try:
        sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
        from dynamic_credentials import add_surrogate_to_request

        add_surrogate_to_request(request, CONNECTOR_ID, allowed_hosts=API_HOSTS)
        return "registered connection " + CONNECTOR_ID
    except Exception:
        key = os.environ.get("AXEBG_API_KEY", "").strip()
        if key:
            request.add_header("X-Api-Key", key)
            return "AXEBG_API_KEY environment variable"
        return None


def _open(request, opener=None, timeout=120):
    if opener is None:
        opener = urllib.request.build_opener(NoRedirect())
    return opener.open(request, timeout=timeout)


def _read_error(exc):
    try:
        body = exc.read().decode("utf-8", "replace")
        errors = json.loads(body).get("errors", [])
        if errors:
            return "%s %s: %s" % (exc.code, errors[0].get("code", ""), errors[0].get("title", body))
    except Exception:
        pass
    return "HTTP %s" % exc.code


def health(opener=None):
    request = urllib.request.Request(BASE + "/v1/health")
    with _open(request, opener, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def account(opener=None):
    request = urllib.request.Request(BASE + "/v1/account")
    route = _attach_key(request)
    if route is None:
        raise SystemExit("No AxeBG key. Connect custom.axebg in Muse, or set AXEBG_API_KEY. Get a key at https://axebg.com")
    with _open(request, opener, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def _multipart(fields, file_field=None, file_path=None):
    boundary = "axebg-" + uuid.uuid4().hex
    chunks = []
    for name, value in fields.items():
        if value is None:
            continue
        chunks.append(("--" + boundary + "\r\n").encode())
        chunks.append(('Content-Disposition: form-data; name="%s"\r\n\r\n' % name).encode())
        chunks.append(str(value).encode() + b"\r\n")
    if file_field and file_path:
        filename = os.path.basename(file_path)
        ctype = mimetypes.guess_type(filename)[0] or "application/octet-stream"
        chunks.append(("--" + boundary + "\r\n").encode())
        chunks.append(
            ('Content-Disposition: form-data; name="%s"; filename="%s"\r\n' % (file_field, filename)).encode()
        )
        chunks.append(("Content-Type: %s\r\n\r\n" % ctype).encode())
        with open(file_path, "rb") as handle:
            chunks.append(handle.read())
        chunks.append(b"\r\n")
    chunks.append(("--" + boundary + "--\r\n").encode())
    return b"".join(chunks), "multipart/form-data; boundary=" + boundary


def removebg(image_url=None, image_file=None, size="preview", fmt="png",
             bg_color=None, subject_type="auto", out="cutout.png", opener=None):
    fields = {"size": size, "format": fmt, "bg_color": bg_color, "type": subject_type}
    if image_url:
        fields["image_url"] = image_url
        body, ctype = _multipart(fields)
    elif image_file:
        body, ctype = _multipart(fields, file_field="image_file", file_path=image_file)
    else:
        raise SystemExit("Give exactly one of --image-url or --image-file.")
    request = urllib.request.Request(BASE + "/v1/removebg", data=body, method="POST")
    request.add_header("Content-Type", ctype)
    route = _attach_key(request)
    if route is None:
        raise SystemExit("No AxeBG key. Connect custom.axebg in Muse, or set AXEBG_API_KEY. Get a key at https://axebg.com")
    try:
        with _open(request, opener) as response:
            data = response.read()
            headers = response.headers
    except urllib.error.HTTPError as exc:
        raise SystemExit("AxeBG error: " + _read_error(exc))
    with open(out, "wb") as handle:
        handle.write(data)
    return {
        "saved": out,
        "bytes": len(data),
        "width": headers.get("X-Width"),
        "height": headers.get("X-Height"),
        "credits_charged": headers.get("X-Credits-Charged"),
        "free_call": headers.get("X-Free-Call"),
        "job_id": headers.get("X-Job-Id"),
        "auth_route": route,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="AxeBG background removal helper")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("health")
    sub.add_parser("account")
    cut = sub.add_parser("removebg")
    cut.add_argument("--image-url")
    cut.add_argument("--image-file")
    cut.add_argument("--size", default="preview",
                     choices=["preview", "small", "regular", "medium", "hd", "full", "4k", "auto", "50MP"])
    cut.add_argument("--format", default="png", choices=["png", "jpg", "webp", "auto"])
    cut.add_argument("--bg-color", help="Hex such as FFFFFF, or a colour name. Omit for transparent.")
    cut.add_argument("--type", default="auto", choices=["auto", "person", "product", "car"])
    cut.add_argument("--out", default="cutout.png")
    args = parser.parse_args(argv)
    if args.command == "health":
        result = health()
    elif args.command == "account":
        result = account()
    else:
        result = removebg(image_url=args.image_url, image_file=args.image_file,
                          size=args.size, fmt=args.format, bg_color=args.bg_color,
                          subject_type=args.type, out=args.out)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
