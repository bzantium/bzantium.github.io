"""The results pipeline end to end on CPU: harness -> raw JSON -> TSV -> AUTO tables."""
import json
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_pipeline(tmp_path):
    raw = tmp_path / "raw" / "cpu-test"
    env = {**os.environ, "BENCH_OUT": str(raw), "RUN_TAG": "cpu-test", "TORCH_HOME": "/private/path"}
    subprocess.run([sys.executable, "example.py"], cwd=ROOT / "bench", env=env, check=True)
    files = sorted(raw.glob("*.json"))
    assert files, "the example wrote nothing"
    d = json.loads(files[0].read_text())
    assert {"ms", "ms_min", "ms_max", "n", "_run", "_meta"} <= d.keys()
    assert d["_meta"]["env"]["RUN_TAG"] == "cpu-test"
    assert "host" not in d["_meta"] and not any(k.endswith(("_HOME", "_DIR")) for k in d["_meta"]["env"])

    sys.path.insert(0, str(ROOT / "analysis"))
    import summary

    header, rows = summary.example([str(raw)])
    assert len(rows) == len(files) and rows[0][-1].startswith("cpu-test/")
    doc = tmp_path / "results.md"
    doc.write_text("x\n<!-- AUTO:example -->\nold\n<!-- /AUTO:example -->\ny\n<!-- AUTO:empty -->\n<!-- /AUTO:empty -->\n")
    summary.DOC = str(doc)
    assert summary.refresh_docs({"example": (header, rows), "empty": (["a"], [])}) == ["example", "empty"]
    text = doc.read_text()
    assert "old" not in text and "| size |" in text and text.startswith("x\n")
    assert "y\n<!-- AUTO:empty -->\n(no rows)\n<!-- /AUTO:empty -->" in text
    assert summary.refresh_docs({"example": (header, rows)}) == ["example"]  # idempotent
    assert doc.read_text() == text
