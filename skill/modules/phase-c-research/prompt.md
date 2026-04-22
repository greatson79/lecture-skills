# Phase C 실행 절차

메인 Claude가 Phase C를 실행하는 단계별 절차.

## 전제 조건 확인

```
SOT.meta.status == "phase_b_complete" 인지 확인.
아니면 즉시 차단: "Phase B가 완료되지 않았습니다. phase-b-design을 먼저 실행하세요."
```

## 1단계 — SOT 읽기 및 에이전트 브리핑 준비

`SOT.meta`, `SOT.intake`, `SOT.design`을 읽어 다음 정보를 추출한다:

- `meta.title`: 강의 제목
- `intake.audience.role`, `level`, `count`, `prior_knowledge`
- `design.outcomes`: ID + statement 목록

**에이전트 격리 원칙 준수:** SOT 파일 경로, 전체 구조, 다른 섹션 내용은 에이전트에게 전달하지 않는다. 위 추출 정보만 전달한다.

`agent-prompt.md`의 공통 브리핑 + 축별 특화 지침을 결합하여 5개 브리핑을 완성한다.

## 2단계 — 5개 서브에이전트 병렬 소환

다음 5개 에이전트를 **동시에** 소환한다 (순차 실행 금지):

| 에이전트 | 축 | 수집 목표 |
|---------|---|---------|
| researcher-stat | stat | 2~3개 |
| researcher-case | case | 2~3개 |
| researcher-faq | faq | 3~5개 |
| researcher-counter | counter | 2~3개 |
| researcher-citation | citation | 2~3개 |

각 에이전트 브리핑에는 다음을 포함한다:
- 공통 브리핑 (강의 제목, 대상, 학습목표)
- 해당 축 특화 지침
- evidence_pack 출력 형식 명시

**메인 Claude는 WebSearch를 직접 실행하지 않는다.** (ADR-006)

## 3단계 — 에이전트 결과 수신 및 검증

각 에이전트 결과를 수신하면:

1. evidence_pack 형식 검증:
   - YAML 배열 구조인지 확인
   - 모든 항목에 `id`, `type`, `content`, `source`, `year`, `relevance` 포함 여부
   - `source`가 비어있으면 해당 항목 제거 (출처 없는 데이터 금지)
   - `relevance`가 빈 배열이면 design.outcomes ID 중 가장 관련 있는 것으로 보완

2. 형식 위반 시: 에이전트에게 재요청 (1회 한정)

3. 재요청 후에도 실패 시: 해당 축 `[]`로 처리 + 경고 메시지 기록

## 4단계 — evidence_pack 병합

5개 에이전트 결과를 하나의 배열로 병합한다:

- ID를 E1, E2, E3... 순서로 재부여 (에이전트가 붙인 임시 번호 대체)
- 중복 내용 제거 (동일 통계/사례가 여러 축에서 수집된 경우)
- 축(type)별로 정렬: stat → case → faq → counter → citation

## 5단계 — SOT 업데이트

```yaml
research:
  evidence_pack: [{병합된 항목들}]
```

`meta.status: phase_c_complete`로 업데이트.

실패 축이 있을 경우 다음 경고를 출력한다:
```
⚠️ Phase C 경고: {축 이름} 에이전트 실패. Phase E에서 해당 축 증거 없이 진행됩니다.
통계/사례 인용 시 evidence_pack에 없는 수치 생성 금지.
```

## 오류 처리

| 상황 | 처리 |
|------|------|
| 에이전트 타임아웃 | 1회 재소환 → 실패 시 축 빈 배열 |
| 네트워크 오류 3회 연속 | `on_blocked` + "인터넷 연결 확인 필요" |
| 에이전트가 raw 검색 결과 반환 | 재요청 1회 → 실패 시 축 빈 배열 |
| 에이전트가 SOT 접근 시도 언급 | 결과 폐기 + 재소환 ("SOT에 접근하지 마세요" 명시) |
| evidence_pack 총 항목 0개 | `on_error` + "리서치 수집 실패. 인터넷 연결 및 주제 구체성을 확인하세요." |
