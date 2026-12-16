#!/usr/bin/env python3
"""AxeBG CLI, Python edition. Standard library only.

Same commands as the Node CLI:
  python3 axebg_cli.py remove input.jpg -o out.png [--size full]
  python3 axebg_cli.py remove --url https://example.com/photo.jpg -o out.png
  python3 axebg_cli.py account
  python3 axebg_cli.py health

Key from the AXEBG_API_KEY environment variable only.
"""
import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "python-sdk"))
try:
    from axebg import AxeBG, AxeBGError
except ImportError:  # standalone copy without the sibling SDK
    sys.exit("axebg_cli.py needs the sibling python-sdk/ folder (or pip install it).")


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="axebg",
        description="Remove image backgrounds. Download 3 full-resolution images "
                    "a day. No account, no watermark, no card.")
    sub = parser.add_subparsers(dest="command")
    remove = sub.add_parser("remove", help="Remove the background of an image")
    remove.add_argument("input", nargs="?", help="Input image file")
    remove.add_argument("-o", "--output", help="Output file (default: <input>-cutout.png)")
    remove.add_argument("--url", help="Source image URL instead of a local file")
    remove.add_argument("--size", default=None,
                        choices=["preview", "small", "regular", "medium", "hd",
                                 "full", "4k", "auto", "50MP"])
    remove.add_argument("--bg-color", dest="bg_color", default=None,
                        help="Background colour hex, e.g. FFFFFF")
    remove.add_argument("--format", default=None, choices=["png", "jpg", "webp", "auto"])
    remove.add_argument("--type", default=None,
                        choices=["auto", "person", "product", "car"])
    sub.add_parser("account", help="Credit balance and free calls remaining")
    sub.add_parser("health", help="Service status (no key needed)")
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 0

    client = AxeBG(base_url=os.environ.get("AXEBG_BASE_URL", "https://axebg.com"))
    try:
        if args.command == "health":
            print(json.dumps(client.health(), indent=2))
        elif args.command == "account":
            print(json.dumps(client.account(), indent=2))
        else:
            if not args.input and not args.url:
                parser.error("give an input file or --url")
            result = client.remove_background(
                args.input, image_url=args.url, size=args.size,
                bg_color=args.bg_color, format=args.format, type=args.type)
            output = args.output or (
                str(Path(args.input).with_suffix("")) + "-cutout.png"
                if args.input else "cutout.png")
            result.save(output)
            print("Wrote %s, credits charged: %s" % (output, result.credits_charged))
    except AxeBGError as exc:
        print("axebg: %s" % exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
