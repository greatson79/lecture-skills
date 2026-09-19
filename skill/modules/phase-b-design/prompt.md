# Phase B: 백워드 설계 절차

## 전제 확인 (필수)

```
SOT.meta.status == "phase_a_complete" 인지 확인한다.
아니면 즉시 중단: "Phase A를 먼저 완료하세요. 현재 status: {status}"
```

## 1단계: 인테이크 맥락 파악

`SOT.intake`에서 다음을 읽는다:

- `audience.role`, `audience.level`, `audience.prior_knowledge` — 어떤 사람이 배우는가
- `audience.motivation` — 왜 배우는가
- `duration.total_min` — 얼마나 배우는가
- `format` — 온라인 / 오프라인 / 하이브리드
- `constraints` — 환경 제약

이 정보로 학습목표의 깊이와 개수를 결정한다.

## 2단계: 학습목표(outcomes) 도출

**원칙**: 콘텐츠를 먼저 생각하지 않는다. "이 강의가 끝났을 때 학습자가 무엇을 할 수 있어야 하는가?"부터 묻는다.

**Bloom 수준 선택 기준:**
- 대상 수준이 beginner → remember / understand 우선
- 대상 수준이 intermediate/advanced → apply / analyze 우선
- 실무자 대상이면 apply 이상 수준을 최소 1개 포함

**목표 수 기준:**
- 90분 이하: 최대 3개
- 90~180분: 최대 4개
- 초과 시: "학습목표가 너무 많습니다. {시간}분에 {N}개는 소화하기 어렵습니다. 핵심 {권장수}개로 줄이거나, 범위를 좁히는 것을 권장합니다."

**모호 동사 자동 치환 규칙:**
다음 동사가 목표에 포함되면 즉시 치환하고 사용자에게 확인을 받는다.
- "이해한다" → "설명한다" 또는 "구분한다" (맥락에 따라)
- "알게 된다", "알 수 있다" → "나열한다" 또는 "정의한다"
- "배운다", "익힌다" → "적용한다" 또는 "사용한다"
- "파악한다" → "분석한다" 또는 "도출한다"

치환 시 메시지: "'이해한다'는 측정하기 어렵습니다. '[대체 동사]'로 변경합니다. 맞으시면 계속 진행합니다."

**각 목표 형식:**
```
[대상]은/는 [맥락]에서 [측정 가능 동사]할 수 있다.
```

예: "마케팅 실무자는 본인 업무 맥락에서 GA4 맞춤 이벤트 3개를 설계할 수 있다."

## 3단계: 평가 증거(assessments) 설계

**원칙**: 목표마다 "어떻게 달성 여부를 확인할 것인가?"를 먼저 결정한다.

**평가 타입 선택 기준:**
- `quiz`: 지식 확인 (remember / understand 목표에 적합)
- `practice`: 실습 활동 (apply / analyze 목표에 적합)
- `peer_review`: 동료 평가 (apply / create 목표에 적합)
- `output`: 산출물 제출 (create 목표에 적합)
- `observation`: 과정 관찰 (analyze / evaluate 목표에 적합)

**평가 불가 목표 감지:**
강의 내에서 달성 여부를 확인할 수 없는 목표가 나타나면:
"이 목표는 '{total_min}분 강의 내'에서 달성 여부를 확인하기 어렵습니다. 목표를 좁히거나 구체화하는 것을 권장합니다."

**각 목표당 assessment 최소 1개, 최대 2개.**

assessment ID 규칙:
- 퀴즈형: A1, A2, ...
- 활동/실습형: ACT1, ACT2, ...

## 4단계: 교수 전략(moves) 설계

**원칙**: 평가 증거를 확인한 뒤에만 "어떻게 가르칠지"를 결정한다. 콘텐츠 아이디어가 먼저 떠올라도 이 단계 전에 쓰지 않는다.

**교수 전략 타입:**
- `lecture`: 직접 설명, 개념 전달
- `worked_example`: 풀어 보여주기, 시범 시연
- `practice`: 학습자 직접 실습
- `discussion`: 질문·토론·공유

**전략 선택 기준:**
- remember/understand 목표 → lecture + worked_example
- apply 목표 → worked_example + practice (실습 비중 높게)
- analyze/evaluate → discussion + practice
- create → practice + peer_review

**시간 배분 가이드 (총 시간 대비):**
- lecture: 최대 50%
- practice/discussion: 최소 25% (성인 실무자 대상은 최소 30%)
- worked_example: 10~20%
- 버퍼/전환: 5~10%

## 5단계: SOT.design 작성

위에서 도출한 outcomes, assessments, moves를 SOT.design에 쓴다.

```yaml
design:
  outcomes:
    - id: O1
      statement: "..."
      bloom: apply
      evidence_refs: [ACT1, A1]
  assessments:
    - id: A1
      type: quiz
      targets: [O1]
      description: "..."
    - id: ACT1
      type: practice
      targets: [O1]
      description: "..."
  moves:
    - id: M1
      type: lecture
      serves: [O1]
      minutes: 15
```

`meta.status`를 `phase_b_complete`로 업데이트한다.

## 6단계: Hook 2 (사용자 합의)

`meta.status: phase_b_blocked`로 설정하고 다음 카드를 출력한다:

---
**[Phase B 완료 — 사용자 확인 필요]**

학습목표:
{outcomes 목록}

평가 방법:
{assessments 요약}

교수 전략:
{moves 요약, 총 시간 배분}

**확인 사항:**
1. 학습목표가 이 강의의 의도와 맞는가?
2. 평가 방법이 현실적인가?
3. 교수 전략 배분이 적절한가?

→ 동의하면 SOT.meta.status를 `phase_b_complete`로 변경 후 Phase C 진행
→ 수정 요청 시 해당 섹션을 알려주면 재작업
---

## 에러 처리

| 상황 | 처리 |
|------|------|
| `phase_a_complete` 아닌 상태에서 진입 | 즉시 차단 + "Phase A를 먼저 완료하세요" |
| 모호 동사 감지 | 자동 치환 + 사용자 확인 메시지 |
| 목표 수 초과 | 경고 + 줄이기 또는 범위 좁히기 제안 |
| 평가 불가 목표 | 목표 수정 요청 (진행 차단) |
| SOT.intake 미완성 | "intake 데이터가 불완전합니다. Phase A를 다시 확인하세요" |
