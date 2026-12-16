#!/usr/bin/env python3
"""Repo checks: JSON/YAML parse, dash and secret scan, README per folder."""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP = {".git", "node_modules", "__pycache__"}
failures = []

for path in sorted(ROOT.rglob("*")):
    if any(part in SKIP for part in path.parts) or not path.is_file():
        continue
    text = path.read_text(errors="ignore")
    if "\u2014" in text or "\u2013" in text:
        failures.append(f"em/en dash: {path.relative_to(ROOT)}")
    if re.search(r"(sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})", text):
        failures.append(f"possible secret: {path.relative_to(ROOT)}")
    if path.suffix == ".json":
        try:
            json.loads(text)
        except Exception as exc:
            failures.append(f"bad JSON {path.relative_to(ROOT)}: {exc}")
    if path.suffix in (".yaml", ".yml"):
        try:
            import yaml

            yaml.safe_load(text)
        except ImportError:
            pass
        except Exception as exc:
            failures.append(f"bad YAML {path.relative_to(ROOT)}: {exc}")

for folder in sorted(p for p in ROOT.iterdir() if p.is_dir() and p.name not in SKIP and not p.name.startswith(".")):
    if folder.name in ("scripts",):
        continue
    if not (folder / "README.md").exists():
        failures.append(f"missing README: {folder.name}/")

if failures:
    print("\n".join(failures))
    sys.exit(1)
print("all checks passed")
