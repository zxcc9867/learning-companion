# learning-companion

AI에게 개발을 맡겨도 **내 설계 판단력이 쌓이게 하는** 학습 동반자.

> 📄 무엇을 만드는지 자세히: [docs/prd.md](docs/prd.md)

## 한눈에 보기
Claude Code로 개발하면 AI가 "DB는 DynamoDB로, 배포는 Lambda로" 같은 결정을 대신 내려 준다.
편하지만, 끝나고 나면 **왜 그렇게 했는지 설명할 수 없는 코드**만 남는다.

learning-companion은 내가 평소처럼 일하는 동안 AI가 내린 결정을 몰래 모아 두었다가,
나중에 **"너라면 어떻게 했을래?"** 하고 퀴즈처럼 물어본다.
내 답을 AI의 선택과 비교해 맞은 점과 빈틈을 알려 주고, 내가 무엇을 아는지 기록해 둔다.
세션은 끝나도 **"나의 지식 상태"는 계속 남는 것**이 핵심이다.

## 화면 목업
![목업: 결정을 고르고 너라면?에 답한 뒤 피드백을 받는 화면](docs/images/mockup-feedback.png)

왼쪽은 평소의 Claude Code 작업, 오른쪽 위는 이번 작업으로 바뀐 구조(전/후), 아래는 AI가 정한 결정 3개와 **[너라면?]** 피드백이다.

<details><summary>답하기 전 기본 화면</summary>

![목업: 기본 화면](docs/images/mockup-overview.png)
</details>

## 이렇게 쓰게 된다
1. 평소처럼 Claude Code에게 작업을 시킨다. (아무것도 바뀌지 않음, 흐름을 막지 않음)
2. 턴이 끝나면 훅이 작업 기록을 저장한다. 비밀값은 가린 뒤에 저장한다.
3. AI가 기록을 읽고 "설계 결정이 있었던 턴"만 골라 결정, 대안, 이유를 뽑는다.
4. 대시보드에서 결정마다 **[너라면?]** 버튼을 눌러 답해 본다.
5. 피드백을 받고 이해도가 기록된다. 며칠 뒤 상황을 바꿔 다시 묻고(복습),
   비슷한 결정이 다시 나오면 "지난번엔 이렇게 판단했어"를 꺼내 준다(RAG).
6. 이번 작업으로 시스템 구성이 어떻게 바뀌었는지 전/후 그림으로 본다.

## 동작 흐름
```mermaid
flowchart LR
  A[Claude Code 턴 종료] --> B[Stop 훅<br/>기록 + 비밀값 마스킹]
  B --> C[API Gateway / Lambda<br/>Step Functions]
  C --> D[Haiku<br/>결정 있는 턴인가?]
  D -->|있음| E[Sonnet<br/>결정·대안·이유 추출]
  E --> F[(DynamoDB<br/>+ 벡터 인덱스)]
  F --> G[대시보드<br/>너라면? · 복습 · 구성도]
```
비용을 아끼려고 값싼 Haiku로 먼저 거르고, 결정이 있는 턴만 Sonnet에게 보낸다. (목표 월 약 1,100엔)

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
