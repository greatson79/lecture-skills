---
name: lecture-design-v2-modular
description: "강의 기획 스킬 v2 — 주제·대상·시간 입력으로 8종 강의 패키지(교안·큐시트·Q&A 대응집·준비 가이드·슬라이드·핸드아웃·워크시트·복습과제) 자동 생성. 시간 척추(Time Spine) 모델로 시간 초과 방지, 3중 검증(Hard Rules + 교수자 워크스루 + 학습자 워크스루) + 진실성 검증(HR-F1~F4). 선택(opt-in)으로 NotebookLM 요약보고서·홍보 카드뉴스·SNS 채널 문구도 생성. 트리거: 강의 기획, 강의 설계, 강의안 작성, 교안 작성, 강의 커리큘럼, 워크숍 설계, 세미나 설계, 연수 설계, 교수안, 수업 설계, 강의 만들기, 강의 준비. 슬라이드만 필요하면 pptx 스킬을 사용하세요."
---

# 강의 기획 스킬 v2 (시간 척추 모델)

## 이 스킬의 사명

비전문가 강사가 **주제·대상·강의시간** 세 가지 입력만으로 전문가처럼 강의할 수 있는 완성된 패키지를 생성한다. 콘텐츠보다 **시간 척추(Time Spine)를 먼저 확정**하여 시간 초과를 구조적으로 방지하고, 모든 산출물은 **SOT(Single Source of Truth)** 에서 파생하여 8종 문서 간 일관성을 보장한다. **3중 검증**(기계 검증 + 교수자 워크스루 + 학습자 워크스루)과 **진실성 검증**(HR-F1~F4 — evidence·orphan·홍보 정합)으로 실전 투입 가능 수준을 확인한다. 강사가 원하면 **선택(opt-in)** 으로 NotebookLM 요약보고서·홍보 카드뉴스·SNS 채널 문구를 추가 생성한다.

**절대기준 — 사실 무오류**: 강의·홍보 산출물에 환각·미검증 통계·날조된 사회적 증거가 **단 한 건도** 사실로 제시되어선 안 된다. 출처로 추적되지 않는 사실주장은 사실로 제시하지 않는다. opt-in 분기와 진실성 게이트(HR-F1~F4)는 이 기준을 집행하는 장치다.

## 산출물 경로

**강의 패키지 8종**(docx × 7 + pptx × 1) — 항상 생성:

```
output/{YYYY-MM-slug}/
├── lecture-sot.yml      # 이 강의의 SOT
├── 교안.docx             # 강의자용 — 완전 낭독 스크립트
├── 큐시트.docx           # 운영용 — 분 단위 타임라인
├── qa-guide.docx        # 강의자용 — 예상 Q&A 대응집
├── prep-guide.docx      # 강의자용 — D-1/당일 준비 가이드
├── 핸드아웃.docx         # 학습자용 — 핵심 요약 참고자료
├── 워크시트.docx         # 학습자용 — 활동 작업지
├── 복습과제.docx         # 학습자용 — 강의 후 실습 과제
└── 슬라이드.pptx         # 학습자용 — 발표 슬라이드
```

**확장 산출물 (opt-in)** — Phase A에서 선택한 경우에만 생성. 강의 패키지와 **별개**:

```
output/{YYYY-MM-slug}/
├── nlm-요약보고서.md      # 갈래 α — NotebookLM 요약보고서 (extensions.nlm_report)
├── promo/
│   ├── slide-1~N.png     # 갈래 β — 홍보 카드뉴스 (extensions.cardnews)
│   └── slides.md
└── (SNS 문구는 SOT.promo.copy.{facebook,instagram,blog}에 기록)
```

강의 이름은 `YYYY-MM-{slug}` 형식 권장 (시간순 정렬).

## 워크플로우 — 메인 8 Phase (A~H) + opt-in 갈래 (I·J·K·L)

