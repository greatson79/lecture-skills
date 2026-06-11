# Architecture (확장): lecture-design-v2-modular

> PRD v2 + USERFLOW 기준. 확장된 런타임 스킬과 빌드 Harness의 구조·데이터 흐름·모듈 경계.
> 작성일: 2026-06-11

---

## 1. 시스템 개요 — 2겹 구조

```
① 빌드 Harness (phases/0~6 + execute.py)        ② 런타임 스킬 (skill/)
   "스킬을 만드는 공장"                    ──build──▶   "강의 패키지를 찍어내는 기계"
   TDV 규율, validator 우선                              SOT 단일 진실, opt-in 갈래
```

본 문서는 주로 ②(런타임 스킬 구조)를 다루고, §7에서 ①(빌드) 구조를 기술한다.

---

## 2. 모듈 맵 (런타임)

```
skill/
├── SKILL.md                         # 진입점 — 워크플로우 + opt-in 분기 규약
├── sot/
│   ├── schema.yml                   # SOT 스키마 (+ intake.extensions, research확장, nlm, promo, meta.branch_status)
│   └── README.md
├── modules/
│   ├── phase-a-intake/              # ★ 확장 옵션 수집 추가
│   ├── phase-b-design/
│   ├── phase-c-research/            # ★ 8축 + fact-checker
│   │   ├── agent-prompt.md          #   (축 확장)
│   │   └── factcheck-prompt.md      #   (신규 — 적대적 검증자)
│   ├── phase-d-spine/
│   ├── phase-e-content/             # ★ E-gate (HR-F2 1차)
│   ├── phase-f-artifacts/           #   (+ 출처 노트 삽입)
│   ├── phase-g-validate/
│   ├── phase-i-nlm-upload/          # 신규 (갈래 α)
│   ├── phase-j-nlm-report/          # 신규 (갈래 α)
│   ├── phase-k-promo-cardnews/      # 신규 (갈래 β)
│   │   ├── template/                #   강의 홍보 전용 HTML/디자인 토큰 (anti-template)
│   │   └── capture.js               #   Puppeteer 1080² 캡처
│   ├── phase-l-sns-copy/            # 신규 (갈래 β)
│   │   └── refs/                    #   writing-workflow 참조파일 로더 대상
│   └── phase-h-deliver/
├── scripts/
│   ├── verify_hard_rules.py         # 기존 HR1~6
│   ├── verify_truth_rules.py        # 신규 HR-F1~F4
│   ├── classify_claims.py           # 신규 — 출처 필요 사실주장 추출 (에이전트 호출 래퍼)
│   ├── nlm_adapter.py               # 신규 — nlm CLI 래퍼 (report/status/download)
│   └── md_bundle.py                 # 신규 — SOT.content → 업로드용 md 번들
└── examples/golden/
```

---

## 3. 데이터 흐름 (SOT 중심)

```
                         ┌─────────────────────────────────────────────┐
                         │            lecture-sot.yml (SOT)             │
                         │  meta · intake(+extensions) · design ·        │
                         │  research · spine · content · artifacts ·     │
                         │  validation · nlm · promo · meta.branch_status│
                         └─────────────────────────────────────────────┘
  쓰기 권한 (writes_sot)              읽기 (reads_sot)
  A → intake, meta                    B ← meta, intake
  B → design                          C ← meta, intake, design
  C → research                        D ← …, research
  D → spine                           E ← …, spine
  E → content                         F ← 전체
  F → artifacts                       G ← 전체
  G → validation                      I ← artifacts, content
  I → nlm                             J ← nlm.notebook_id
  J → nlm.report                      K ← meta, intake, design, content
  K → promo.cardnews                  L ← meta, design, promo.cardnews
  L → promo.copy                      H ← 전체
```

**동시성 안전**: 갈래 α는 `nlm`에만, β는 `promo`에만 쓴다. 같은 섹션 동시 수정 없음 → 병렬 실행 안전(절대기준 2).

---

## 4. 진실성 검증 사슬 (핵심 아키텍처)

```
   웹 ──▶ [C 리서치 8축]
              │ 생성 에이전트 (Generator)
              ▼
        evidence(초안)
              │
              ▼  ◀── ★분리된 검증자 (별도 서브에이전트, 자가검증 금지)
        [fact-checker] 원문 실독 → 인용+URL → verified/UNVERIFIED
              │
        verified=true만 통과 (HR-F1)
              ▼
        SOT.research.evidence
              │
              ▼
        [E 콘텐츠저작] ── 사실주장 생성
              │
              ▼  ◀── ★[E-gate] 분리된 분류기 (classify_claims.py)
        [HR-F2] 출처 필요 사실주장 추출 → evidence 역참조 검사
              │     (일반상식·비유·교육서술 = 화이트리스트 제외)
        orphan 0건 통과
              ▼
        [F 산출물] + 출처 노트
              ▼
        [H 게이트] HR-F1/F2 최종 재검 (백스톱)
```

