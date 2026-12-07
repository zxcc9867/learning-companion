"""마스킹 테스트.

처음에는 TODO 테스트 3개가 일부러 실패한다.
companion/masking.py 의 RULES에 규칙을 추가해서 전부 통과시키는 것이 1주차 수요일 과제.
"""

from companion.masking import mask, mask_obj


def test_aws_key_is_masked():
    assert mask("키는 AKIAIOSFODNN7EXAMPLE") == ("키는 [AWS_KEY]", {"aws_access_key": 1})


def test_normal_text_is_unchanged():
    assert mask("SQS를 거쳐 보낼게요") == ("SQS를 거쳐 보낼게요", {})


def test_mask_obj_masks_nested_strings():
    assert mask_obj({"a": ["AKIAIOSFODNN7EXAMPLE"]}) == {"a": ["[AWS_KEY]"]}


# ---- TODO(원진): 아래 3개를 통과시키기 ----

def test_todo_email_is_masked():
    assert mask("메일은 me@example.com 이에요")[0] == "메일은 [EMAIL] 이에요"


def test_todo_anthropic_key_is_masked():
    assert mask("sk-ant-api03-abcDEF123_xyz")[0] == "[API_KEY]"


def test_todo_password_value_is_masked():
    assert mask('password=hunter2')[0] == "password=[SECRET]"
    assert mask('"password": "hunter2"')[0] == '"password": "[SECRET]"'
