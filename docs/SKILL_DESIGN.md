# SKILL_DESIGN: lecture-design-v2-modular 상세 설계

빌드 단계의 모든 step이 참조하는 **스킬 본체의 완전 명세**. 이 문서가 진실 원천이며, 의심스러울 때 여기로 돌아온다.

## 1. 8 Phase 개요

| Phase | 이름 | 목적 | 주요 도구 | 사용자 게이트 |
|-------|------|------|----------|------------|
| A | 인테이크 | 주제·대상·시간 + 맥락 수집 | AskUserQuestion | Hook 1 |
| B | 백워드 설계 | 학습목표 → 평가증거 → 교수전략 | 메인 Claude | Hook 2 |
| C | 도메인 깊이 | 통계·사례·FAQ·반론·인용 수집 | Agent (research) | — |
| D | 시간 척추 | 분 단위 큐시트 골격 확정 | 메인 Claude | Hook 3 |
| E | 콘텐츠 저작 | 척추 슬롯 채우기 (직렬) | 메인 Claude | — |
| F | 산출물 제작 | 5종 파일 생성 | docx·pptx 스킬 | — |
| G | 3중 검증 | Hard + 교수자 + 학습자 | Agent × 2 | Hook 4 |
| H | 전달 | 링크 + 요약 | 메인 Claude | — |

---

## 2. Phase 상세 — 각 Phase의 입·출력·로직

### Phase A: 인테이크

**목적**: 설계 요구사항 완전 수집. 빠진 정보는 반드시 물어본다.

**입력**: 사용자의 초기 자연어 요청

**출력 (SOT.intake)**:
```yaml
intake:
  audience:
    role: "마케팅 실무자"
    level: "intermediate"
    count: 12
    prior_knowledge: "..."
    motivation: "..."
  duration:
    total_min: 90
    sessions: []
  format: "offline"
  constraints: ["프로젝터 있음", "인터넷 있음"]
  deliverables: ["교안", "핸드아웃", "슬라이드", "큐시트", "과제"]
```

**로직**:
1. 초기 요청에서 주제·대상·시간 중 빠진 정보 파악
2. 빠진 정보 있으면 `AskUserQuestion`으로 3~4개로 압축해 질문
3. 모든 필수 정보 확보되면 SOT.intake 작성
4. `status: "blocked"` + `blocked_reason: "인테이크 카드 사용자 확인 필요"` 설정 → Hook 1

**금지**:
- 사용자에게 묻지 않고 대상·시간·차시를 임의 결정
- 인테이크 없이 Phase B 진행

---

### Phase B: 백워드 설계 (Backward Design, UbD)

**목적**: 먼저 "무엇을 달성할지(학습목표)"와 "어떻게 확인할지(평가)"를 확정한 뒤에만 "어떻게 가르칠지(교수전략)"를 정한다. 기존 흐름("토픽 → 콘텐츠 → 활동 끼워넣기")과 역순.

**입력**: SOT.meta, SOT.intake (read-only)

**출력 (SOT.design)**:
```yaml
design:
  outcomes:
    - id: O1
      statement: "GA4 기본 이벤트 구조를 업무 맥락에서 설계할 수 있다"
      bloom: apply
      evidence_refs: [A1, ACT1]
  assessments:
    - id: A1
      type: quiz
      targets: [O1]
      description: "GA4 이벤트 구성요소 3가지 단답형"
  moves:
    - id: M1
      type: worked_example
      serves: [O1]
      minutes: 15
```

**로직**:
1. Bloom 분류표로 대상 수준·시간에 맞는 학습목표 2~4개 도출 (SMART 원칙 + 측정 가능 동사)
2. 각 학습목표마다 평가 증거(퀴즈·활동·산출물·관찰 중 택) 1~2개 설계
3. 평가 증거를 만들 수 있는 교수 전략(moves) 설계 — lecture·worked_example·practice·discussion 중 선택
4. SOT.design 작성
5. `blocked` + Hook 2

**금지**:
- 모호 동사 사용 ("이해한다", "알게 된다")
- 평가 수단 없는 학습목표
- 교수 전략 먼저 정하기 (백워드 위반)

---

### Phase C: 도메인 깊이 (Research)

**목적**: 교수자가 도메인 전문가처럼 보이게 할 재료 확보. 메인 컨텍스트를 오염시키지 않기 위해 서브에이전트에 위임.

**입력**: SOT.meta, SOT.intake, SOT.design (read-only)

**출력 (SOT.research)**:
```yaml
research:
  evidence_pack:
    - id: E1
      type: stat                  # stat|case|faq|counter|citation
      content: "B2B 마케팅팀의 63%가 GA4 이벤트 설계에서 naming convention 문제를 보고 (Gartner 2025)"
      source: "https://..."
      year: 2025
      relevance: [O1]
```

