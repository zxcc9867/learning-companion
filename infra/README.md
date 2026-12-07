# infra (1주차 목·금)

CDK(TypeScript 또는 Python, 익숙한 쪽)로 아래를 만든다.

```
훅 ──POST /turns──▶ API Gateway ──▶ Lambda(저장) ──▶ DynamoDB(turns)
```

체크리스트
- [ ] DynamoDB: PK=session_id, SK=ended_at
- [ ] Lambda: 받은 JSON 검증 후 PutItem (IAM은 dynamodb:PutItem 하나만)
- [ ] API Gateway: 우선 API 키로 보호 (나중에 IAM 인증 검토 → ADR로 기록)
- [ ] AWS Budgets: 월 10달러 알람
- [ ] 리전: ap-northeast-1

여기서 내린 판단(Python vs TS, API 키 vs IAM 인증)은 docs/decisions/에 ADR로 남긴다.
