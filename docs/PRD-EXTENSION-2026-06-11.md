# PRD (확장) v2: lecture-design-v2-modular — 리서치 강화 · NotebookLM 연동 · 홍보 자동화

> 본 문서는 기존 `docs/PRD.md`(8 Phase MVP)를 **확장**한다. 기존 A~H 워크플로우는 유지하며, Phase C 강화와 신규 Phase I·J·K·L을 **opt-in**으로 추가한다.
> 작성일: 2026-06-11 · 상태: 설계 확정(v2, 자체검토 반영) · 다음 단계: 구현 계획(writing-plans)
>
> **v2 개정 이력**: 자체 적대적 검토로 발견한 8개 항목 반영 — 진실성 규칙 집행가능성 재정의(F1), 미검증 처리 정책 단일화(F2), opt-in 실행(F3), 병렬 분기 status 모델(F4), 검증 타이밍 전진(F5), writing-workflow 참조파일 재사용(F6), 카드뉴스 디자인 방향(F7), H 사람게이트 의존 명시(F8).

---

## 0. 절대 기준 (이 확장에 대한 최상위 규칙)

1. **사실 무오류 (최우선)** — 강의 콘텐츠는 교육 산출물이다. 환각·가짜정보·미검증 통계가 강의안·홍보물에 **단 한 건도** 사실로서 제시되어선 안 된다. 속도·분량·토큰을 모두 희생해서라도 진실성을 우선한다.
2. **SOT 단일 진실** — 모든 신규 Phase는 `lecture-sot.yml`을 통해서만 읽고 쓴다. 산출물 직접 수정 금지.
3. **모듈 독립성** — 신규 모듈은 선언된 SOT 섹션만 수정한다. 병렬 갈래(α/β)는 서로 다른 섹션(`nlm` vs `promo`)에만 쓴다.
4. **검증 없는 사실은 사실이 아니다** — 출처로 추적되지 않는 사실주장은 강의·홍보에 **사실로 제시 금지**. 폐기하거나, 교육상 불가피하면 "미확인" 프레이밍으로만 쓰되 하중 주장(load-bearing)으로 삼지 않는다.

---

## 1. 목표

비전문가 강사가 만든 강의 패키지에 대해, **선택적으로** **(a) 검증된 근거 기반 콘텐츠**, **(b) NotebookLM 요약보고서**, **(c) 채널별 홍보물(카드뉴스 + SNS 문구)**를 자동 생성한다.

### 핵심 기준 (충족 못 하면 확장 실패)

- [ ] 강의안·홍보물의 모든 **출처 필요 사실주장**이 검증된 출처로 추적 가능 (orphan claim 0건)
- [ ] (선택 시) NotebookLM 요약보고서가 실제로 생성·로컬 저장됨 (또는 불가 시 명시적 폴백·고지)
- [ ] (선택 시) 카드뉴스 PNG + 선택한 SNS 채널 문구 생성
- [ ] 홍보물의 일시·장소·신청처가 강의 `meta`와 100% 정합, 조작된 사회적 증거 0건
- [ ] 강의 패키지만 원하면 A~H만 실행되고 NLM·홍보는 건너뜀 (opt-in)

---

## 2. 해결하는 문제

### 2-1. 현행 확장 전 한계

| 문제 | 영향 |
|------|------|
| 리서치가 웹서치 5축뿐, **사실 검증 게이트 부재** | 미검증 통계·인용이 교안에 침투 가능 |
| 강의 완료 후 **자료 정리·재활용 수단 없음** | 강사가 전체 내용을 다시 훑어야 함 |
| 강의 **홍보가 전적으로 수작업** | 카드뉴스·SNS 문구를 매번 직접 작성 |
| 홍보 문구의 **사실 검증 부재** | 과장·날조된 효과 문구로 신뢰 훼손 위험 |

### 2-2. 핵심 통찰