**로직**:
1. 메인 Claude가 서브에이전트 호출 프롬프트 준비 (researcher 페르소나)
2. 에이전트 작업: 5축 검색 (통계·사례·FAQ·반론·인용) — 각 축당 WebSearch 2~3회
3. 에이전트 반환: 정제된 evidence_pack (raw 검색 결과 아님)
4. 메인 Claude가 받아서 SOT.research에 저장

**에이전트 프롬프트는** `skill/modules/phase-c-research/agent-prompt.md`에 완성 형태로 저장.

**금지**:
- 메인 Claude가 직접 WebSearch 실행 (컨텍스트 오염)
- 출처 없는 사실 인용
- 에이전트에게 evidence_pack 외의 raw 데이터 반환 요청

---

### Phase D: 시간 척추 구축 (Time Spine)

**목적**: 콘텐츠를 짜기 **전에** 빈 큐시트를 확정. 시간 예산을 구조적으로 보장.

**입력**: SOT.meta, SOT.intake, SOT.design, SOT.research (read-only)

**출력 (SOT.spine)**:
```yaml
spine:
  total_min: 90
  blocks:
    - id: B1
      start_min: 0
      duration_min: 5
      type: opening
      slide_slots: [1, 2]
      activity_ref: null
      checkpoint: "출석 확인"
    - id: B2
      start_min: 5
      duration_min: 15
      type: body
      slide_slots: [3, 4, 5, 6]
      activity_ref: null
      checkpoint: null
    - id: B3
      start_min: 20
      duration_min: 25
      type: activity
      slide_slots: [7]
      activity_ref: ACT1
      checkpoint: "타이머 20분"
```

**로직**:
1. 총 시간을 도입/본론/활동/휴식/마무리/버퍼로 분할
2. `references/time-budgeting.md`의 패턴(60/90/240/480분) 활용
3. 각 블록에 duration_min + type + 슬라이드 슬롯 번호 + 활동 참조 배정
4. **이 시점에 콘텐츠는 없음**. 빈 슬롯만 존재.
5. Hard Rule 1 검증: `sum(duration_min) == total_min ± 5`
6. `blocked` + Hook 3

**금지**:
- 콘텐츠를 쓰면서 척추 조정 (척추 먼저 락)
- 전환 시간(팀 구성·자료 배포) 누락
- 45~60분당 휴식 누락

---

### Phase E: 콘텐츠 저작

**목적**: 확정된 척추의 각 슬롯을 채운다. **단일 스레드 직렬** — 톤·용어 일관성을 위한 최선의 방법.

**입력**: SOT 전체 (read-only — spine까지 확정된 상태)

**출력 (SOT.content)**:
```yaml
content:
  slides:
    - id: S1
      block_ref: B1
      outcome_refs: [O1]
      title: "GA4, 왜 지금 다시 배우는가"
      body:
        - "UA 종료 → 재설계 기회"
        - "이벤트 모델의 근본적 변경"
      visuals: ["GA4 vs UA 비교 다이어그램"]
      script:
        opening: "여러분, GA4를 실제로 쓰고 계신 분?"
        core: "UA의 세션 기반 모델과 GA4의 이벤트 기반 모델은..."
        questions:
          - "지금 본인 팀에서 가장 자주 추적하는 이벤트 3개는?"
        transition: "그럼 이 이벤트를 어떻게 설계하는지 구체적으로 봅시다."
  activities:
    - id: ACT1
      block_ref: B3
      goal: "본인 업무 이벤트 3개를 GA4 스키마로 재설계"
      duration_min: 25
      materials: ["워크시트 A", "포스트잇"]
      steps:
        - "(2분) 지시사항 전달"
        - "(5분) 개인 이벤트 3개 선정"
        - "(15분) 팀 3인 1조로 교차 피드백"
        - "(3분) 대표 사례 1건 공유"
      contingency: "시간 부족 시 마지막 공유 생략"
```

**로직**:
1. spine의 블록을 B1부터 순서대로 처리
2. 각 슬라이드 슬롯에 `title`, `body`, `visuals`, `script` 채우기
3. 각 활동 슬롯에 5요소 모두 채우기 (목적·소요·준비물·단계·돌발대응)
4. research의 evidence_pack을 script.core와 handout 근거로 활용
5. Hard Rule 3~6 일부 실시간 검증 (불릿 수, 활동 5요소, 용어 일관성)

**금지**:
- spine 수정 (락된 상태)
- 병렬화 (일관성 리스크)
- 리서치 없이 통계·사례 지어내기

---

### Phase F: 산출물 제작

**목적**: SOT.content를 5종 파일로 변환. docx/pptx 스킬 체이닝.

**입력**: SOT 전체

**출력**:
- `output/{강의이름}/교안.docx` — 교수자용 (스크립트 + Q&A + 노트)
- `output/{강의이름}/핸드아웃.docx` — 학습자용 (요약 + 워크시트)
- `output/{강의이름}/슬라이드.pptx` — 발표용
- `output/{강의이름}/큐시트.docx` — 운영용 (분 단위 타임라인)
- `output/{강의이름}/복습과제.docx` — 학습자 과제
- SOT.artifacts 파일 경로 갱신

