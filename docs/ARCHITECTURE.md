# 아키텍처

## 프로젝트 디렉토리 구조 (Harness 빌드 프로젝트)

```
lecture_skill_build/
├── CLAUDE.md                     # 프로젝트 CRITICAL 규칙
├── docs/                         # 가드레일 — 매 step 프롬프트에 자동 주입
│   ├── PRD.md
│   ├── ARCHITECTURE.md           # (이 파일)
│   ├── ADR.md
│   └── SKILL_DESIGN.md           # 8 phase 상세 설계
├── .claude/
│   ├── settings.json             # Stop hook (validation 실행) + PreToolUse (안전장치)
│   └── commands/
│       ├── harness.md            # /harness 워크플로우
│       └── review.md             # /review 체크리스트
├── phases/                       # 빌드 작업 단위
│   ├── index.json                # 전체 phase 인덱스 + 상태
│   ├── 0-foundation/             # SOT 스키마, 공통 스크립트, SKILL.md 골격
│   ├── 1-modules-core/           # phase A(인테이크)·B(설계)·C(리서치)·D(척추) 모듈
│   ├── 2-modules-content/        # phase E(콘텐츠)·F(산출물) 모듈
│   ├── 3-modules-validation/     # phase G(3중 검증) 모듈
│   ├── 4-e2e-test/               # end-to-end 테스트 (GA4 워크숍 케이스)
│   └── 5-deploy/                 # 스킬 패키징 및 설치 안내
├── scripts/
│   ├── execute.py                # Harness 네이티브 실행기 (원본 그대로)
│   └── validators/
│       ├── sot_validate.py       # SOT 스키마·cross-reference 검증
│       ├── md_lint.py            # 마크다운 유효성·내부 링크 검사
│       ├── verify_hard_rules.py  # Hard Rule 6개 검증
│       ├── module_contract_check.py # 모듈의 reads/writes 선언 정합성
│       └── tests/                # validator 단위 테스트
├── skill/                        # ★ 빌드 산출물 (스킬 본체) — 각 phase에서 누적
│   ├── SKILL.md                  # 진입점 (Phase 0에서 골격)
│   ├── sot/
│   │   ├── schema.yml            # SOT 스키마
│   │   └── example.yml           # 작동 예시
│   ├── modules/                  # 8개 phase 모듈 (lecture 런타임용)
│   │   ├── _module-contract.md
│   │   ├── phase-a-intake/
│   │   ├── phase-b-design/
│   │   ├── phase-c-research/
│   │   ├── phase-d-spine/
│   │   ├── phase-e-content/
│   │   ├── phase-f-artifacts/
│   │   ├── phase-g-validate/
│   │   └── phase-h-deliver/
│   └── scripts/                  # 스킬 런타임 검증 스크립트 (validators의 일부 복사)
└── output/                       # ★ 스킬 런타임 산출물 — 강의별 폴더
    └── {YYYY-MM-slug}/
        ├── lecture-sot.yml
        ├── 교안.docx
        ├── 핸드아웃.docx
        ├── 슬라이드.pptx
        ├── 큐시트.docx
        └── 복습과제.docx
```

## 빌드 vs 런타임 구분 (핵심)

| 경로 | 역할 | 누가 씀 |
|------|------|--------|
| `phases/` | 빌드 작업 단위 | Harness execute.py + Claude Code |
| `scripts/validators/` | 빌드 검증 도구 | Stop hook, AC, 개발자 |
| `skill/` | **최종 산출물 (스킬 본체)** | 빌드 단계에서 누적, 배포 대상 |
| `output/` | **스킬 런타임 산출물** | 빌드 단계: 비어있음. 배포 후: 강의 실행 결과물 |

## SOT 스키마 개요

빌드 시점 SOT(skill 개발용)와 런타임 SOT(강의 생산용)는 **같은 스키마를 쓴다**.
상세 스키마는 `skill/sot/schema.yml`에 정의한다 (Phase 0에서 작성).

런타임 SOT 최상위 섹션:
```yaml
meta:        # 강의 메타데이터 + 워크플로우 진행 상태
intake:      # Phase A 산출물 (대상·시간·포맷·제약)
design:      # Phase B 산출물 (학습목표·평가·교수전략)
research:    # Phase C 산출물 (증거 팩)
spine:       # Phase D 산출물 (시간 척추·블록)
content:     # Phase E 산출물 (슬라이드·활동 콘텐츠)
artifacts:   # Phase F 산출물 (파일 경로)
validation:  # Phase G 산출물 (Hard Rule + G2/G3 결과)
```

## 모듈 계약 (Module Contract)

모든 skill/modules/{phase}/ 는 `README.md` 최상단에 다음 YAML 블록을 포함:
```yaml
---
module_id: phase-b-design
prerequisite_status: phase_a_complete
reads_sot: [meta, intake]
writes_sot: [design]
invokes_skills: []
invokes_agents: []
hooks: [hook_2_design_confirm]
on_complete: status = phase_b_complete
---
```

이 선언이 없거나 선언과 다른 섹션을 쓰면 `module_contract_check.py`가 실패 → step 불통과.

## 데이터 흐름 (런타임)

```
사용자 요청
  → SKILL.md 읽고 Phase A 진입
  → AskUserQuestion으로 인테이크 수집
  → SOT.intake 작성 → hook_1_blocked (사용자 합의)
  → Phase B → SOT.design 작성 → hook_2_blocked
  → Phase C (서브에이전트) → SOT.research 작성
  → Phase D → SOT.spine 작성 → hook_3_blocked
  → Phase E → SOT.content 작성 (직렬)
  → Phase F (docx/pptx 스킬 체이닝) → output/{name}/*.docx, *.pptx 생성 + SOT.artifacts 갱신
  → Phase G:
      G1: verify_hard_rules.py 실행 → SOT.validation.hard_rules
      G2: Agent(instructor-walkthrough) → SOT.validation.g2_instructor
      G3: Agent(learner-walkthrough) → SOT.validation.g3_learner
    → hook_4_blocked (검증 결과 사용자 합의)
  → Phase H → 링크 제공 + 요약
```

## 패턴

- **빌드 시**: Harness phase 단위 실행 (execute.py), 각 step은 독립 Claude 세션
- **런타임**: 스킬이 Cowork에서 호출되어 SOT 기반 순차 진행. 서브에이전트는 Phase C, G2, G3에서만 사용.
- **콘텐츠 생성**: Phase E는 **단일 스레드 직렬**로 작성 (톤·용어 일관성). Phase F는 직렬 스킬 체이닝 (docx → pptx 순차).
- **검증**: 선언적 AC(쉘 커맨드) 통과 → step completed. 실패 시 3회 재시도.

## 상태 관리

- **빌드 상태**: `phases/*/index.json` (Harness 네이티브)
- **런타임 상태**: `output/{name}/lecture-sot.yml` (스킬 본체의 SOT)
- 두 상태는 서로 간섭하지 않음. 같은 스키마를 쓸 뿐.
