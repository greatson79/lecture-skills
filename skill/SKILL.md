---
name: lecture-design-v2-modular
description: "강의 기획 스킬 v2 — 주제·대상·시간 입력으로 7종 강의 패키지(교안·큐시트·Q&A 대응집·준비 가이드·슬라이드·핸드아웃·워크시트·복습과제) 자동 생성. 시간 척추(Time Spine) 모델로 시간 초과 방지, 3중 검증(Hard Rules + 교수자 워크스루 + 학습자 워크스루). 트리거: 강의 기획, 강의 설계, 강의안 작성, 교안 작성, 강의 커리큘럼, 워크숍 설계, 세미나 설계, 연수 설계, 교수안, 수업 설계, 강의 만들기, 강의 준비. 슬라이드만 필요하면 pptx 스킬을 사용하세요."
---

# 강의 기획 스킬 v2 (시간 척추 모델)

## 이 스킬의 사명

비전문가 강사가 **주제·대상·강의시간** 세 가지 입력만으로 전문가처럼 강의할 수 있는 완성된 패키지를 생성한다. 콘텐츠보다 **시간 척추(Time Spine)를 먼저 확정**하여 시간 초과를 구조적으로 방지하고, 모든 산출물은 **SOT(Single Source of Truth)** 에서 파생하여 7종 문서 간 일관성을 보장한다. **3중 검증**(기계 검증 + 교수자 워크스루 + 학습자 워크스루)으로 실전 투입 가능 수준을 확인한다.

## 산출물 경로

```
output/{YYYY-MM-slug}/
├── lecture-sot.yml      # 이 강의의 SOT
├── 교안.docx             # 강의자용 — 완전 낭독 스크립트
├── 큐시트.docx           # 운영용 — 분 단위 타임라인
├── qa-guide.docx        # 강의자용 — 예상 Q&A 대응집
├── prep-guide.docx      # 강의자용 — D-1/당일 준비 가이드
├── 슬라이드.pptx         # 학습자용 — 발표 슬라이드
├── 핸드아웃.docx         # 학습자용 — 핵심 요약 참고자료
├── 워크시트.docx         # 학습자용 — 활동 작업지
└── 복습과제.docx         # 학습자용 — 강의 후 실습 과제
```

강의 이름은 `YYYY-MM-{slug}` 형식 권장 (시간순 정렬).

## 워크플로우 — 8 Phase

### Phase A: 인테이크

- **목적**: 강의 설계에 필요한 요구사항 완전 수집
- **입력**: 사용자의 자연어 요청
- **출력 SOT 섹션**: `intake` (쓰기), `meta` (쓰기)
- **도구**: AskUserQuestion
- **절차**:
  1. 초기 요청에서 주제·대상·시간 중 누락 정보 파악
  2. 누락 시 AskUserQuestion으로 3~4개 질문 압축 전달
  3. 모든 필수 정보 확보 후 SOT.intake 작성
- **완료 시**: `status: "blocked"` — Hook 1 (사용자 인테이크 카드 확인)
- **상세**: `modules/phase-a-intake/README.md`

### Phase B: 백워드 설계

- **목적**: 학습목표 → 평가증거 → 교수전략 순서로 설계 (UbD)
- **읽기 SOT**: `meta`, `intake`
- **출력 SOT 섹션**: `design`
- **도구**: 메인 Claude
- **절차**:
  1. Bloom 분류표로 학습목표 2~4개 도출 (측정 가능 동사)
  2. 각 목표에 평가 증거 1~2개 설계
  3. 평가 달성에 필요한 교수 전략(moves) 설계
- **완료 시**: `status: "blocked"` — Hook 2 (사용자 학습목표·평가 확인)
- **상세**: `modules/phase-b-design/README.md`

### Phase C: 도메인 리서치

- **목적**: 도메인 전문가처럼 보이게 할 증거 자료 수집
- **읽기 SOT**: `meta`, `intake`, `design`
- **출력 SOT 섹션**: `research`
- **도구**: **서브에이전트 5개 병렬** (통계·사례·FAQ·반론·인용)
- **절차**:
  1. 5개 축별 서브에이전트 소환 (각 WebSearch 2~3회)
  2. evidence_pack 형식으로 정제된 결과 수신
  3. SOT.research에 통합 저장
- **에이전트 프롬프트**: `modules/phase-c-research/agent-prompt.md`
- **완료 시**: 자동 진행 (사용자 게이트 없음)
- **상세**: `modules/phase-c-research/README.md`

### Phase D: 시간 척추

- **목적**: 콘텐츠 작성 전 분 단위 빈 큐시트 골격 확정
- **읽기 SOT**: `meta`, `intake`, `design`, `research`
- **출력 SOT 섹션**: `spine`
- **도구**: 메인 Claude
- **절차**:
  1. 총 시간을 도입/본론/활동/휴식/마무리/버퍼로 분할
  2. 각 블록에 duration_min + type + 슬라이드 슬롯 배정
  3. Hard Rule 1 검증 (시간 합계 = total_min ± 5)
- **참고**: `modules/phase-d-spine/references/time-budgeting.md`
- **완료 시**: `status: "blocked"` — Hook 3 (사용자 큐시트 골격 확인)
- **상세**: `modules/phase-d-spine/README.md`