```
A 인테이크★ → B 백워드설계 → C★ 리서치강화 → D 시간척추 → E 콘텐츠 → [E-gate] → F 산출물 → G 3중검증 → (α: I→J ∥ β: K→L) → H 최종통합전달
   │(확장옵션 수집)                                       (HR-F2 1차)        (+출처노트)        (G 후 분기 병렬)      (HR-F1~F4 게이트 + 분기완료 대기)
   │
   └─ 옵션 OFF → A~H만 실행 (갈래 생략, branch_status: skipped)
      옵션 ON  → G 검증 통과 후 H 전달 전에 갈래 α·β 병렬 실행, H가 두 갈래 완료를 기다려 일괄 전달:
                  갈래 α (NLM):  I NLM업로드 → J NLM보고서        → SOT.nlm
                  갈래 β (홍보): K 홍보카드뉴스 → L SNS문구[Hook 5] → SOT.promo
```

> **단일 모델**: 분기 산출물은 "H 이후"가 아니라 **"H가 기다리는 입력"**이다. H는 최종 통합 전달이며,
> `branch_status.nlm`·`branch_status.promo`가 모두 `complete`/`skipped`가 될 때까지(갈래 β는 Hook 5 통과 포함) 전달을 보류한다.

### opt-in 분기 규약

- **옵션 수집(Phase A)**: AskUserQuestion 1문항 복수 선택으로 NLM보고서·카드뉴스·SNS채널(페북/인스타/블로그)을 받아 `intake.extensions`에 기록.
- **미선택 시**: A~H만 실행하고 갈래 α·β는 건너뛴다(`meta.branch_status.{nlm,promo} = "skipped"`).
- **갈래 분리**: 갈래 α는 `SOT.nlm`에만, 갈래 β는 `SOT.promo`에만 쓴다 → 동시 실행 충돌 없음(모듈 독립성).
- **갈래 내부 의존**: α는 J가 I에 의존, β는 L이 K의 인스타 이미지에 의존.
- **사람 게이트(Hook 5)**: 갈래 β의 L(SNS 문구)은 대외 발행물이므로 `branch_status.promo = "l_blocked"`로 멈춰 **사용자 검토·승인** 후에만 완료된다. autopilot이라도 사람 승인 없이 발행 산출물을 완주하지 않는다.
- **실행 위치**: 갈래 진입 모듈 I·K는 `prerequisite_status: phase_g_complete` — **G 검증 통과 후, H 전달 전**에 갈래를 실행한다(분기 내부는 I→J, K→L 순차). H는 두 갈래 완료를 `branch_status`로 기다려 일괄 전달하는 **최종 통합 전달**이다. (분기 모듈은 `meta.status`를 덮어쓰지 않고 `branch_status`로만 분기 상태를 추적; `meta.status`의 `phase_h_complete` 전이는 H가 분기 완료 확인 후 수행.)

> **트리거 정리**: 메인 체인 A~H는 항상 실행. I/J/K/L은 `intake.extensions`의 해당 플래그가 `true`일 때만 실행.

### Phase A: 인테이크 ★

- **목적**: 강의 설계 요구사항 완전 수집 + **확장 옵션 수집(opt-in)**
- **입력**: 사용자의 자연어 요청
- **출력 SOT 섹션**: `intake` (쓰기, `extensions` 포함), `meta` (쓰기)
- **도구**: AskUserQuestion
- **절차**:
  1. 초기 요청에서 주제·대상·시간 중 누락 정보 파악
  2. 누락 시 AskUserQuestion으로 3~4개 질문 압축 전달
  3. **확장 옵션 1문항**(복수 선택): NLM보고서 / 카드뉴스 / SNS(페북·인스타·블로그) → `intake.extensions`
  4. 모든 필수 정보 확보 후 SOT.intake 작성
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

### Phase C: 도메인 리서치 ★ (리서치 강화 + 진실성 검증)

