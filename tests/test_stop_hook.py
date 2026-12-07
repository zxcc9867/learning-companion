import io
import json
import shutil
import sys
from pathlib import Path

import hooks.stop_hook as hook

FIXTURE = Path(__file__).parent / "fixtures" / "sample_transcript.jsonl"


def run_hook(monkeypatch, payload):
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(payload)))
    return hook.main()


def test_saves_masked_last_turn(tmp_path, monkeypatch):
    monkeypatch.setattr(hook, "OUT_DIR", tmp_path)
    monkeypatch.delenv("LC_ENDPOINT", raising=False)
    code = run_hook(monkeypatch, {"session_id": "abcdef123", "transcript_path": str(FIXTURE), "cwd": "/x/notes-app"})
    assert code == 0
    files = list(tmp_path.glob("*.json"))
    assert len(files) == 1
    record = json.loads(files[0].read_text(encoding="utf-8"))
    assert record["project"] == "notes-app"
    assert "[AWS_KEY]" in record["prompt"]
    assert "AKIA" not in json.dumps(record)


def test_never_blocks_on_bad_input(tmp_path, monkeypatch):
    monkeypatch.setattr(hook, "OUT_DIR", tmp_path)
    monkeypatch.setattr(sys, "stdin", io.StringIO("not json"))
    assert hook.main() == 0


def test_missing_transcript_is_skipped(tmp_path, monkeypatch):
    monkeypatch.setattr(hook, "OUT_DIR", tmp_path)
    assert run_hook(monkeypatch, {"transcript_path": "/nope.jsonl"}) == 0
    assert list(tmp_path.glob("*.json")) == []