### Phase E: 콘텐츠 저작

- **목적**: 확정된 척추의 각 슬롯에 완전 스크립트 수준 콘텐츠 채움
- **읽기 SOT**: `meta`, `intake`, `design`, `research`, `spine`
- **출력 SOT 섹션**: `content`
- **도구**: 메인 Claude (단일 스레드 직렬 — 톤·용어 일관성 보장)
- **절차**:
  1. spine 블록을 B1부터 순서대로 처리
  2. 각 슬라이드에 title, body, visuals, script(explain_simple, analogy, fallback, transition)
  3. 각 활동에 5요소(goal, duration_min, materials, steps, contingency)
  4. Hard Rule 3~6 인라인 검증
- **완료 시**: 자동 진행
- **상세**: `modules/phase-e-content/README.md`

### Phase F: 산출물 제작

- **목적**: SOT.content → 7종 파일(docx × 6 + pptx × 1) 변환
- **읽기 SOT**: 전체
- **출력 SOT 섹션**: `artifacts`
- **도구**: docx·pptx 스킬 체이닝 (직렬)
- **절차**:
  1. 슬라이드.pptx 생성 (SOT.content.slides 기반)
  2. 교안·큐시트·Q&A 대응집·준비 가이드·핸드아웃·워크시트·복습과제 docx 생성
  3. SOT.artifacts에 파일 경로 기록
- **완료 시**: 자동 진행
- **상세**: `modules/phase-f-artifacts/README.md`

### Phase G: 3중 검증

- **목적**: 기계 검증 + 교수자 시뮬레이션 + 학습자 시뮬레이션
- **읽기 SOT**: 전체
- **출력 SOT 섹션**: `validation`
- **G1 Hard Rules**: `verify_hard_rules.py` 실행 (6개 규칙)
- **G2 교수자 워크스루**: **서브에이전트** — 교안.docx + 큐시트.docx만 수신
  - 프롬프트: `modules/phase-g-validate/instructor-prompt.md`
- **G3 학습자 워크스루**: **서브에이전트** — 슬라이드.pptx + 핸드아웃.docx + 워크시트.docx만 수신
  - 프롬프트: `modules/phase-g-validate/learner-prompt.md`
  - 페르소나: `modules/phase-g-validate/persona-design.md`
- **G2·G3 병렬 실행**
- **완료 시**: `status: "blocked"` — Hook 4 (사용자 검증 결과 확인)
- **상세**: `modules/phase-g-validate/README.md`

### Phase H: 전달

- **목적**: 완성된 강의 패키지 전달 및 요약
- **읽기 SOT**: 전체
- **절차**:
  1. 7종 파일 링크 제공
  2. 2~3줄 요약 (생성 내용 + 남은 이슈)
  3. 재작업 요청 시 해당 SOT 섹션 invalidate → 관련 Phase 재실행
- **상세**: `modules/phase-h-deliver/README.md`

## SOT (Single Source of Truth)

- **위치**: `output/{강의이름}/lecture-sot.yml`
- **스키마**: `sot/schema.yml`
- **규율**: 모든 Phase는 SOT를 통해서만 데이터를 읽고 쓴다. 산출물(.docx/.pptx)을 직접 수정하지 않는다. 수정은 SOT 먼저 → Phase F 재실행.
- **상세**: `sot/README.md`

## Hard Rules (자동 검증)

| # | 룰 | 측정 방법 |
|---|---|---|
| 1 | 시간 합계 = total_min ± 5 | spine.blocks.duration_min 합산 |
| 2 | 모든 outcome → slide ≥1 + assessment ≥1 | design 매핑 검사 |
| 3 | 슬라이드 body 불릿 ≤ 7 | content.slides.body 파싱 |
| 4 | 모든 activity에 5요소 | content.activities 필수 필드 |
| 5 | 핵심 용어 7종 문서 일치 | 산출물 파싱 vs SOT 용어장 |
| 6 | activity duration에 ×1.2 버퍼 | raw_min vs duration_min 비교 |

## 금지사항

1. **SOT 우회 금지** — 산출물 직접 수정 불가. 반드시 SOT 먼저 → 재생성.
2. **모듈 독립성** — 각 모듈은 선언된 SOT 섹션만 읽고 쓴다.
3. **예시 동반** — 콘텐츠·구조 모듈은 `examples/`에 최소 1개 작동 예시 포함.

## 참고 모듈

| Phase | 모듈 경로 |
|---|---|
| 오케스트레이터 | `modules/_orchestrator/README.md` |
| A 인테이크 | `modules/phase-a-intake/README.md` |
| B 백워드 설계 | `modules/phase-b-design/README.md` |
| C 도메인 리서치 | `modules/phase-c-research/README.md` |
| D 시간 척추 | `modules/phase-d-spine/README.md` |
| E 콘텐츠 저작 | `modules/phase-e-content/README.md` |
| F 산출물 제작 | `modules/phase-f-artifacts/README.md` |
| G 3중 검증 | `modules/phase-g-validate/README.md` |
| H 전달 | `modules/phase-h-deliver/README.md` |
