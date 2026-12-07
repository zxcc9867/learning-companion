# learning-companion

AI에게 개발을 맡겨도 **내 설계 판단력이 쌓이게 하는** 학습 동반자.

## 문제
AI(Claude Code)에게 "만들어 줘"라고 하면 DB, 배포, 구조 같은 결정을 AI가 알아서 내린다.
확인할 시간 없이 "진행해"를 누르다 보니, 왜 그렇게 정했는지 모른 채 결과물만 쌓인다.

## 해결
1. 턴이 끝날 때마다 훅이 작업 기록을 모은다 (개발 흐름은 막지 않음)
2. AI가 내린 결정을 꺼내서 "너라면?"으로 묻는다
3. 내 답에 맞는 점과 빈틈을 피드백하고, 이해도를 기록한다
4. 상황을 바꿔 다시 묻고(복습), 다음에 비슷한 결정이 나오면 지난 기록을 꺼내 준다(RAG)

## 목표
2027년 3월 말까지 동작하는 버전 + 내 실제 세션 30개로 측정한 평가 결과.

## 구조 (지금)
```
hooks/stop_hook.py        Claude Code Stop 훅. 턴이 끝나면 실행
companion/transcript.py   대화 기록(JSONL)에서 마지막 턴만 꺼냄
companion/masking.py      보내기 전에 비밀 정보 가리기  ← 직접 작성할 부분 있음
tests/                    pytest
docs/plan.md              주차별 계획
docs/decisions/           내 설계 판단 기록(ADR)
infra/                    AWS CDK (1주차 목·금)
```

## 시작하기
```bash
python3 -m pip install pytest
python3 -m pytest            # 처음엔 일부 테스트가 일부러 실패함 (docs/plan.md 참고)
```
훅 연결 방법은 `.claude/settings.example.json` 참고.

## 진행 기록 (매주 일요일 한 줄)
- 2026-12-07: 리포지토리 뼈대, Stop 훅, 마지막 턴 추출, 마스킹 틀