1. **진실성은 한 지점의 게이트가 아니라 사슬 전체로 보장된다.** 리서치 → 콘텐츠 → 산출물 → 보고서 → 홍보 모든 전이 지점에 검증이 필요하다.
2. **grounding ≠ 진실.** NotebookLM 보고서는 업로드된 자료만 충실히 요약한다. 상류(C~F)에 오류가 있으면 보고서가 그대로 반복한다. 보고서는 안전망이 아니다.
3. **같은 모델의 자가검증은 맹점이다.** 검증자는 별도 에이전트로, 원문을 직접 읽고 인용·URL을 제시해야 한다.
4. **"모든 주장 검증"은 집행 불가능하다.** 검증 대상은 *출처 필요 사실주장*으로 한정하고, 일반상식·교육적 서술·비유는 제외해야 규칙이 실제로 작동한다.

---

## 3. 워크플로우 (확장 후, opt-in)

```
A 인테이크★ → B 백워드설계 → C★ 리서치강화 → D 시간척추 → E 콘텐츠 → [E-gate] → F 산출물 → G 3중검증
   │(확장옵션 수집)                                              (HR-F2 1차)                        │
   │                                                                                                │
   └─ 옵션 OFF → A~H만 실행, 갈래 α·β 생략 ──────────────────────────────────────────────────────┐  │
                                                                                                 │  │
                                              ┌──────────────────────────────────────────────────┴──┤ (옵션 ON 시 병렬)
                                              │                                                      │
                                  ┌───────────▼───────────┐                  ┌─────────────────────▼────────────────┐
                                  │ 갈래 α — NotebookLM     │                  │ 갈래 β — 홍보                          │
                                  │ I. NLM 자료 업로드       │                  │ K. 홍보 카드뉴스                       │
                                  │ J. NLM 요약보고서        │                  │ L. SNS 홍보 문구 (선택 채널) [blocked]   │
                                  └───────────┬───────────┘                  └─────────────────────┬────────────────┘
                                              └─────────────────────┬─────────────────────────────┘
                                                                    ▼
                                              H 전달 (강의패키지 + 선택된 보고서/홍보 일괄)
```

- **Phase A에서 확장 옵션 수집**(F3): NLM 보고서 / 카드뉴스 / SNS 채널(페북·인스타·블로그)을 개별 선택. 선택 안 한 갈래·채널은 실행하지 않는다.
- 갈래 α는 `nlm` 섹션에만, 갈래 β는 `promo` 섹션에만 쓴다 → 동시 실행 충돌 없음.
- 갈래 β 내부: L(SNS)은 K(카드뉴스)의 인스타 이미지에 의존 → K 선행.
- 갈래 α 내부: J(보고서)는 I(업로드)에 의존 → I 선행. **J의 정확도는 업로드된 강의 콘텐츠 정확도에 종속.**
- **[E-gate]**: Phase E 종료 시 HR-F2(orphan claim)를 1차 검사 → 위반 시 E 재작업. H는 최종 백스톱(F5).

---

## 4. 핵심 기능

### 4-A★. Phase A 확장 — 옵션 수집 (F3)

기존 인테이크에 더해 **확장 옵션**을 수집한다 (AskUserQuestion 1문항, 복수 선택):

- [ ] NotebookLM 요약보고서 생성
- [ ] 홍보 카드뉴스 제작
- [ ] SNS 홍보 문구 — 페이스북 / 인스타그램 / 블로그 (개별 선택)

수집 결과는 `SOT.intake.extensions`에 기록. 미선택 시 A~H만 실행.

### 4-C★. Phase C 리서치 강화

**현재**: 5축 병렬 서브에이전트(통계·사례·FAQ·반론·인용) → `SOT.research`

**강화 3종**:

| 강화 | 내용 |
|------|------|
| **축 확대** | 추가 축: 최신 트렌드 · 전문가 의견 · 시각자료/도표 소스 (총 ~8축) |
| **품질·심도** | 축당 웹서치 횟수↑, 출처 신뢰도 필터, 1차 자료 우선, **인용 출처 URL 명시** |
| **교차검증** | 신규 **fact-checker 서브에이전트** — claim-by-claim, 원문 실독, 인용문+URL 제시, 미검증은 `UNVERIFIED` |

