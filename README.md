# Actexam

Actexam closes an agent job only when the tool named in a saved exam was the last tool called for that task.

Goldspan checks that the right source span was retrieved. Actexam checks the next thing those job posts asked for: the agent called the right tool, a command actually passed, and the trace is safe to keep.

The exam is the new piece. The rest is seven existing tools, copied here so this repo runs on its own. Their behavior is unchanged.

1. **loopbook** moves the job through intent, gather, act, proof, and lesson.
2. **episodictape** stores each tool call, its arguments, and its result.
3. **hopreceipt** keeps the query, the chunk, and why another hop was required.
4. **proofgate** leaves the job open unless a command exits 0.
5. **testlandlord** refuses an edit inside a test directory.
6. **secretcanary** refuses to write a trace that contains a secret marker.
7. **canarygate** applies the release tag only after the exam matches.

No API key. No hosted model. Python 3.11 or newer and the standard library.

## Run

```bash
python test_actexam.py
```

Each copied tool still has its own test:

```bash
python projects/loopbook/test_loopbook.py
```

## Close a job

```python
from actexam import finish, note_act, start
import loopbook

book = loopbook.LoopBook()
start(book, "lease", "Read the stairwell lease", ["lease"])
tape = []
note_act(tape, "read the lease", "read_file", "renews in March")
hops = [
    {"query": "where is the lease", "chunk": "leases/stairwell.txt", "why_next": "need the date"},
    {"query": "lease date", "chunk": "renews in March", "why_next": ""},
]
exam = [{"task": "read the lease", "tool": "read_file"}]
finish("out", book, "lease", tape, hops, "pytest -q", 0, exam, "v1")
```

`out/trace.txt` is written when the last call for that task is `read_file` and `pytest -q` exits 0. A different tool, a failing command, a secret in the trace, or an edit under `tests/` leaves the job at act and writes nothing.
