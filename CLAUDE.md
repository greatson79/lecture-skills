# 프로젝트: lecture-design-v2-modular (강의 기획 스킬)

## 프로젝트 목적
Cowork/Claude 에서 사용할 **강의 기획 스킬**을 빌드한다. 이 스킬이 실행되면 교수자가 사용할 수 있는 5종 산출물(교안·핸드아웃·슬라이드·큐시트·복습과제)이 생성된다.

이 Harness 프로젝트는 **스킬을 빌드하기 위한 개발 환경**이다. 최종 산출물은 `skill/` 디렉토리에 누적되며, 완성된 스킬이 프로덕션에서 실행될 때는 `output/{강의이름}/` 아래에 강의 패키지를 쓴다.

## 기술 스택
- Python 3.10+ (execute.py, validators)
- Markdown (콘텐츠 모듈)
- YAML (SOT 스키마 + Phase B 산출물)
- docx/pptx 스킬 체이닝 (산출물 제작 시)

## 아키텍처 규칙
- **CRITICAL: SOT(Single Source of Truth) 우선 원칙** — 모든 모듈은 `skill/sot/schema.yml`에 정의된 스키마를 통해서만 상태를 읽고 쓴다. 산출물(.docx/.pptx 등)을 직접 수정하는 것을 금지한다. 수정은 항상 SOT 먼저 → 재생성 경로를 통해서만 한다.
- **CRITICAL: 모듈 독립성 원칙** — 각 모듈은 `reads_sot` / `writes_sot` 를 선언하고 선언된 섹션 외의 SOT 섹션을 수정하지 않는다. SOT 스키마가 변경되면 영향받는 모든 모듈의 선언을 같은 step에서 업데이트한다.
- **CRITICAL: 예시 동반 원칙** — 모든 콘텐츠·구조 모듈은 `skill/modules/{phase}/examples/` 에 최소 1개 작동 예시를 포함한다. 예시 없는 모듈은 완료되지 않은 것으로 간주한다.
- 모든 콘텐츠 파일은 UTF-8 인코딩, LF 줄바꿈을 사용한다.
- 파일·디렉토리명은 kebab-case (예: `phase-a-intake`)를 사용한다. Python 파일은 snake_case를 허용한다.

## 개발 프로세스
- **CRITICAL: 빌드 사이클 TDV(Test-Driven Validation)** — 새 모듈/스키마 추가 시 먼저 검증 스크립트(validator)에 해당 모듈을 검증하는 규칙을 추가하고, 해당 규칙이 통과하는 모듈을 작성할 것. 즉 "이 모듈이 올바른지 확인하는 방법"을 먼저 정의한다.
- 커밋 메시지는 conventional commits 형식 — `feat({phase}): step {N} — {name}` (Harness `execute.py`가 자동 생성).
- Step 실패 시 execute.py가 최대 3회 자동 재시도. 3회 실패 시 `error` 상태로 중단.
- 사용자 리뷰가 필요한 지점에서는 `blocked` 상태로 중단. 사용자가 SOT 해당 섹션 검토 후 `pending`으로 되돌리면 재개.

## 명령어
```bash
# Phase 실행
python3 scripts/execute.py 0-foundation        # 순차 실행
python3 scripts/execute.py 0-foundation --push # 실행 후 push

# 전체 검증 (Stop hook이 자동 실행)
python3 scripts/validators/sot_validate.py skill/sot/schema.yml
python3 scripts/validators/md_lint.py skill/
python3 scripts/validators/verify_hard_rules.py skill/sot/example.yml
python3 -m pytest scripts/validators/tests/

# 개별 모듈 검증
python3 scripts/validators/module_contract_check.py {phase-name}
```

## 핵심 파일 경로
- `skill/SKILL.md` — 완성된 스킬의 진입점 (Phase 0에서 골격 생성, 이후 점차 채움)
- `skill/sot/schema.yml` — SOT 스키마 (Phase 0의 첫 산출물)
- `skill/modules/{phase-x-name}/` — 각 phase 모듈 (Phase 1~3에서 작성)
- `skill/scripts/` — 스킬이 런타임에 사용할 검증 스크립트 (scripts/validators의 일부 복사)
- `output/{강의이름}/` — 스킬 실행 시 생성되는 강의 패키지 (빌드 단계에서는 비어있음)

## 스킬 산출물 경로 규칙 (스킬 런타임 동작)
완성된 스킬이 실행될 때 산출물은 **이 프로젝트의 `output/{강의이름}/` 폴더**에 생성된다.

예시:
```
output/
├── 2026-05-ga4-workshop/
│   ├── lecture-sot.yml           # 이 강의의 SOT
│   ├── 교안.docx
│   ├── 핸드아웃.docx
│   ├── 슬라이드.pptx
│   ├── 큐시트.docx
│   └── 복습과제.docx
└── 2026-06-prompt-engineering/
    └── ...
```

강의 이름은 `YYYY-MM-{slug}` 형식을 권장 (정렬 편의).
