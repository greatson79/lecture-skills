# 페르소나 동적 결정 절차

G3 학습자 워크스루에서 사용할 페르소나를 `SOT.intake`에서 동적으로 결정한다.

## 결정 축 1: 수준 (intake.audience.level)

| level 값 | 페르소나 |
|----------|---------|
| `beginner` | "이 분야를 처음 접하는 [role]" |
| `intermediate` | "실무 경험 1~3년차 [role]" |
| `advanced` | "15년+ 시니어 [role], 비판적 시각" |
| `mixed` | 페르소나 2개: beginner + intermediate 각각 |

## 결정 축 2: 동기 (intake.audience.motivation)

| motivation 값 | 페르소나 성향 |
|--------------|-------------|
| 업무 필요 | 실용주의 ("이게 실무에 어떻게 쓰이나요?") |
| 관심/흥미 | 호기심 ("왜 그렇게 되나요?") |
| 의무 참석 | 회의적 ("이거 꼭 배워야 해요?") |

## 결합 예시

- level=intermediate + motivation=업무 필요 → "실무 경험 2년차 [role], 당장 써먹을 것만 관심"
- level=beginner + motivation=의무 참석 → "처음 접하는 [role], 왜 들어야 하는지 모름"
- level=advanced + motivation=관심 → "15년차 [role], 기존 방식과 비교하며 비판적으로 검토"

## 폴백

`intake.audience.level` 또는 `intake.audience.motivation` 정보가 없을 때 기본 3종 사용:

1. "사전 지식 없는 초보자"
2. "중급 실무자"
3. "회의적 참가자"

## 구현 절차

```
1. SOT.intake.audience.level 읽기
2. SOT.intake.audience.motivation 읽기
3. 두 값이 모두 있으면 결합 페르소나 생성
4. 하나 이상 없으면 폴백 3종 사용
5. mixed level이면 페르소나 2개 생성 → 에이전트 2회 실행
6. 결정된 페르소나를 learner-prompt.md의 {페르소나 설명} 자리에 삽입
```