**로직 (직렬)**:
1. pptx 스킬 호출 → 슬라이드 생성 (SOT.content.slides 기반)
2. docx 스킬 호출 × 4 → 교안·핸드아웃·큐시트·과제 생성
3. SOT.artifacts에 경로 기록

**금지**:
- 병렬 호출
- SOT 우회 (각 산출물은 SOT에서 파생)
- 파일명 임의 변경 (`ARCHITECTURE.md` 규칙 준수)

---

### Phase G: 3중 검증

**목적**: 기계 검증 + 두 가지 워크스루 시뮬레이션.

#### G1. Hard Rules (기계 검증, 인라인)

`verify_hard_rules.py` 실행. 실패 시 재작업.

| # | 룰 | 측정 |
|---|----|----|
| 1 | 시간 합계 = total_min ± 5 | SOT.spine.blocks 합산 |
| 2 | 모든 outcome → slides ≥1 + assessment ≥1 | SOT.design 매핑 |
| 3 | 슬라이드 body 불릿 ≤ 7 | SOT.content.slides 파싱 |
| 4 | 모든 activity에 5요소 (goal, duration, materials, steps, contingency) | SOT.content.activities |
| 5 | 핵심 용어 5종 문서 일치 | output/*.docx,pptx 파싱 vs SOT 용어장 |
| 6 | activity duration에 ×1.2 버퍼 반영 | SOT.content.activities.duration_min vs raw_min |

#### G2. 교수자 워크스루 (서브에이전트)

**브리핑**: "당신은 이 강의를 30분 후 처음 진행할 강사입니다. 큐시트와 교안만 보고 문제 지점을 찾으세요."

**받는 자료**: 큐시트.docx + 교안.docx 만
**받지 않는 자료**: SOT, research, design 노트, 본 대화

**출력 (SOT.validation.g2_instructor)**:
```yaml
g2_instructor:
  issues:
    - location: "교안 p.8, 15분 지점"
      type: stumbling_point
      description: "예시 A에서 예시 B로 전환하는 연결 문장이 없음"
      severity: medium
```

#### G3. 학습자 워크스루 (서브에이전트, 동적 페르소나)

**페르소나 결정**: SOT.intake에서 동적 유도. `persona-design.md` 절차 따름.

**브리핑**: "당신은 [페르소나 프로필] 학습자입니다. 슬라이드와 핸드아웃만 보고 어디서 막히는지 표시하세요."

**받는 자료**: 슬라이드.pptx + 핸드아웃.docx 만
**받지 않는 자료**: 교안, 큐시트, 모든 설계 노트

**출력 (SOT.validation.g3_learner)**:
```yaml
g3_learner:
  persona: "마케팅 3년차, GA4 미경험"
  confusion_points:
    - location: "슬라이드 12"
      description: "'dimension'이 정의 없이 등장"
      severity: high
```

**검증 완료 후 Hook 4 (blocked)** — 사용자가 SOT.validation 검토.

---

### Phase H: 전달

**목적**: 완료 안내 + 링크.

**로직**:
1. 모든 5종 파일의 computer:// 링크 제공
2. 2~3줄 요약 (무엇을 만들었는지, 남은 이슈 있으면 명시)
3. 사용자 재작업 요청 시 → 해당 SOT 섹션 invalidate → 관련 phase 재실행

---

## 3. 실행 순서 요약 (상태 전이)

```
(초기) → phase_a_ready
  → Phase A 실행 → phase_a_complete → Hook 1 (blocked)
  → 사용자 합의 → phase_b_ready
  → Phase B → phase_b_complete → Hook 2 (blocked)
  → 사용자 합의 → phase_c_ready
  → Phase C (agent) → phase_c_complete → phase_d_ready
  → Phase D → phase_d_complete → Hook 3 (blocked)
  → 사용자 합의 → phase_e_ready
  → Phase E → phase_e_complete → phase_f_ready
  → Phase F → phase_f_complete → phase_g_ready
  → Phase G1 → G2 (agent) → G3 (agent) → phase_g_complete → Hook 4 (blocked)
  → 사용자 확인 → phase_h_ready
  → Phase H → phase_h_complete → 종료
```

---

## 4. Soft 가이드라인 (권장, 보고만)

- 능동학습 시간 ≥ 20% (성인 실무자는 ≥ 30%)
- 첫 15분 내 학습자 행동 1회 이상
- 신규 용어는 정의 슬라이드 후 본론 등장
- 슬라이드 1장 = 메시지 1개
- 휴식 45~60분마다 1회

---

## 5. 폰트 및 현지화

- 한글 폰트: Pretendard 1순위, 나눔고딕 2순위, 맑은 고딕 fallback (크로스플랫폼)
- 영문: Inter, Helvetica
- 시간 포맷: 24시간제 (14:00 형식), KST 기준
- 큐시트 예시는 실제 계산이 맞아야 함 (v1의 15:32 vs 15:30 역전 오류 재발 방지 — `verify_hard_rules.py`의 rule 1이 기계적으로 차단)