- **목적**: 도메인 전문가처럼 보이게 할 **검증된** 증거 자료 수집
- **읽기 SOT**: `meta`, `intake`, `design`
- **출력 SOT 섹션**: `research` (8개 축 + 검증 필드)
- **도구**: **서브에이전트 8개 병렬** (통계·사례·FAQ·반론·인용·**트렌드·전문가의견·시각자료**) + **fact-checker 서브에이전트(별도)**
- **절차**:
  1. 8개 축별 서브에이전트 소환 (각 WebSearch, 출처 URL·날짜 명시 필수)
  2. **fact-checker(생성자와 분리된 별도 에이전트)** 가 claim-by-claim 원문 실독 → 인용문+URL 제시 → `verified=true/false`
  3. `verified=true` evidence만 SOT.research에 사실로 기록(HR-F1). 미검증은 `UNVERIFIED`로 콘텐츠 사실 진입 차단
- **에이전트 프롬프트**: `modules/phase-c-research/agent-prompt.md` · 검증자: `modules/phase-c-research/factcheck-prompt.md`
- **검증 규율**: 생성자 ≠ 검증자(자가검증 금지). 신규 축(트렌드·전문가의견)은 환각 위험이 커 검증 강도를 비례 상향.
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
  5. **출처 필요 사실주장**을 `content.factual_claims`에 추출 + `evidence_id` 역참조
- **★ E-gate (HR-F2 1차 검증)**: Phase E 종료 시 출처 필요 사실주장이 검증 evidence에 역참조되는지 검사. **orphan claim 1건↑ → E 재작업**(통과해야 F 진행). 일반상식·교육적 서술·비유는 화이트리스트로 제외. 분류·매칭은 생성과 분리된 별도 에이전트.
- **완료 시**: E-gate 통과 시 자동 진행
- **상세**: `modules/phase-e-content/README.md`

### Phase F: 산출물 제작

- **목적**: SOT.content → **8종 파일**(docx × 7 + pptx × 1) 변환 + **출처 노트** 부착
- **읽기 SOT**: 전체
- **출력 SOT 섹션**: `artifacts`
- **도구**: docx·pptx 스킬 체이닝 (직렬)
- **절차**:
  1. 교안·큐시트·qa-guide·prep-guide·핸드아웃·워크시트·복습과제 docx 생성 (docx 7종)
  2. 슬라이드.pptx 생성 (SOT.content.slides 기반, 마지막)
  3. **출처 노트**: 사실주장에 `content.factual_claims[].evidence_id → research.evidence[].{source_url, source_quote}` 역참조로 각주/출처표기 부착 (강사가 통계·인용 방어 가능 — 진실성)
  4. SOT.artifacts에 8종 파일 경로 기록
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

### Phase H: 전달 (분기 일괄 전달)

- **목적**: **8종 강의 패키지** + (선택 시) NLM 요약보고서 + (선택 시) 홍보 카드뉴스 PNG + (선택 시) SNS 채널 문구 일괄 전달·요약
- **읽기 SOT**: 전체 (`nlm`·`promo` 포함)
- **★ 진실성 배포 게이트**: H 진입 전 `python3 skill/scripts/verify_truth_rules.py <sot>` **exit 0 필수**. HR-F1~F4 위반(EDGE-CASES §9 🔴 케이스 — orphan·미검증·홍보 meta 불일치·날조) 1건이라도 있으면 차단.
- **★ 분기 완료 의존(F8)**: `branch_status.nlm`·`promo`가 모두 `complete` 또는 `skipped`일 때 일괄 전달 완결. **갈래 β 선택 시 L의 Hook 5(사람 검토) 통과 후** 진행(autopilot이라도 사람 승인 없이 홍보물 완주 금지).
- **절차**:
  1. 8종 파일 링크 제공 + (선택 시) 보고서·카드뉴스·SNS 문구 일괄
  2. 2~3줄 요약 (생성 내용 + 남은 이슈). **NLM 보고서는 "업로드 자료 요약일 뿐 진실 검증 아님" 고지(R4)**
  3. 재작업 요청 시 해당 SOT 섹션 invalidate → 관련 Phase 재실행 (진실성 게이트는 재실행에도 동일 적용)
