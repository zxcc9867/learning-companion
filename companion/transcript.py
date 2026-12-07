"""Claude Code 대화 기록(JSONL)에서 '마지막 턴'만 꺼낸다.

왜 마지막 턴만?
  Stop 훅은 턴이 끝날 때마다 실행된다. 매번 대화 전체를 보내면
  같은 내용을 계속 다시 보내게 되고, 나중에 Bedrock 비용도 커진다.
  그래서 "이번 턴에 새로 일어난 일"만 잘라서 쓴다.

턴의 정의:
  사람이 마지막으로 입력한 메시지부터 기록 끝까지.
  (도구 실행 결과도 role이 user로 기록되므로, 그건 사람 입력으로 치지 않는다.)

예시
  입력(JSONL 각 줄):
    {"type":"user","message":{"role":"user","content":"알림 기능 추가해 줘"}}
    {"type":"assistant","message":{"role":"assistant","content":[
        {"type":"text","text":"SQS를 거쳐 보낼게요"},
        {"type":"tool_use","name":"Edit","input":{"file_path":"api.ts", ...}}]}}
    {"type":"user","message":{"role":"user","content":[{"type":"tool_result", ...}]}}
  출력:
    {"prompt": "알림 기능 추가해 줘",
     "assistant_texts": ["SQS를 거쳐 보낼게요"],
     "tool_uses": [{"name": "Edit", "target": "api.ts"}]}

주의: 기록 형식은 Claude Code 버전에 따라 바뀔 수 있다. 모르는 줄은 건너뛴다.
"""

from __future__ import annotations

import json
from pathlib import Path


def _is_human_prompt(entry: dict) -> bool:
    if entry.get("type") != "user":
        return False
    content = entry.get("message", {}).get("content")
    if isinstance(content, str):
        return True
    if isinstance(content, list):
        # tool_result만 있으면 도구 실행 결과이지 사람 입력이 아니다
        return any(b.get("type") == "text" for b in content if isinstance(b, dict))
    return False


def _text_of(content) -> str:
    if isinstance(content, str):
        return content
    return "\n".join(
        b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"
    )


def load_entries(path: str | Path) -> list[dict]:
    entries = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError:
            continue  # 깨진 줄은 건너뜀
    return entries


def last_turn(entries: list[dict]) -> dict:
    start = None
    for i in range(len(entries) - 1, -1, -1):
        if _is_human_prompt(entries[i]):
            start = i
            break
    if start is None:
        return {"prompt": "", "assistant_texts": [], "tool_uses": []}

    prompt = _text_of(entries[start]["message"]["content"])
    texts, tools = [], []
    for e in entries[start + 1 :]:
        if e.get("type") != "assistant":
            continue
        content = e.get("message", {}).get("content", [])
        if isinstance(content, str):
            texts.append(content)
            continue
        for b in content:
            if not isinstance(b, dict):
                continue
            if b.get("type") == "text" and b.get("text"):
                texts.append(b["text"])
            elif b.get("type") == "tool_use":
                inp = b.get("input", {}) or {}
                target = inp.get("file_path") or inp.get("command") or inp.get("path") or ""
                tools.append({"name": b.get("name", ""), "target": str(target)[:200]})
    return {"prompt": prompt, "assistant_texts": texts, "tool_uses": tools}
