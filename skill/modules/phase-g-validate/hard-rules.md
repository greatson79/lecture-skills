# Hard Rules — 6개 상세 정의

6개 Rule은 순서대로 검증한다. 실패 시 즉시 인라인 수정 후 재검증. 3회 재시도 실패 시 `error`.

## Rule 1 — 시간 합계

**측정**: `sum(SOT.spine.blocks[*].duration_min) == SOT.meta.duration_min ± 5`

**실패 시 조치**:
1. 오차 계산 (actual - target)
2. 양수 오차(초과): 버퍼 블록 duration_min 축소
3. 음수 오차(부족): 버퍼 블록 duration_min 증가. 버퍼 블록 없으면 마무리 블록 연장
4. SOT.spine 업데이트 후 재검증

---

## Rule 2 — Outcome 커버리지

**측정**: `SOT.design.outcomes`의 모든 outcome_id가:
- `SOT.content.slides[*].outcome_refs`에 1회 이상 등장
- `SOT.design.assessments[*].targets`에 1회 이상 등장

**실패 시 조치**:
- 슬라이드 미참조 outcome: Phase E 해당 슬라이드에 `outcome_refs` 추가 (SOT.content invalidate 필요 시 Phase E 재작업)
- 평가 미연결 outcome: SOT.design.assessments에 해당 outcome 연결 평가 추가 후 Phase F 산출물 재생성

---

## Rule 3 — 슬라이드 불릿 수 ≤ 7

**측정**: `len(SOT.content.slides[*].body) <= 7` (모든 슬라이드)

**실패 시 조치**:
1. 위반 슬라이드 식별
2. body 불릿을 7개로 축소 — 메시지가 많으면 슬라이드 분리보다 핵심만 남기는 방향 우선
3. 삭제된 내용은 `script.core`로 이동하거나 핸드아웃으로 이전
4. SOT.content 해당 슬라이드 업데이트 후 재검증

---

## Rule 4 — Activity 5요소 완비

**측정**: `SOT.content.activities[*]` 각 항목이 `goal`, `duration_min`, `materials`, `steps`, `contingency` 모두 존재하고 비어있지 않음

**실패 시 조치**:
1. 누락 요소 식별
2. 누락 요소 즉시 보완:
   - `goal` 없음: 활동 목적 1문장 작성
   - `duration_min` 없음: 척추 블록 참조
   - `materials` 없음: `["없음"]` 또는 실제 준비물 명시
   - `steps` 없음: 단계별 절차 작성
   - `contingency` 없음: "시간 부족 시 마지막 단계 생략" 등 기본값 작성
3. SOT.content 업데이트 후 재검증

---

## Rule 5 — 핵심 용어 일관성

**측정**: `SOT.content.glossary`의 핵심 용어가 8종 산출물 파일 전체에서 동일 표기로 사용됨

**실패 시 조치**:
1. 불일치 용어 및 파일 식별
2. SOT.content.glossary 기준으로 Phase F 해당 파일만 재생성
3. 전체 재생성이 아닌 불일치 파일만 선택적 재생성

---

## Rule 6 — Activity 버퍼 반영

**측정**: `SOT.content.activities[*].duration_min >= raw_min * 1.2`
- `raw_min`: 활동 steps의 합계 시간 (명시적으로 기록되지 않은 경우 steps 개수 × 5분으로 추산)

**실패 시 조치**:
1. 위반 활동 식별
2. `duration_min = ceil(raw_min * 1.2)`로 업데이트
3. 늘어난 시간이 척추 블록 duration_min을 초과하면 Rule 1 재검증 트리거
4. SOT.content 업데이트 후 재검증

---

## 재시도 정책

- 각 Rule 실패 → 인라인 수정 → 즉시 재검증
- 동일 Rule 3회 연속 실패 → `phase_g_error` + `error_message`에 Rule 번호 + 상세 원인 기록
- 에러 메시지 예시: `"Hard Rule 1 실패 (3회): 시간 합계 97분 (target 90 ± 5). spine.blocks 재설계 필요."`
