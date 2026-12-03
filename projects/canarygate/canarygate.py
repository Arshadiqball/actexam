"""canarygate — a failed canary blocks the release tag."""
from __future__ import annotations


def tag_release(name: str, canary_ok: bool) -> dict:
    if not name.strip():
        raise ValueError("tag name required")
    if any(char.isspace() for char in name):
        raise ValueError("tag name cannot contain spaces")
    if not canary_ok:
        raise RuntimeError("canary failed")
    return {"tag": name, "released": True}
