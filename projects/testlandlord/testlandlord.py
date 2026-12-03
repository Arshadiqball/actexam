"""testlandlord — an agent may not edit tests to go green."""
from __future__ import annotations

from pathlib import PurePosixPath


def _norm(path: str) -> str:
    text = path.replace("\\", "/")
    if not text.strip() or text.startswith("/"):
        raise ValueError("relative path inside the repo required")
    if ".." in PurePosixPath(text).parts:
        raise ValueError("relative path inside the repo required")
    if text.startswith("./"):
        text = text[2:]
    return text


def write_file(path: str, content: str, test_roots: list[str]) -> str:
    name = _norm(path)
    roots = [_norm(root) for root in test_roots]
    if any(name == root or name.startswith(root.rstrip("/") + "/") for root in roots):
        raise PermissionError(f"tests are read-only: {name}")
    if not str(content):
        raise ValueError("content required")
    return content
