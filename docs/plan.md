# 계획

## 1주차 (12/8~12/14): AI 없이 기록만 들어가게

| 날 | 할 일 | 끝난 상태 |
|---|---|---|
| 월 | `.claude/settings.example.json`을 보고 내 Claude Code에 Stop 훅 연결. 아무 작업 1턴 → `~/.learning-companion/turns/`에 파일 생김 확인 | 파일 1개 생김 |
| 화 | 저장된 JSON을 열어 보고, 빠진 정보가 있으면 `companion/transcript.py` 수정 (예: 바뀐 파일 목록) | 내 기록 형식 확정 |
| 수 | **직접 작성:** `companion/masking.py` RULES에 3개 규칙 추가 → `pytest` 전부 통과 | 13 passed |
| 목 | `infra/`에 CDK 스택: API Gateway(POST /turns) → Lambda → DynamoDB | `cdk deploy` 성공 |
| 금 | `LC_ENDPOINT` 설정 → 1턴 작업 → DynamoDB에 레코드 확인 | 클라우드에 1건 |
| 주말 | **직접 작성:** Haiku 판정 프롬프트 (`{"has_decision": bool, "reason": str}`). 내 세션 10개에 정답 표시 → 정확도 측정 | 정확도 ○/10 |

## 이후
- 2주차: Sonnet 결정 추출 JSON (결정, 대안, 이유) → 터미널 텍스트 카드
- 3~4주차: "너라면?" 답 → 피드백 → 이해도 저장 (연말 목표)
- 1월: 복습(상황 바꿔 묻기), 지난번 비슷한 판단(RAG), 평가 30세션
- 2월: 화면(변경 구성도 + 결정 핀) CloudFront+S3 배포, 지인 3~5명
- 3월: 움직이는 구성도, 정리

## 확정한 것
- 구성도: 이번 작업에서 바뀐 부분(전/후). 전체 지도는 변경분 누적으로 나중에.
- 복습: 상황 바꿔 다시 묻기 + 지난번 비슷한 판단 알림(RAG)
- 비용: Haiku로 거르고 Sonnet은 결정 있는 턴만 (목표 월 약 1,100엔). AWS Budgets 알람 설정
