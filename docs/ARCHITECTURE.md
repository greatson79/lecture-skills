# ARCHITECTURE: lecture-design-v2-modular

## 1. 전체 구조

### 빌드 vs 런타임 구분 (핵심)

| 경로 | 역할 | 누가 씀 |
|------|------|--------|
| `phases/` | 빌드 작업 단위 | Harness execute.py + Claude Code |
| `scripts/validators/` | 빌드 검증 도구 | Stop hook, AC, 개발자 |
| `skill/` | **최종 산출물 (스킬 본체)** | 빌드 단계에서 누적, 배포 대상 |
| `output/` | **스킬 런타임 산출물** | 빌드 단계: 비어있음. 배포 후: 강의 패키지 |

### 디렉토리 전체 구조

```
lecture_skill_build/
├── CLAUDE.md                          # 프로젝트 전역 CRITICAL 규칙 (변하지 않는 것만)
├── docs/
│   ├── PRD.md                         # 제품 요구사항
│   ├── ARCHITECTURE.md                # (이 파일) 구조 상세
│   ├── ADR.md                         # 아키텍처 결정 기록
│   └── SKILL_DESIGN.md                # 8 Phase 상세 설계
├── .claude/
│   ├── settings.json                  # Stop hook + PreToolUse 안전장치
│   └── commands/
│       ├── harness.md                 # /harness 워크플로우
│       └── review.md                  # /review 체크리스트
├── phases/                            # 빌드 작업 단위
│   ├── index.json                     # 전체 phase 인덱스 + 상태
│   ├── 0-foundation/
│   │   ├── CLAUDE.md                  # Phase 0 컨텍스트 (지금 만들 것, 접근 범위)
│   │   ├── index.json
│   │   ├── step0.md                   # sot-schema
│   │   ├── step1.md                   # verify-scripts
│   │   ├── step2.md                   # skill-md-skeleton
│   │   └── step3.md                   # module-contract-template
│   ├── 1-modules-core/
│   │   ├── CLAUDE.md
│   │   ├── index.json
│   │   └── step{0-3}.md               # phase-a ~ phase-d 모듈
│   ├── 2-modules-content/
│   │   ├── CLAUDE.md
│   │   └── step{0-1}.md               # phase-e, phase-f 모듈
│   ├── 3-modules-validation/
│   │   ├── CLAUDE.md
│   │   └── step{0-2}.md               # phase-g (g1/g2/g3), phase-h 모듈
│   ├── 4-e2e-test/
│   │   ├── CLAUDE.md
│   │   └── step{0-1}.md               # E2E 테스트 실행
│   └── 5-deploy/
│       ├── CLAUDE.md
│       └── step{0-1}.md               # 패키징 + 설치 가이드
├── scripts/
│   ├── execute.py                     # Harness 실행기
│   ├── test_execute.py
│   └── validators/
│       ├── __init__.py
│       ├── sot_validate.py            # SOT 스키마 + cross-reference 검증
│       ├── md_lint.py                 # 마크다운 유효성·내부 링크
│       ├── verify_hard_rules.py       # Hard Rule 6개 검증
│       ├── module_contract_check.py   # reads/writes 선언 정합성
│       └── tests/
│           ├── __init__.py
│           └── test_smoke.py
├── skill/                             # ★ 빌드 산출물 (스킬 본체)
│   ├── SKILL.md                       # 스킬 진입점 — Claude가 첫 번째로 읽는 파일
│   ├── sot/
│   │   ├── schema.yml                 # SOT JSON Schema (draft-07)
│   │   ├── example.yml                # 완성된 예시 SOT (GA4 90분 워크숍)
│   │   └── README.md                  # SOT 사용 규율
│   ├── modules/
│   │   ├── _module-contract.md        # 모듈 계약 템플릿
│   │   ├── _orchestrator/
│   │   │   └── README.md              # 상태 전이 + 에이전트 소환 로직
│   │   ├── phase-a-intake/
│   │   │   ├── README.md              # 모듈 계약 + 실행 지침
│   │   │   └── examples/
│   │   ├── phase-b-design/
│   │   │   ├── README.md
│   │   │   └── examples/
│   │   ├── phase-c-research/
│   │   │   ├── README.md
│   │   │   ├── agent-prompt.md        # 리서치 서브에이전트 브리핑
│   │   │   └── examples/
│   │   ├── phase-d-spine/
│   │   │   ├── README.md
│   │   │   ├── references/
│   │   │   │   └── time-budgeting.md  # 시간 분배 패턴 (60/90/240/480분)
│   │   │   └── examples/
│   │   ├── phase-e-content/
│   │   │   ├── README.md
│   │   │   ├── script-template.md     # 슬라이드별 스크립트 작성 기준
│   │   │   └── examples/
│   │   ├── phase-f-artifacts/
│   │   │   ├── README.md
│   │   │   ├── docx-builder.md        # 교안·핸드아웃·워크시트·큐시트·Q&A·준비가이드 생성 지침
│   │   │   ├── pptx-builder.md        # 슬라이드 생성 지침
│   │   │   └── examples/
│   │   ├── phase-g-validate/
│   │   │   ├── README.md
│   │   │   ├── hard-rules.md          # 6개 Hard Rule 상세
│   │   │   ├── instructor-prompt.md   # G2 교수자 워크스루 에이전트 브리핑
│   │   │   ├── learner-prompt.md      # G3 학습자 워크스루 에이전트 브리핑
│   │   │   ├── persona-design.md      # 동적 페르소나 결정 절차
│   │   │   └── examples/
│   │   └── phase-h-deliver/
│   │       ├── README.md
│   │       └── examples/
│   └── scripts/                       # 런타임 검증 스크립트 (validators 일부 복사)
│       └── verify_hard_rules.py
└── output/                            # ★ 스킬 런타임 산출물
    └── {YYYY-MM-slug}/
        ├── lecture-sot.yml
        ├── 교안.docx
        ├── 큐시트.docx
        ├── qa-guide.docx
        ├── prep-guide.docx
        ├── 슬라이드.pptx
        ├── 핸드아웃.docx
        ├── 워크시트.docx
        └── 복습과제.docx
```

