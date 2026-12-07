"""AWS로 보내기 전에 비밀 정보를 가린다.

왜 필요한가?
  대화 기록에는 API 키, 비밀번호, 이메일 같은 정보가 섞일 수 있다.
  내 PC 밖(AWS, Bedrock)으로 나가기 전에 가려야 한다.
  모델이 실수해도 코드가 막도록, 규칙은 코드(정규식)로 둔다.

예시
  입력: "키는 AKIAIOSFODNN7EXAMPLE 이고 메일은 me@example.com"
  출력: "키는 [AWS_KEY] 이고 메일은 [EMAIL]"

=== 직접 작성할 부분 (1주차 수요일) ===
RULES에 규칙을 추가해서 tests/test_masking.py의 실패하는 테스트를 통과시키기.
  1. 이메일 주소      → [EMAIL]
  2. Anthropic API 키 (sk-ant- 로 시작) → [API_KEY]
  3. password=..., "password": "..." 형태의 값 → [SECRET]
힌트: 규칙 하나 = (이름, 정규식, 바꿀 문자열). 첫 번째 규칙을 그대로 따라 하면 된다.
"""

from __future__ import annotations

import re

RULES: list[tuple[str, re.Pattern, str]] = [
    # AWS 액세스 키 ID: AKIA 또는 ASIA + 대문자/숫자 16자
    ("aws_access_key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"), "[AWS_KEY]"),
    # TODO(원진): 이메일 규칙
    # TODO(원진): Anthropic API 키 규칙
    # TODO(원진): password 값 규칙
]


def mask(text: str) -> tuple[str, dict[str, int]]:
    """가린 텍스트와, 규칙별로 몇 개를 가렸는지 돌려준다.

    입력: "AKIAIOSFODNN7EXAMPLE"
    출력: ("[AWS_KEY]", {"aws_access_key": 1})
    """
    counts: dict[str, int] = {}
    for name, pattern, repl in RULES:
        text, n = pattern.subn(repl, text)
        if n:
            counts[name] = n
    return text, counts


def mask_obj(obj):
    """dict/list 안의 모든 문자열에 mask를 적용한다."""
    if isinstance(obj, str):
        return mask(obj)[0]
    if isinstance(obj, list):
        return [mask_obj(x) for x in obj]
    if isinstance(obj, dict):
        return {k: mask_obj(v) for k, v in obj.items()}
    return obj
