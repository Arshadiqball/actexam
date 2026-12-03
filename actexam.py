"""Actexam closes an agent job only when the exam's tool was called."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for _name in (
    "loopbook",
    "episodictape",
    "hopreceipt",
    "proofgate",
    "secretcanary",
    "testlandlord",
    "canarygate",
):
    sys.path.insert(0, str(ROOT / "projects" / _name))

import canarygate
import episodictape
import hopreceipt
import loopbook
import proofgate
import secretcanary
import testlandlord


class ActError(RuntimeError):
    def __init__(self, misses: list[dict]) -> None:
        self.misses = misses
        names = ", ".join(item["task"] for item in misses)
        super().__init__("act exam miss: " + names)


def start(book: loopbook.LoopBook, job_id: str, intent: str, tags: list[str]) -> dict:
    book.open_job(job_id, intent, tags)
    book.advance(job_id)
    book.advance(job_id)
    job = book.jobs[job_id]
    if job["state"] != "act":
        raise RuntimeError("job did not reach act")
    return job


def note_act(tape: list[dict], task: str, tool: str, result: str, args: dict | None = None) -> dict:
    label = str(task).strip()
    if not label:
        raise ValueError("task required")
    payload = dict(args or {})
    payload["task"] = label
    return episodictape.record(tape, tool, payload, result)


def check_exam(tape: list[dict], exam: list[dict]) -> None:
    if not exam:
        raise ValueError("exam required")
    misses = []
    for item in exam:
        task = str(item.get("task", "")).strip()
        tool = str(item.get("tool", "")).strip()
        if not task or not tool:
            raise ValueError("exam task and tool required")
        calls = [event for event in tape if event["args"].get("task") == task]
        called = calls[-1]["tool"] if calls else ""
        if called != tool:
            misses.append({"task": task, "tool": tool, "called": called})
    if misses:
        raise ActError(misses)


def _trace_text(traced: dict, tape: list[dict]) -> str:
    lines = []
    for hop in traced["hops"]:
        lines.append(f"{hop['query']} | {hop['chunk']} | {hop['why_next']}")
    for event in tape:
        lines.append(f"{event['args'].get('task', '')} | {event['tool']} | {event['result']}")
    return "\n".join(lines) + "\n"


def finish(
    directory: str | Path,
    book: loopbook.LoopBook,
    job_id: str,
    tape: list[dict],
    hops: list[dict],
    command: str,
    exit_code: int,
    exam: list[dict],
    tag: str,
    writes: list[tuple[str, str]] | None = None,
    test_roots: list[str] | None = None,
) -> dict:
    check_exam(tape, exam)
    roots = test_roots if test_roots is not None else ["tests"]
    for path, content in writes or []:
        testlandlord.write_file(path, content, roots)
    traced = hopreceipt.trace(hops)
    proof = proofgate.Job(job_id)
    proofgate.add_command(proof, command, exit_code)
    if not proof.done:
        return {"status": "open", "saved": False, "done": False}
    text = _trace_text(traced, tape)
    hits = secretcanary.scan(text)
    if hits:
        return {"status": "blocked", "saved": False, "done": False, "reason": "secret canary: " + ", ".join(hits)}
    job = book.jobs[job_id]
    if job["state"] != "act":
        raise RuntimeError("job must be at act")
    release = canarygate.tag_release(tag, True)
    book.advance(job_id, command)
    tools = ", ".join(item["tool"] for item in exam)
    book.advance(job_id, f"Exam tools matched: {tools}")
    path = secretcanary.write_trace(Path(directory) / "trace.txt", text)
    return {
        "status": "done",
        "saved": True,
        "done": True,
        "tag": release["tag"],
        "path": str(path),
        "tools": episodictape.summarize(tape)["tools"],
    }