---

## 2. 각 Phase별 CLAUDE.md 역할

Claude Code는 CLAUDE.md를 계층적으로 읽는다. 루트 CLAUDE.md는 항상 로드되고, 하위 폴더 CLAUDE.md는 해당 폴더 작업 시 추가 로드된다.

| 파일 | 담는 내용 | 담지 않는 내용 |
|------|----------|--------------|
| 루트 `CLAUDE.md` | 불변 원칙 (SOT 우선, 모듈 독립성, 예시 동반) + 명령어 + 경로 규칙 | Phase별 상세 지침 |
| `phases/{n}/CLAUDE.md` | 이 Phase에서 만들 것 + 접근 가능한 SOT 섹션 + 금지 사항 | 다른 Phase 내용 |
| `skill/` 하위 파일들 | 런타임 동작 지침 | 빌드 방법 |

---

## 3. SOT 스키마 상세

### 최상위 섹션 및 소유 Phase

```yaml
meta:        # Orchestrator 관리 — status, 강의명, 시간
intake:      # Phase A 소유 — 대상·시간·포맷·제약
design:      # Phase B 소유 — 학습목표·평가·교수전략
research:    # Phase C 소유 — 증거팩
spine:       # Phase D 소유 — 시간 블록
content:     # Phase E 소유 — 슬라이드·활동 콘텐츠
artifacts:   # Phase F 소유 — 파일 경로 (7종)
validation:  # Phase G 소유 — Hard Rules + G2/G3 결과
```

### SOT 상태 전이

```
phase_a_ready
  → [Phase A 실행] → phase_a_complete → [Hook 1 blocked]
  → [사용자 합의] → phase_b_ready
  → [Phase B] → phase_b_complete → [Hook 2 blocked]
  → [사용자 합의] → phase_c_ready
  → [Phase C 에이전트] → phase_c_complete → phase_d_ready
  → [Phase D] → phase_d_complete → [Hook 3 blocked]
  → [사용자 합의] → phase_e_ready
  → [Phase E] → phase_e_complete → phase_f_ready
  → [Phase F] → phase_f_complete → phase_g_ready
  → [Phase G1] → [G2 || G3 병렬] → phase_g_complete → [Hook 4 blocked]
  → [사용자 확인] → phase_h_ready
  → [Phase H] → phase_h_complete
```

### 재실행 시 Invalidate 규칙

| 재실행 Phase | Invalidate 섹션 | 후속 Phase 재실행 필요 |
|------------|----------------|---------------------|
| A | intake | B, C, D, E, F, G, H |
| B | design | C(부분), D, E, F, G, H |
| C | research | E(부분), F, G |
| D | spine | E, F, G, H |
| E | content | F, G, H |
| F | artifacts | G(G1), H |
| G | validation | H |

---

## 4. 멀티에이전트 구조 (Teammate 기반)

### 에이전트 역할 및 병렬/직렬 결정