**검증 규율 (CRITICAL)**:
- 검증자는 콘텐츠 생성자와 **분리된 별도 서브에이전트**다 (자가검증 금지 / R5).
- 신규 축(트렌드·전문가의견)은 환각 위험이 높으므로 **검증 강도를 비례 상향**한다.
- **미검증 처리 단일 정책(F2)**: `verified=false` evidence는 **Phase E 콘텐츠에 사실로 진입 금지(차단)**. 교육상 불가피하면 본문에 "미확인" 프레이밍으로만 쓰되 하중 주장으로 삼지 않는다. HR-F1과 동일.

**SOT 변경** — `research` 섹션:
```yaml
research:
  axes: [statistics, cases, faq, counterarguments, citations, trends, expert_opinions, visuals]
  evidence:
    - id: "ev-001"
      axis: "statistics"
      claim: "..."
      source_url: "https://..."        # 필수
      source_quote: "원문 인용"          # fact-checker가 실독 후 기록
      reliability: "high|medium|low"
      verified: true                     # fact-checker 통과 여부
      verification_note: "..."
```

### 4-E. Phase E 콘텐츠 + 검증 게이트 (F5)

콘텐츠 저작은 기존대로. **Phase E 종료 시점에 HR-F2(orphan claim 역참조)를 1차 검사**한다. 위반(출처 필요 사실주장이 evidence에 역참조되지 않음) 시 E를 재작업한 뒤에야 F로 진행. H는 최종 백스톱이며, E-gate가 1차 방어선이다.

### 4-I. Phase I — NotebookLM 자료 업로드 (갈래 α, 옵션)

- **선행조건**: `intake.extensions.nlm_report == true`
- **읽기 SOT**: `artifacts`, `content` / **출력**: `nlm`(notebook_id, source_ids)
- **도구**: NLM (`nlm` CLI 우선 — §7 참조)
- **절차**:
  1. 인증 선제(`nlm login` 상태 확인, 만료 시 안내)
  2. 노트북 생성/선택 (강의명 기반)
  3. **업로드용 마크다운 번들 생성** — docx는 NLM 업로드 불가(R2). `SOT.content`(검증 통과분) + 핵심 산출물을 `.md`로 추출
  4. `nlm source add` 각 자료 → 인덱싱 대기(5~30초)
  5. `SOT.nlm`에 notebook_id·source_ids 기록
- **업로드 대상**: 검증 통과(`verified=true`)한 콘텐츠 기반 자료만. 미검증 자료 업로드 금지.

### 4-J. Phase J — NotebookLM 요약보고서 (갈래 α, 옵션)

- **읽기 SOT**: `nlm.notebook_id` / **출력**: `nlm.report`
- **도구 (검증됨)**: `nlm report create`(보고서 생성) → `nlm studio status`(완료 폴링) → `nlm download report`(Markdown 저장). CLI 서브명령 실재 확인(v0.5.27).
- **산출물**: `output/{강의명}/nlm-요약보고서.md`
- **폴백**: CLI 경로 불가 시 → `ask_question` 종합 합성으로 대체하되, **"NotebookLM 스튜디오 정식 보고서가 아닌 합성 요약"임을 사용자에게 명시.**
- **진실성 주의(R4)**: 보고서는 업로드 자료만 요약한다. 상류 검증이 진실성의 근거이며, 보고서는 안전망이 아니다.

### 4-K. Phase K — 홍보 카드뉴스 (갈래 β, 옵션, 신규 모듈)