```
   [K/L 홍보] ── 베네핏·문구 생성
              ▼  ◀── [HR-F3] meta 정합(일시·장소·신청처) + 검증 리서치 한정
              ▼  ◀── [HR-F4] 조작된 사회적 증거 스캔
        통과분만 promo 기록 → Hook 5 사람검토
```

**설계 불변식**:
1. 생성자(Generator) ≠ 검증자(Verifier) — 항상 다른 에이전트 (R5)
2. 검증 대상 = *출처 필요 사실주장*에 한정 — 집행 가능성 확보 (R6/F1)
3. 검증은 전이 지점마다 — C출구·E출구·H입구·L출구 (F5)
4. grounding(NLM)은 검증이 아님 — 진실성은 상류에서 (R4)

---

## 5. NotebookLM 어댑터 (갈래 α)

```
phase-i/j  ──▶  scripts/nlm_adapter.py  ──▶  nlm CLI (v0.5.27)
                      │                         ├ nlm login (auth)
                      │                         ├ nlm notebook create
                      │                         ├ nlm source add (md 번들)
                      │                         ├ nlm report create
                      │                         ├ nlm studio status (폴링)
                      │                         └ nlm download report (md)
                      │
                      └─ 폴백: ask_question 합성 (정식 보고서 아님 고지)
```

- **경로 우선순위**: `nlm` CLI (검증됨) → 폴백 `ask_question`.
- **인증**: 각 단계 시작 전 상태 확인, 만료 시 `nlm login` 안내.
- **docx 처리(R2)**: `md_bundle.py`가 SOT.content(검증 통과분)를 md로 추출해 업로드. docx 직접 업로드 안 함.

---

## 6. 홍보 어댑터 (갈래 β)

```
phase-k (카드뉴스)
   SOT(meta/design/content) ─▶ template/ HTML 렌더 ─▶ capture.js (Puppeteer) ─▶ slide-N.png
                                    └ 강의 홍보 전용 디자인 토큰 (sns-cardnews 미재사용)

phase-l (SNS 문구)
   refs/ ◀── writing-workflow 참조파일 (writing-principles·hongstyle·tone-guide) 로드
   채널 파라미터(톤·길이·목적) ─▶ 1패스 생성 ─▶ promo.copy ─▶ Hook 5
```

- **writing-workflow 비대화 계약(F6)**: 대화형 스킬을 호출하지 않고 참조파일만 로드 → 결정론적 1패스. 일관성·자동화 양립.
- **인스타 캡션**: K의 이미지 메타 + 캡션 생성 (300자 + 해시태그).

---

## 7. 빌드 Harness 구조 (신규 Phase 6)

```
phases/6-modules-promo-nlm/
├── index.json
├── step0.md  SOT 스키마 갱신 (intake.extensions·research·nlm·promo·branch_status)
├── step1.md  phase-a 보강(옵션수집) + phase-c 보강(8축·factcheck) + phase-e(E-gate)
├── step2.md  신규 모듈 I·J (NLM) + nlm_adapter·md_bundle
├── step3.md  신규 모듈 K·L (홍보) + 카드뉴스 템플릿 + writing-workflow 로더
├── step4.md  verify_truth_rules.py (HR-F1~F4) + classify_claims.py
└── step5.md  E2E 재검증 + 배포 게이트 재실행
```

- **TDV 규율**: 각 step은 validator 규칙 먼저 → 통과 모듈 작성.
- **execute.py**: 기존 엔진 재사용 (순차 실행 + 3회 재시도 + 자동 커밋).
- **모듈 독립성 검사**: `module_contract_check.py`로 reads_sot/writes_sot 선언 검증.

---

## 8. 컴포넌트 경계 요약 (단위별 책임)

| 컴포넌트 | 한 일 | 의존 | 인터페이스 |
|----------|-------|------|-----------|
| `classify_claims.py` | content에서 출처필요 사실주장 추출 | 분류 에이전트 | content → claims[] |
| `verify_truth_rules.py` | HR-F1~F4 판정 | SOT, classify_claims | SOT → pass/violations[] |
| `nlm_adapter.py` | NLM CLI 래핑 | nlm CLI | 명령 → 결과/폴백 |
| `md_bundle.py` | 업로드 md 생성 | SOT.content | content → bundle.md |
| `phase-k template` | 카드뉴스 렌더 | Puppeteer | SOT → PNG |
| `phase-l refs loader` | 글쓰기 참조 로드 | writing-workflow refs | params → copy |

각 컴포넌트는 내부 변경이 소비자를 깨지 않도록 SOT/파일 인터페이스로만 소통한다.