```
Orchestrator (메인 Claude)
│
├── Phase A: 직렬 — 사용자 대화 필요
├── Phase B: 직렬 — A 완료 필요
│
├── Phase C: 병렬 5개 서브에이전트 ──────────────────────┐
│   ├── Agent-통계    (WebSearch × 2-3)                  │
│   ├── Agent-사례    (WebSearch × 2-3)                  │
│   ├── Agent-FAQ     (WebSearch × 2-3)                  │ 모두 SOT.research에 씀
│   ├── Agent-반론    (WebSearch × 2-3)                  │
│   └── Agent-인용    (WebSearch × 2-3)                  │
│                                                        ┘
├── Phase D: 직렬 — B+C 결과 필요
├── Phase E: 직렬 강제 — 톤·용어 일관성
├── Phase F: 직렬 — SOT → docx × 6 → pptx 순차
│
└── Phase G:
    ├── G1: 직렬 — F 완료 후
    └── G2 || G3: 병렬 2개 서브에이전트 ─────────────────┐
        ├── Agent-교수자 (교안·큐시트만 수신)              │ SOT.validation에 씀
        └── Agent-학습자 (슬라이드·워크시트만 수신)        │
                                                          ┘
```

### 에이전트 간 정보 교환 방법

**SOT가 공유 메모리**다. 에이전트 간 직접 통신 없음.

```
Phase C 에이전트 → SOT.research 씀
Phase E (Orchestrator) → SOT.research 읽고 SOT.content 씀
Phase G 에이전트 → SOT 전체 읽기 금지 (교안·큐시트만 수신)
```

### 에이전트 격리 원칙

| 에이전트 | 받는 자료 | 받지 않는 자료 |
|---------|----------|--------------|
| Phase C 리서치 에이전트 | 주제·대상·학습목표 | SOT 원본 |
| G2 교수자 워크스루 에이전트 | 교안.docx, 큐시트.docx | SOT, 설계 노트, 리서치 |
| G3 학습자 워크스루 에이전트 | 슬라이드.pptx, 핸드아웃.docx, 워크시트.docx | 교안, 큐시트, 설계 노트 |

격리 이유: G2·G3는 "저자 시점"을 제거하기 위함. 모든 설계 의도를 알면 실제 강의자·학습자 경험을 시뮬레이션할 수 없다.

---

## 5. 모듈 계약 (Module Contract)

모든 `skill/modules/{phase}/README.md`는 최상단에 다음 YAML 블록을 포함한다:

```yaml
---
module_id: phase-b-design
prerequisite_status: phase_a_complete
reads_sot: [meta, intake]
writes_sot: [design]
invokes_agents: []                      # 서브에이전트 사용 시 명시
parallel_execution: false               # 병렬 실행 여부
hooks: [hook_2_design_confirm]
on_complete: phase_b_complete
on_error: phase_b_error
on_blocked: phase_b_blocked
---
```

`module_contract_check.py`가 다음을 검증한다:
- 필수 키 모두 존재
- `reads_sot`/`writes_sot` 값이 `schema.yml` 섹션명과 일치
- `prerequisite_status`가 유효한 status enum 값
- `on_complete`/`on_error`/`on_blocked` 모두 존재

---

## 6. 데이터 흐름 (런타임 전체)

```
사용자 요청 ("GA4 마케팅팀 90분 강의 만들어줘")
  ↓
SKILL.md 읽고 Orchestrator 진입
  ↓
Phase A: AskUserQuestion × 1-2회 → SOT.intake 작성
  ↓ [Hook 1 blocked — 사용자 인테이크 카드 확인]
Phase B: Bloom 설계 → SOT.design 작성
  ↓ [Hook 2 blocked — 사용자 학습목표·평가 확인]
Phase C: 5개 서브에이전트 병렬 → SOT.research 작성
  ↓
Phase D: 시간 척추 설계 → SOT.spine 작성 → Hard Rule 1 검증
  ↓ [Hook 3 blocked — 사용자 큐시트 골격 확인]
Phase E: 슬라이드별 완전 스크립트 작성 (직렬) → SOT.content 작성
  ↓
Phase F: SOT.content → docx × 6 (교안·큐시트·Q&A·준비가이드·핸드아웃·워크시트·복습과제) + pptx × 1
         SOT.artifacts 갱신
  ↓
Phase G:
  G1: verify_hard_rules.py → SOT.validation.hard_rules
  G2 || G3: 에이전트 병렬 → SOT.validation.g2_instructor + SOT.validation.g3_learner
  ↓ [Hook 4 blocked — 사용자 검증 결과 확인]
Phase H: 7종 파일 링크 + 요약 → 종료
```

