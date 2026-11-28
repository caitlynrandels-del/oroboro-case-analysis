# sandbox_runs shards

The full run-matrix file `sandbox_runs.json` is 6,994,723 bytes (60 runs). Uploading it as one file was rejected by the GitHub connector (HTTP 413 Payload Too Large).

These shards contain the same records, six runs per file. They were written only for upload; the original local file was not changed.

To rebuild the original object in Python:

```python
import json, pathlib
root = pathlib.Path("v4-sandbox-current/data/sandbox_runs")
index = json.loads((root / "index.json").read_text())
runs = {}
for part in index["parts"]:
    runs.update(json.loads((root / part["file"]).read_text()))
assert len(runs) == 60
```

`sandbox_analysis.json` and `sandbox_recursion.json` (already in the parent `data/` folder) summarize these runs and are usually enough to read the result without merging the shards.
