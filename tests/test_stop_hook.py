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


def test_reads_utf8_bytes_from_stdin(tmp_path, monkeypatch):
    """Windows에서도 한글 입력이 깨지지 않게 stdin을 UTF-8 바이트로 읽는지 확인."""
    monkeypatch.setattr(hook, "OUT_DIR", tmp_path)
    payload = json.dumps({"session_id": "한글세션", "transcript_path": str(FIXTURE), "cwd": "/x/앱"}, ensure_ascii=False)
    monkeypatch.setattr(sys, "stdin", io.TextIOWrapper(io.BytesIO(payload.encode("utf-8")), encoding="cp932", errors="strict"))
    assert hook.main() == 0
    record = json.loads(next(tmp_path.glob("*.json")).read_text(encoding="utf-8"))
    assert record["project"] == "앱"
