# Step 2: skill-md-skeleton

## 읽어야 할 파일

- `/CLAUDE.md`
- `/docs/PRD.md`
- `/docs/SKILL_DESIGN.md` (8 Phase 전체 정의)
- `/docs/ARCHITECTURE.md` 섹션 "데이터 흐름 (런타임)"
- `skill/sot/schema.yml` (Step 0)
- `skill/sot/README.md` (Step 0)

## 작업

**스킬 본체의 진입점인 `skill/SKILL.md` 골격을 작성한다.** 이 파일은 최종 사용자(교수자)가 Cowork/Claude Code 에서 이 스킬을 호출했을 때 Claude 가 가장 먼저 읽는 문서다.

SKILL.md 는 Cowork skill 규격을 따른다:
- 최상단에 YAML frontmatter (`name`, `description`)
- 본문에 8 Phase 실행 절차

### 필수 구조

```markdown
---
name: lecture-design-v2-modular
description: "..."  # 트리거 키워드 포함, 600자 이내 권장
---

# 강의 기획 스킬 v2 (시간 척추 모델)

## 이 스킬의 사명
{2~3줄 요약: 5종 패키지 생성, 시간 척추 우선, 3중 검증}

## 산출물 경로
{output/{YYYY-MM-slug}/ 규칙 명시}

## 워크플로우 — 8 Phase
{아래 각 Phase 마다 간결히}

### Phase A: 인테이크
- **목적**: ...
- **입력**: 사용자 요청
- **출력 SOT 섹션**: `intake`
- **도구**: AskUserQuestion
- **절차**:
  1. ...
  2. ...
- **완료 시**: `status: "blocked"` + "사용자 합의 필요"

### Phase B ~ H
{동일 형식으로 반복}

## SOT (Single Source of Truth)
- 위치: `output/{강의이름}/lecture-sot.yml`
- 스키마: `{skill_install_path}/sot/schema.yml`
- 규율: {간결 요약}

## Hard Rules (자동 검증)
{6개 표 형식}

## 금지사항
{CLAUDE.md CRITICAL 3개 요약}

## 참고 모듈
{skill/modules/ 하위 phase 별 README 경로 표}
```

### description 작성 가이드

description 은 Cowork skill 트리거링에 중요하다. 다음 포함:
- 한 줄 역할 요약
- 주요 트리거 키워드: 강의 기획, 강의 설계, 강의안 작성, 교안 작성, 강의 커리큘럼, 워크숍 설계, 세미나 설계, 연수 설계, 교수안, 수업 설계
- v2 (시간 척추 모델) 식별자
- 단순 슬라이드만 필요한 경우 pptx 스킬 안내

600자 이내.

### Phase 별 본문 작성 시 원칙

- **과도한 상세 금지**: SKILL.md 는 오버뷰. 상세 절차는 각 `skill/modules/phase-x-name/README.md` 로 위임.
- **SOT 섹션 명시**: 각 Phase 가 어떤 SOT 섹션을 읽고 쓰는지 명시.
- **서브에이전트 사용 명시**: Phase C, G2, G3 는 서브에이전트 사용 — 해당 프롬프트 파일 경로 언급.
- **Hook 시점 명시**: Hook 1/2/3/4 를 어느 phase 끝에 설정하는지 명시.

### 추가로 생성할 파일

1. `skill/modules/_module-contract.md` — 모듈 계약 형식 템플릿 (Step 3에서 실제 사용)
2. `skill/README.md` — 스킬 자체의 설치·사용법 안내 (Cowork 플러그인 설치 방법, 최소 요건)

### skill/README.md 내용

- 스킬이 하는 일 (1~2 문단)
- 최소 요건 (Cowork 또는 Claude Code 환경, docx/pptx 스킬 필요)
- 설치 방법 (폴더를 Cowork 플러그인 경로에 복사 — 구체 경로는 TBD로 표시)
- 사용 방법 (자연어 트리거 예시 3개)
- 산출물 경로 (`{project_root}/output/{강의이름}/`)
- 문제 해결 (SOT 검증 실패 시 대응 등 — 2~3개)

## Acceptance Criteria

```bash
# SKILL.md 가 마크다운 유효
python3 scripts/validators/md_lint.py skill/SKILL.md

# SKILL.md frontmatter 필수 키 존재
python3 -c "
import re, sys
from pathlib import Path
text = Path('skill/SKILL.md').read_text()
m = re.match(r'^---\n(.*?)\n---', text, re.DOTALL)
assert m, 'frontmatter missing'
import yaml
fm = yaml.safe_load(m.group(1))
assert 'name' in fm and 'description' in fm, 'required keys missing'
assert len(fm['description']) <= 600, f'description too long: {len(fm[\"description\"])}'
print('OK')
"

# skill/ 전체가 유효
python3 scripts/validators/md_lint.py skill/

# 모듈 계약 템플릿 이 jsonschema 로 검증 가능
python3 scripts/validators/module_contract_check.py

# 단위 테스트 유지
python3 -m pytest scripts/validators/tests/ -q
```

모두 exit 0.

## 검증 절차

1. 위 AC 모두 exit 0
2. SKILL.md 를 사람이 읽어서 8 Phase 가 `/docs/SKILL_DESIGN.md` 와 일치하는지 확인
3. description 이 600자 이내이고 트리거 키워드를 10개 이상 포함
4. 각 Phase 섹션이 SOT 섹션명을 정확히 참조 (schema.yml 의 섹션과 매칭)
5. `phases/0-foundation/index.json` 업데이트:
   - 성공 → `"status": "completed"`, `"summary": "SKILL.md 골격 + _module-contract.md + skill/README.md 작성 완료"`
   - 3회 실패 → `"status": "error"` + error_message

## 금지사항

- **Phase 별 상세 절차를 SKILL.md 에 다 쓰지 마라.** SKILL.md 는 오버뷰이고, 상세는 각 모듈 README 로 위임한다. 이유: SKILL.md 가 비대해지면 스킬 로드 시 context 소비가 커진다.
- **description 을 설명조로 쓰지 마라.** Cowork 트리거 엔진이 키워드 매칭하므로, 한 문단 요약 + 트리거 키워드 나열 형식이 맞다.
- **skill/SKILL.md 에 `output/{강의이름}/` 외의 경로를 예시로 들지 마라.** ADR-009 준수.
- **modules 디렉토리에 실제 모듈 파일을 만들지 마라.** 이 step 은 `_module-contract.md` 템플릿만. 실제 8개 모듈은 Phase 1~3 에서 생성.
- **기존 테스트를 깨뜨리지 마라.**
