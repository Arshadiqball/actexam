"""secretcanary — do not write a trace that matches a secret marker."""
from __future__ import annotations

from pathlib import Path

MARKERS = ("AKIA", "BEGIN PRIVATE KEY", "sk-")


def scan(text: str) -> list[str]:
    return [marker for marker in MARKERS if marker in text]


def write_trace(path: Path, text: str) -> Path:
    hits = scan(text)
    if hits:
        raise RuntimeError("secret canary: " + ", ".join(hits))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path
