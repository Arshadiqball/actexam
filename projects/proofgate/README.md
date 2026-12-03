# proofgate

A job stays open until a command exits 0 or a citation resolves. Failed commands and unresolved citations do not close it.

Stdlib only. No API keys.

## Test

`python projects/proofgate/test_proofgate.py`

`python run_tests.py` runs all 100 projects.

## Example

```python
from proofgate import Job, add_citation, add_command

job = Job("ship")
add_command(job, "pytest -q", 1)
assert job.done is False
add_command(job, "pytest -q", 0)
assert job.done is True
```
