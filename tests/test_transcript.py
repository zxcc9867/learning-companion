from pathlib import Path

from companion.transcript import last_turn, load_entries

FIXTURE = Path(__file__).parent / "fixtures" / "sample_transcript.jsonl"


def test_last_turn_starts_at_last_human_prompt():
    turn = last_turn(load_entries(FIXTURE))
    # 첫 번째 요청(학습 노트 앱)이 아니라 마지막 요청(이메일 알림)부터
    assert turn["prompt"].startswith("노트 저장하면 이메일 알림")


def test_tool_result_is_not_a_human_prompt():
    turn = last_turn(load_entries(FIXTURE))
    # tool_result 뒤의 assistant 메시지도 같은 턴에 포함되어야 함
    assert "SQS, Lambda, DLQ를 추가했어요" in turn["assistant_texts"]


def test_tool_uses_are_collected():
    turn = last_turn(load_entries(FIXTURE))
    assert turn["tool_uses"] == [
        {"name": "Edit", "target": "app/api/notes/route.ts"},
        {"name": "Bash", "target": "npx cdk deploy"},
    ]


def test_empty_transcript():
    assert last_turn([]) == {"prompt": "", "assistant_texts": [], "tool_uses": []}
