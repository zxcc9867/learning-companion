#!/usr/bin/env python3
"""Claude Code Stop 훅: 턴이 끝날 때마다 실행된다.

흐름 (입력 → 처리 → 출력)
  1. 입력: Claude Code가 stdin으로 JSON을 준다.
       {"session_id": "abc", "transcript_path": "~/.claude/projects/.../abc.jsonl",
        "cwd": "/path/to/project", "hook_event_name": "Stop", ...}
  2. 처리: 기록 파일에서 마지막 턴만 꺼냄 → 비밀 정보 마스킹
  3. 출력: ~/.learning-companion/turns/<시각>_<세션>.json 에 저장
           (1주차 목·금: 환경 변수 LC_ENDPOINT가 있으면 API Gateway로 POST)

설계 원칙: 이 훅은 절대 개발 흐름을 막지 않는다.
  - 어떤 에러가 나도 exit 0 (Stop 훅에서 exit 2는 Claude를 멈추지 못하게 만든다)
  - 네트워크 전송은 짧은 타임아웃
  - 왜 PreToolUse가 아니라 Stop인지: docs/decisions/0001-stop-hook.md
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from companion.masking import mask_obj  # noqa: E402
from companion.transcript import last_turn, load_entries  # noqa: E402

OUT_DIR = Path(os.environ.get("LC_OUT_DIR", Path.home() / ".learning-companion" / "turns"))


def build_record(hook_input: dict) -> dict | None:
    path = hook_input.get("transcript_path")
    if not path or not Path(os.path.expanduser(path)).exists():
        return None
    turn = last_turn(load_entries(os.path.expanduser(path)))
    if not turn["prompt"] and not turn["assistant_texts"]:
        return None
    record = {
        "session_id": hook_input.get("session_id", ""),
        "project": Path(hook_input.get("cwd", "")).name,
        "ended_at": int(time.time()),
        **turn,
    }
    return mask_obj(record)


def save_local(record: dict) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    name = f"{record['ended_at']}_{record['session_id'][:8] or 'nosession'}.json"
    out = OUT_DIR / name
    out.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def send_remote(record: dict) -> None:
    endpoint = os.environ.get("LC_ENDPOINT")
    if not endpoint:
        return  # 1주차 목·금에 API Gateway를 만들면 설정
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(record, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    urllib.request.urlopen(req, timeout=3)


def main() -> int:
    try:
        # Windows는 기본 인코딩이 cp932/cp949라서 한글이 깨질 수 있음 → UTF-8로 직접 읽기
        raw = sys.stdin.buffer.read() if hasattr(sys.stdin, "buffer") else sys.stdin.read()
        hook_input = json.loads(raw.decode("utf-8") if isinstance(raw, bytes) else raw)
        if hook_input.get("stop_hook_active"):
            return 0  # 훅이 다시 훅을 부르는 반복 방지
        record = build_record(hook_input)
        if record is None:
            return 0
        save_local(record)
        send_remote(record)
    except Exception as e:  # 어떤 경우에도 개발 흐름을 막지 않음
        print(f"[learning-companion] skipped: {e}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
