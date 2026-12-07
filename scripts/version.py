"""Check or set the version of Gustl in every file that carries it.

    python3 scripts/version.py check           # all files agree
    python3 scripts/version.py check v0.3.0    # ... and match this release tag
    python3 scripts/version.py set 0.3.0       # write the version everywhere
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEMVER = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.]+)?$")

# File and a pattern whose first group is the text before the version.
LOCATIONS: list[tuple[str, re.Pattern[str]]] = [
    ("custom_components/gustl/manifest.json", re.compile(r'("version": ")[^"]+')),
    ("pyproject.toml", re.compile(r'(?m)(^version = ")[^"]+')),
    ("uv.lock", re.compile(r'(name = "gustl"\nversion = ")[^"]+')),
    ("frontend/package.json", re.compile(r'(?m)(^  "version": ")[^"]+')),
    (
        "frontend/package-lock.json",
        re.compile(r'("name": "gustl-frontend",\n\s*"version": ")[^"]+'),
    ),
    (
        "frontend/package-lock.json",
        re.compile(r'("": \{\n\s*"name": "gustl-frontend",\n\s*"version": ")[^"]+'),
    ),
]


def _versions() -> dict[str, str]:
    found: dict[str, str] = {}
    for index, (name, pattern) in enumerate(LOCATIONS):
        text = (ROOT / name).read_text(encoding="utf-8")
        match = pattern.search(text)
        if match is None:
            sys.exit(f"{name}: version not found")
        found[f"{name}#{index}"] = text[match.end(1) : match.end()]
    return found


def check(tag: str | None) -> None:
    """Exit with an error unless all versions (and the tag) agree."""
    found = _versions()
    versions = set(found.values())
    if len(versions) != 1:
        lines = "\n".join(f"  {k}: {v}" for k, v in found.items())
        sys.exit(f"Versions differ:\n{lines}")
    version = versions.pop()
    if not SEMVER.match(version):
        sys.exit(f"{version} is not a version like 1.2.3")
    if tag is not None and tag.removeprefix("v") != version:
        sys.exit(f"Tag {tag} does not match version {version}")
    print(version)


def set_version(version: str) -> None:
    """Write ``version`` into every file."""
    version = version.removeprefix("v")
    if not SEMVER.match(version):
        sys.exit(f"{version} is not a version like 1.2.3")
    for name, pattern in LOCATIONS:
        path = ROOT / name
        text = path.read_text(encoding="utf-8")
        path.write_text(pattern.sub(rf"\g<1>{version}", text, count=1), "utf-8")
    check(version)


if __name__ == "__main__":
    match sys.argv[1:]:
        case ["check"]:
            check(None)
        case ["check", tag]:
            check(tag)
        case ["set", version]:
            set_version(version)
        case _:
            sys.exit(__doc__)