- **선행조건**: `intake.extensions.cardnews == true`
- **읽기 SOT**: `meta`·`intake`·`design`·`content` (검증된 부분) / **출력**: `promo.cardnews`
- **도구**: 신설 모듈 `modules/phase-k-promo-cardnews/` — HTML 템플릿 + Puppeteer 1080×1080 캡처
- **디자인 방향 (F7, anti-template)**: sns-cardnews는 교회 설교 전용 템플릿이므로 **재사용하지 않고**, 강의 홍보 전용 디자인 토큰·템플릿을 신규 정의. 명확한 위계(강의명 대비), 채널(인스타 1080²) 최적화, 신청 CTA 강조. 기성 템플릿 느낌 회피.
- **카드 구조** (홍보·마케팅 목적, 복음비트 게이트 없음):
  1. 표지 — 강의명 + 일시 (← `meta`)
  2. 문제제기 — 타깃의 고민 (← `intake`)
  3. 강의가 주는 것 — `design.outcomes`를 베네핏으로 변환
  4. 구성/강사 — 모듈·시간 구성
  5. 신청 CTA — 신청처 (← `meta`)
- **산출물**: `slides.md`, `slide-preview.html`, `slide-1~N.png`
- **사실 제한(HR-F3/F4)**: 베네핏 문구는 `design.outcomes` 또는 검증 리서치에 한정. 효과 단언·수치 날조 금지.

### 4-L. Phase L — SNS 홍보 문구 (갈래 β, 옵션)

- **선행조건**: `intake.extensions.sns.*` 중 선택된 채널만 실행
- **읽기 SOT**: `meta`·`design`·`promo.cardnews` / **출력**: `promo.copy.{facebook,instagram,blog}`
- **채널별 맞춤**:
  | 채널 | 엔진 | 산출물 |
  |------|------|--------|
  | 페이스북 | `writing-workflow` **참조파일 재사용**(F6) | 스토리텔링형 홍보 포스트 |
  | 인스타그램 | K의 카드뉴스 이미지 + 캡션 생성 | 캡션 300자 이내 + 해시태그 |
  | 블로그 | `writing-workflow` **참조파일 재사용**(F6) | 장문 홍보 글(소개+가치+신청) |
- **엔진 계약(F6)**: `writing-workflow`는 대화형 5단계 스킬이라 autopilot에서 단계별 인터랙션과 충돌한다. 따라서 스킬을 대화형으로 호출하지 않고, 그 **참조파일**(`writing-principles.md`·`hongstyle.md`·`tone-guide.md`)을 로드해 채널·톤·길이 파라미터로 **1패스 생성**한 뒤 사용자 검토 게이트로 넘긴다.
- **완료 시**: `status: blocked` — **Hook(사용자 홍보 문구 확인)**. 대외 발행물이므로 사람 검토 필수.

### 4-H. Phase H — 전달 (확장)

8종 강의 패키지(docx×7 + pptx×1) + **(선택 시) NLM 요약보고서** + **(선택 시) 홍보 카드뉴스 PNG** + **(선택 시) SNS 채널 문구** 일괄 링크·요약. 확장 산출물(NLM보고서·카드뉴스·SNS)은 강의 패키지와 **별개 opt-in**으로 구분된다.
- **의존성(F8)**: 갈래 β를 선택한 경우, H는 **L의 사람 검토 게이트 통과 후** 진행한다. 즉 홍보 옵션 ON이면 autopilot이 사람 승인 없이 H까지 완주하지 않는다(의도된 게이트).

---

## 5. 진실성 Hard Rules (신규)

기존 HR 1~6은 시간·구조만 검사하고 **사실 정확성을 검사하지 않는다.** 다음을 추가한다.

