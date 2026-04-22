# Phase 1: modules-core

강의 런타임의 핵심 4개 모듈 빌드 — 인테이크·백워드 설계·도메인 리서치·시간 척추.

**이 phase 진입 전 반드시**: `0-foundation` 이 `completed` 상태여야 한다.
확인: `cat phases/index.json | grep -A1 0-foundation`

## 각 step 개요

| step | 이름 | 모듈 경로 | reads_sot | writes_sot |
|------|------|----------|-----------|----------|
| 0 | phase-a-intake | `skill/modules/phase-a-intake/` | meta | meta, intake |
| 1 | phase-b-design | `skill/modules/phase-b-design/` | meta, intake | design |
| 2 | phase-c-research | `skill/modules/phase-c-research/` | meta, intake, design | research |
| 3 | phase-d-spine | `skill/modules/phase-d-spine/` | meta, intake, design, research | spine |

각 step 별 상세 지시문(step{N}.md)은 **해당 step 실행 직전에 작성**한다.
이는 Harness 의 just-in-time step 작성 패턴 — 이전 step 의 산출물을 본 뒤 다음 step 지시를 정제할 수 있다.

## step 파일 작성 지침

각 step{N}.md 는 다음 공통 구조를 가진다 (`.claude/commands/harness.md` D-3 참조):

- 읽어야 할 파일 (docs/*, skill/sot/*, 이전 step 산출물)
- 작업 (모듈의 README.md + prompt.md + examples/ 생성)
- Acceptance Criteria (module_contract_check, md_lint, pytest)
- 검증 절차
- 금지사항

## 공통 금지사항 (모든 step)

- `_module-contract.md` 규약 위반 (writes_sot 선언 외 섹션 수정 등)
- examples/ 비어있음
- SOT schema.yml 변경 (Phase 0 에서 확정)
- 다른 모듈 폴더 수정