- **상세**: `modules/phase-h-deliver/README.md`

### opt-in 갈래 모듈 (Phase A에서 선택 시)

#### Phase I: NotebookLM 자료 업로드 (갈래 α)
- **선행조건**: `intake.extensions.nlm_report == true`, `meta.status == phase_g_complete` (G 검증 후, H 전달 전)
- **읽기 SOT**: `meta`·`intake`·`artifacts`·`content` / **출력**: `nlm`(notebook_id·source_ids)
- **도구**: `nlm` CLI (docx 업로드 불가 → 검증 통과 콘텐츠를 md 번들로 추출해 업로드). 미검증 자료 업로드 금지.
- **상세**: `modules/phase-i-nlm-upload/README.md`

#### Phase J: NotebookLM 요약보고서 (갈래 α)
- **읽기 SOT**: `meta`·`nlm.notebook_id` / **출력**: `nlm.report` → `nlm-요약보고서.md`
- **도구**: `nlm report create` → `nlm studio status`(폴링) → `nlm download report`. 불가 시 `ask_question` 합성(정식 보고서 아님 고지).
- **진실성 주의(R4)**: 보고서는 업로드 자료만 요약. 안전망 아님.
- **상세**: `modules/phase-j-nlm-report/README.md`

#### Phase K: 홍보 카드뉴스 (갈래 β)
- **선행조건**: `intake.extensions.cardnews == true`, `meta.status == phase_g_complete` (G 검증 후, H 전달 전)
- **읽기 SOT**: `meta`·`intake`·`design`·`content`(검증분) / **출력**: `promo.cardnews`(1080² PNG)
- **도구**: 강의 홍보 전용 HTML 템플릿(anti-template, sns-cardnews 미재사용) + Puppeteer 캡처
- **사실 제한**: 베네핏은 `design.outcomes`/검증 리서치 한정. 효과 단언·수치 날조 금지(HR-F3/F4).
- **상세**: `modules/phase-k-promo-cardnews/README.md`

#### Phase L: SNS 홍보 문구 (갈래 β)
- **선행조건**: `intake.extensions.sns.*` 중 선택 채널, `meta.status == phase_k_complete`
- **읽기 SOT**: `meta`·`intake`·`design`·`promo.cardnews` / **출력**: `promo.copy.{facebook,instagram,blog}`
- **엔진**: `writing-workflow` **참조파일 재사용**(대화형 미호출 — 1패스 생성)
- **완료 시**: `branch_status.promo = "l_blocked"` — **Hook 5(사용자 홍보 문구 확인)**. 승인 후 `l_complete`. 대외 발행물이므로 사람 검토 필수.
- **상세**: `modules/phase-l-sns-copy/README.md`

## SOT (Single Source of Truth)

- **위치**: `output/{강의이름}/lecture-sot.yml`
- **스키마**: `sot/schema.yml`
- **규율**: 모든 Phase는 SOT를 통해서만 데이터를 읽고 쓴다. 산출물(.docx/.pptx)을 직접 수정하지 않는다. 수정은 SOT 먼저 → Phase F 재실행.
- **상세**: `sot/README.md`

## Hard Rules (자동 검증)

### 구조·시간 규칙 (HR 1~6) — `verify_hard_rules.py`

| # | 룰 | 측정 방법 |
|---|---|---|
| 1 | 시간 합계 = total_min ± 5 | spine.blocks.duration_min 합산 |
| 2 | 모든 outcome → slide ≥1 + assessment ≥1 | design 매핑 검사 |
| 3 | 슬라이드 body 불릿 ≤ 7 | content.slides.body 파싱 |
| 4 | 모든 activity에 5요소 | content.activities 필수 필드 |
| 5 | 핵심 용어 8종 문서 일치 | 산출물 파싱 vs SOT 용어장 |
| 6 | activity duration에 ×1.2 버퍼 | raw_min vs duration_min 비교 |