| # | 룰 | 검증 대상 정의 | 측정 방법 | 위반 시 |
|---|----|----------------|----------|---------|
| **HR-F1** | research evidence에 `verified=true` + `source_url` 존재 | research.evidence 전체 | 스키마 스캔 | 미검증 evidence는 content 사실 진입 차단 |
| **HR-F2** | **출처 필요 사실주장**이 research `evidence_id`로 역참조 | content 중 *통계·고유수치·인용·검증 가능한 사실 단언*만. **일반상식·교육적 서술·비유·강사 추론은 제외** (화이트리스트) | ① 주장 분류 에이전트가 "출처 필요 사실주장" 추출 → ② 각 주장을 evidence와 매칭. 분류·매칭자는 **생성과 분리된 별도 에이전트** | orphan claim 1건↑ → E-gate 차단 |
| **HR-F3** | promo 사실주장 → 검증 리서치/`meta` 한정, 일시·장소·신청처 정합 | promo.cardnews + promo.copy | promo 파싱 vs meta/verified research | 불일치 → 차단 |
| **HR-F4** | 조작된 사회적 증거 금지 (가짜 후기·수강생수·"검증된 효과" 단언) | promo 전체 | 금지패턴 스캔 | 탐지 → 차단 |

> **HR-F2 집행 메커니즘(F1)**: "모든 문장"이 아니라 *출처 필요 사실주장*만 대상. 일반상식("물은 100도에 끓는다")은 화이트리스트로 제외. 분류·검증은 콘텐츠 생성자와 분리된 에이전트가 수행(자가검증 맹점 회피).
> **집행 시점(F5)**: HR-F1/F2는 **Phase E 종료 게이트**에서 1차, **Phase H 진입 게이트**에서 최종. HR-F3/F4는 Phase L 종료 + H 진입에서 검사. 1건이라도 위반 시 해당 게이트 차단.

---

## 6. SOT 스키마 변경 & 상태 모델

### 6-1. 신규/변경 섹션

```yaml
intake:
  extensions:                 # F3 opt-in
    nlm_report: false
    cardnews: false
    sns: { facebook: false, instagram: false, blog: false }
research:                     # 4-C★ 참조 (축·검증 필드 확장)
nlm:                          # 갈래 α (optional)
  notebook_id: ""
  source_ids: []
  report: { artifact_id: "", format: "Briefing Doc", local_path: "" }
  status: ""
promo:                        # 갈래 β (optional)
  cardnews: { slides_path: "", png_paths: [], status: "" }
  copy: { facebook: "", instagram: "", blog: "" }
  status: ""
```

- `nlm`·`promo`는 schema `required[]`에 **넣지 않는다**(F3 opt-in). 선택 시에만 채워짐.

### 6-2. 병렬 분기 상태 모델 (F4)

기존 `meta.status` 단일 선형 enum(phase_a~h)은 병렬 갈래를 추적 못 한다. → **분기별 독립 status 필드** 도입:

```yaml
meta:
  status: ""                  # 기존 — 메인 체인(A~H) 상태
  branch_status:              # 신규 — 갈래별 독립 추적
    nlm: "skipped|i_running|i_complete|j_running|j_complete|error"
    promo: "skipped|k_running|k_complete|l_running|l_blocked|l_complete|error"
```

H는 `branch_status.*`가 모두 `complete` 또는 `skipped`일 때 진입(β가 complete이려면 L 사람게이트 통과).

---

## 7. 의존성 & 기술 리스크

| 리스크 | 상세 | 대응 | 상태 |
|--------|------|------|------|
| **R1: NLM 보고서 도구** | 세션 연결 서버 `mcp__notebooklm__`에 `studio_create` 없음 | **`nlm` CLI** 사용 — `nlm report create` + `nlm studio status` + `nlm download report` 서브명령 실재 확인(v0.5.27) | ✅ 검증됨 |
| **R2: docx 업로드 불가** | NLM source는 텍스트·URL만 | Phase I에서 md 번들 변환 | 설계 반영 |
| **R3: writing-workflow 대화형** | 5단계 인터랙티브 스킬, autopilot 충돌 | 스킬 대화 호출 대신 **참조파일 재사용**(F6) | 설계 반영 |
| **R4: grounding≠진실** | NLM 보고서가 상류 오류 반복 | 진실성은 C~F 게이트로 보장, 보고서는 안전망 아님 명시 | 설계 반영 |
| **R5: 자가검증 맹점** | 동일 모델 write=review | fact-checker·HR-F2 분류기를 별도 에이전트 + 원문 실독 강제 | 설계 반영 |
| **R6: HR-F2 집행 난도** | "사실주장" 기계 식별 곤란 | *출처 필요 사실주장*으로 한정 + 일반상식 화이트리스트 + 분류 에이전트(F1) | 설계 반영 |

