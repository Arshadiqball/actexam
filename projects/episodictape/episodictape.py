"""episodictape — the tool-call tape is canonical."""
from __future__ import annotations


def record(tape: list[dict], tool: str, args: dict, result: str) -> dict:
    if not tool.strip() or not result.strip():
        raise ValueError("tool and result required")
    event = {"tool": tool.strip(), "args": dict(args), "result": result.strip()}
    tape.append(event)
    return event


def summarize(tape: list[dict]) -> dict:
    return {"view": True, "count": len(tape), "tools": [event["tool"] for event in tape]}


def answer(tape: list[dict], tool: str) -> list[dict]:
    return [event for event in tape if event["tool"] == tool]