### 진실성 규칙 (HR-F1~F4) — `verify_truth_rules.py` · **배포 게이트**

> 사실 정확성을 검사한다. **E-gate(1차)와 H 진입(최종)에서 집행되며, 1건이라도 위반 시 해당 게이트를 차단한다**(EDGE-CASES §9 = 배포 게이트). 절대기준(사실 무오류)의 집행 장치.

| # | 룰 | 측정 방법 | 위반 시 |
|---|---|---|---|
| HR-F1 | research evidence에 `verified=true` + `source_url` 존재 | research.evidence 스키마 스캔 | 미검증 evidence는 content 사실 진입 차단 |
| HR-F2 | **출처 필요 사실주장**이 evidence로 역참조 (orphan 0건) | 별도 분류 에이전트가 주장 추출 → evidence 매칭 (일반상식·비유·교육서술 화이트리스트 제외) | orphan 1건↑ → E-gate·H 차단 |
| HR-F3 | promo 사실주장 → 검증 리서치/`meta` 한정, 일시·장소·신청처 정합 | promo 파싱 vs meta/verified research | 불일치 → 차단 |
| HR-F4 | 조작된 사회적 증거 금지 (가짜 후기·수강생수·"검증된 효과" 단언) | promo 금지패턴 스캔 | 탐지 → 차단 |

## 금지사항

1. **SOT 우회 금지** — 산출물 직접 수정 불가. 반드시 SOT 먼저 → 재생성.
2. **모듈 독립성** — 각 모듈은 선언된 SOT 섹션만 읽고 쓴다. 병렬 갈래는 서로 다른 섹션(`nlm` vs `promo`)에만 쓴다.
3. **예시 동반** — 콘텐츠·구조 모듈은 `examples/`에 최소 1개 작동 예시 포함.
4. **진실성 게이트 우회 금지 (절대기준)** — `verify_truth_rules.py`(HR-F1~F4) 미통과 상태로 H 진입·대외 전달 금지. 환각·미검증 통계·날조된 사회적 증거를 사실로 제시하지 않는다. 출처로 추적되지 않는 사실주장은 사실로 쓰지 않는다.
5. **opt-in 미선택 갈래 실행 금지** — `intake.extensions`에서 선택하지 않은 NLM·홍보 갈래·채널은 실행하지 않는다(미선택 시 A~H만).
6. **Hook 5 우회 금지** — 갈래 β의 SNS 홍보 문구(대외 발행물)는 사람 검토·승인 없이 완료·전달하지 않는다(autopilot 포함).

## 참고 모듈

| Phase | 모듈 경로 |
|---|---|
| A 인테이크 ★ | `modules/phase-a-intake/README.md` |
| B 백워드 설계 | `modules/phase-b-design/README.md` |
| C 도메인 리서치 ★ (8축+factcheck) | `modules/phase-c-research/README.md` |
| D 시간 척추 | `modules/phase-d-spine/README.md` |
| E 콘텐츠 저작 (E-gate) | `modules/phase-e-content/README.md` |
| F 산출물 제작 (+출처 노트) | `modules/phase-f-artifacts/README.md` |
| G 3중 검증 | `modules/phase-g-validate/README.md` |
| H 전달 (분기 일괄) | `modules/phase-h-deliver/README.md` |
| I NLM 업로드 (갈래 α, opt-in) | `modules/phase-i-nlm-upload/README.md` |
| J NLM 요약보고서 (갈래 α, opt-in) | `modules/phase-j-nlm-report/README.md` |
| K 홍보 카드뉴스 (갈래 β, opt-in) | `modules/phase-k-promo-cardnews/README.md` |
| L SNS 홍보 문구 (갈래 β, opt-in) | `modules/phase-l-sns-copy/README.md` |