---

## 8. 에러 케이스 (신규 Phase)

### 8-C★. 리서치 검증 에러
- 웹서치 결과 0건 → 해당 축 스킵, 보고. 전 축 0건 → 사용자에게 주제 재확인
- fact-checker가 출처 못 찾음 → 해당 evidence `UNVERIFIED`, content 사실 진입 차단
- 출처 URL 접근 불가 → `reliability=low`, 가능하면 대체 출처 탐색

### 8-E. 콘텐츠 검증 게이트 에러 (F5)
- HR-F2 orphan claim 탐지 → E 재작업 트리거. 재작업 3회 실패 시 해당 주장 제거 또는 "미확인" 라벨 후 보고

### 8-I. NLM 업로드 에러
- 인증 만료 → `nlm login` 안내 후 재시도
- 업로드 자료 0건(검증 통과 콘텐츠 없음) → 중단, 상류 검증 재확인 요청
- 인덱싱 타임아웃 → 재시도 1회, 실패 시 부분 진행 + 보고

### 8-J. NLM 보고서 에러
- `nlm report create` 가용성 검증 실패 → 폴백(`ask_question`) + 명시 고지
- 보고서 생성 실패 → 소스 수·크기 확인 후 재시도 1회
- 다운로드 실패 → 경로·권한 확인 후 재시도

### 8-K. 카드뉴스 에러
- Puppeteer 캡처 실패 → HTML 미리보기만 제공 + 보고
- `design.outcomes` 비어있음 → 카드 3장 생성 불가 → 상류 확인

### 8-L. SNS 문구 에러
- 참조파일 로드 실패 → 내장 폴백 템플릿으로 1차 생성 + 보고
- HR-F3/F4 위반(meta 불일치·날조) → 차단, 재생성

---

## 9. 빌드(Harness) 계획 개요

phases 1~3은 완료 상태. 신규 빌드 Phase **`6-modules-promo-nlm`** 추가 (TDV 규율: validator 먼저 → 모듈):

1. SOT 스키마 갱신 (`intake.extensions`·`research` 확장 + `nlm`·`promo` optional + `meta.branch_status`)
2. `phase-a` 보강 (확장 옵션 수집), `phase-c` 보강 (축 확대 + fact-checker), `phase-e` 보강 (E-gate)
3. 신규 모듈 4종: `phase-i-nlm-upload`, `phase-j-nlm-report`, `phase-k-promo-cardnews`, `phase-l-sns-copy` + 각 `examples/`
4. 진실성 검증 스크립트: `verify_truth_rules.py`(HR-F1~F4) + 주장 분류 에이전트 프롬프트
5. 어댑터: `nlm` CLI 래퍼, writing-workflow 참조파일 로더, 카드뉴스 HTML 템플릿·디자인 토큰

---

## 10. MVP 제외 사항

- NLM 오디오·비디오·슬라이드 등 보고서 외 아티팩트 — 향후
- 인스타·페북·블로그 외 SNS(스레드·X·링크드인) — 향후
- 카드뉴스 디자인 A/B 테스트, 홍보 성과 추적 — 범위 외

---

## 11. 성공 지표

- 강의안·홍보물 orphan claim **0건** (HR-F2)
- (선택 시) NLM 요약보고서 로컬 저장 성공률
- 홍보물 meta 정합률 **100%**, 날조 사회적 증거 **0건** (HR-F3/F4)
- opt-in 정확성: 미선택 갈래·채널 미실행률 100%
