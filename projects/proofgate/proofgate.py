"""proofgate — a job stays open until proof passes."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Job:
    name: str
    proofs: list[dict] = field(default_factory=list)

    @property
    def done(self) -> bool:
        return any(item["ok"] for item in self.proofs)


def add_command(job: Job, command: str, exit_code: int) -> Job:
    if not str(command).strip():
        raise ValueError("command required")
    if not isinstance(exit_code, int):
        raise TypeError("exit_code must be int")
    job.proofs.append(
        {"kind": "command", "command": command.strip(), "exit_code": exit_code, "ok": exit_code == 0}
    )
    return job


def add_citation(job: Job, url: str, resolves: bool) -> Job:
    if not (url.startswith("https://") or url.startswith("http://")):
        raise ValueError("absolute http url required")
    job.proofs.append({"kind": "citation", "url": url, "ok": bool(resolves)})
    return job