---

## 7. Hard Rules 6개

| # | 룰 | 측정 방법 | 실패 시 |
|---|----|---------|---------| 
| 1 | 시간 합계 = total_min ± 5 | SOT.spine.blocks 합산 | Phase D 재조정 |
| 2 | 모든 outcome → slide ≥1 + assessment ≥1 | SOT.design 매핑 | Phase B 또는 E 재작업 |
| 3 | 슬라이드 body 불릿 ≤ 7 | SOT.content.slides 파싱 | Phase E 인라인 축소 |
| 4 | 모든 activity에 5요소 (goal, duration_min, materials, steps, contingency) | SOT.content.activities | Phase E 인라인 보완 |
| 5 | 핵심 용어 5종 문서 일치 | 7종 파일 파싱 vs SOT 용어장 | Phase F 재생성 |
| 6 | activity duration에 ×1.2 버퍼 반영 | raw_min vs duration_min 비교 | Phase E 재조정 |

---

## 8. 에러 상태 처리 전략

### 상태 코드

| 상태 | 의미 | 다음 액션 |
|------|------|----------|
| `pending` | 미실행 | execute.py가 실행 |
| `in_progress` | 실행 중 | 대기 |
| `completed` | 성공 | 다음 step 진행 |
| `blocked` | 사용자 합의 필요 | 사용자가 SOT 검토 후 `pending`으로 변경 |
| `rejected` | 사용자가 게이트에서 거부 | 해당 Phase 재실행 |
| `error` | 3회 재시도 실패 | 에러 메시지 확인 후 수동 개입 |

### 재시도 전략

- 자동 재시도: 최대 3회 (execute.py 네이티브)
- 재시도 간격: 즉시 (sleep 없음)
- 3회 실패 시: `error` 상태 + `error_message` + `failed_at` 기록
- 사용자 개입 필요 상황: `blocked` 상태 + `blocked_reason` 기록

### 멱등성 보장

- 동일 Phase 재실행 시: SOT 해당 섹션 자동 invalidate 후 덮어쓰기
- 산출물 파일 재생성 시: 기존 파일 백업 후 새 파일 생성 (`{파일명}.bak`)
- SOT 재작성 시: 이전 상태 `meta.previous_status`에 기록

---

## 9. 패키지 의존성

### 빌드 시

```
pyyaml>=6.0
jsonschema>=4.0
pytest>=7.0
python-docx>=1.0
python-pptx>=0.6
```

### 런타임 (스킬 실행 시)

```
python-docx>=1.0    # 6종 docx 생성
python-pptx>=0.6    # 슬라이드 생성
pyyaml>=6.0         # SOT 읽기/쓰기
```

### 폰트 (산출물 품질)

- 한글: Pretendard (1순위) → 나눔고딕 (2순위) → 맑은 고딕 (fallback)
- 영문: Inter → Helvetica
- 폰트 미설치 시: fallback으로 자동 대체, 경고 메시지 출력

---

## 10. 빌드 Phase별 CLAUDE.md 요약

각 `phases/{n}/CLAUDE.md`가 담아야 할 내용:

```
phases/0-foundation/CLAUDE.md:
  - 지금 만들 것: schema.yml, sot_validate.py, SKILL.md 골격, 모듈 계약 템플릿
  - 접근 가능 SOT 섹션: 없음 (SOT를 만드는 단계)
  - 금지: skill/ 외 수정

phases/1-modules-core/CLAUDE.md:
  - 지금 만들 것: phase-a ~ phase-d 모듈 README + examples
  - 접근 가능 SOT: meta, intake, design, research, spine
  - 금지: content, artifacts, validation 섹션 수정

phases/2-modules-content/CLAUDE.md:
  - 지금 만들 것: phase-e, phase-f 모듈
  - 접근 가능 SOT: meta, spine, research, content, artifacts
  - 금지: design, intake 수정

phases/3-modules-validation/CLAUDE.md:
  - 지금 만들 것: phase-g, phase-h 모듈 + 에이전트 프롬프트
  - 접근 가능 SOT: 전체 읽기 + validation 쓰기
  - 금지: content 이전 섹션 수정

phases/4-e2e-test/CLAUDE.md:
  - 지금 할 것: GA4 90분 워크숍으로 스킬 전체 실행
  - 성공 기준: 6개 Hard Rules 통과 + 7종 파일 생성

phases/5-deploy/CLAUDE.md:
  - 지금 할 것: skill/ 폴더 정리 + 설치 가이드 + 버전 태그
```
