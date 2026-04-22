# Phase D 실행 절차

## 사전 조건

- SOT.meta.status == "phase_c_complete"
- SOT.intake, SOT.design, SOT.spine 섹션 접근 가능

## 실행 단계

### 1단계: SOT 읽기

```
SOT.meta.duration_min → 총 강의 시간 확인
SOT.intake.audience → 대상 수준, 포맷 (실무/교육) 확인
SOT.design.moves → 교수 전략 종류와 수 확인
SOT.design.outcomes → 학습목표 수 확인
```

### 2단계: 시간 패턴 적용

`time-budgeting.md` 패턴 테이블에서 `total_min`에 맞는 행 선택.

- intake.audience.level == "advanced" 또는 포맷이 workshop → 활동 비율 +10%p
- design.moves 중 activity 타입이 없음 → 경고 메시지 출력, 강제 삽입 금지

### 3단계: 블록 구성

각 블록 필드:
- `id`: "B1", "B2", ... (순서대로)
- `start_min`: 이전 블록의 `start_min + duration_min`
- `duration_min`: 패턴 기반 배정
- `type`: opening/body/activity/break/close 중 하나
- `slide_slots`: 슬롯 번호 배열 (숫자만 — 콘텐츠 없음)
- `activity_ref`: activity 타입이면 "ACT1" 등, 나머지는 null
- `checkpoint`: 강사가 체크할 사항 (없으면 null)

슬라이드 슬롯 번호는 전체 강의에서 연속된 정수 (S1부터가 아닌 B1, B2 순서대로 누적).

### 4단계: Hard Rule 1 검증

```python
total = sum(b['duration_min'] for b in blocks)
target = sot['meta']['duration_min']
assert abs(total - target) <= 5
```

실패 시 자동 재조정:
- 버퍼 블록(type: close)의 duration_min ±N으로 조정
- 재검증
- 3회 실패 → `on_error: phase_d_error` 상태 기록 후 중단

### 5단계: 경고 체크 (강제 아님)

| 조건 | 경고 메시지 |
|------|-----------|
| activity 블록 없음 | "능동학습 요소가 없습니다. 활동 1개 이상 권장합니다." |
| 45분 이상 연속 강의 (휴식 없음) | "45분 이상 연속 강의가 감지됩니다. 휴식 블록을 추가하시겠습니까?" |
| 첫 15분 내 학습자 행동 없음 | "첫 15분 내 학습자 행동이 없습니다. 아이스브레이커 또는 체크인 질문을 권장합니다." |
| 첫 번째 activity 블록의 duration_min < 25 | "첫 실습은 학습자가 익숙하지 않아 예상보다 오래 걸립니다. 개인 작성 단계에 여유 시간을 추가하거나 팀 공유 단계를 contingency로 처리하도록 Phase E에서 권고합니다." |

경고는 사용자에게 알리되, 강제 수정하지 않는다.

### 6단계: SOT.spine 작성

```yaml
spine:
  total_min: <meta.duration_min>
  blocks:
    - id: B1
      ...
```

SOT.meta.status → "phase_d_complete"

### 7단계: Hook 3 트리거

```yaml
meta:
  status: phase_d_blocked
  blocked_reason: "큐시트 골격 확인 후 승인해주세요. SOT.spine을 검토하고 status를 phase_d_complete로 변경하면 Phase E가 시작됩니다."
```

사용자가 SOT.meta.status를 "phase_d_complete"로 변경하면 Phase E 자동 진입.

## 에러 처리

| 상황 | 처리 |
|------|------|
| Hard Rule 1 3회 실패 | phase_d_error + error_message에 실패 원인 기록 |
| SOT.intake 없음 | 즉시 중단 + "Phase A를 먼저 완료하세요" |
| SOT.design 없음 | 즉시 중단 + "Phase B를 먼저 완료하세요" |
| duration_min < 30 | 경고 + "30분 미만은 강의가 아닌 소개 세션입니다" + 계속 진행 여부 질문 |
