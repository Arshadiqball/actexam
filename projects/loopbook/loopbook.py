"""loopbook — a job ends as a lesson the next related job can see."""
from __future__ import annotations

ORDER = ("intent", "gather", "act", "proof", "lesson")


class LoopBook:
    def __init__(self) -> None:
        self.jobs: dict[str, dict] = {}
        self.lessons: list[dict] = []

    def related(self, tags: list[str]) -> list[dict]:
        wanted = set(tags)
        return [lesson for lesson in self.lessons if wanted & set(lesson["tags"])]

    def open_job(self, job_id: str, intent: str, tags: list[str]) -> dict:
        if not job_id.strip() or not intent.strip():
            raise ValueError("job_id and intent required")
        if job_id in self.jobs:
            raise ValueError("job already open")
        job = {
            "state": "intent",
            "intent": intent.strip(),
            "tags": list(tags),
            "related": self.related(tags),
            "proof": None,
            "lesson": None,
        }
        self.jobs[job_id] = job
        return job

    def advance(self, job_id: str, payload: str = "") -> dict:
        job = self.jobs[job_id]
        index = ORDER.index(job["state"])
        if index == len(ORDER) - 1:
            raise RuntimeError("job already closed")
        nxt = ORDER[index + 1]
        text = payload.strip()
        if job["state"] == "act":
            if not text:
                raise ValueError("proof required")
            job["proof"] = text
        if job["state"] == "proof":
            if not text:
                raise ValueError("lesson required")
            job["lesson"] = text
            self.lessons.append({"tags": list(job["tags"]), "text": text})
        job["state"] = nxt
        return job
