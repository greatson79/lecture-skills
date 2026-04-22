# Step 3: module-contract-template

## 읽어야 할 파일

- `/CLAUDE.md`
- `/docs/ARCHITECTURE.md` 섹션 "모듈 계약 (Module Contract)"
- `/docs/ADR.md` ADR-003 (모듈화 결정)
- `skill/sot/schema.yml`
- `skill/SKILL.md` (Step 2)
- `skill/modules/_module-contract.md` (Step 2에서 만든 템플릿 초안)
- `scripts/validators/module_contract_check.py`

## 작업

**Phase 1~3 에서 만들 8개 모듈이 따를 계약(Module Contract)을 최종 확정하고, 자동 검증 로직을 강화한다.**

이 step 이 끝나면 Phase 0-foundation 전체가 완료된다.

### 1. `skill/modules/_module-contract.md` 확정

Step 2 에서 만든 초안을 다음 구조로 최종 확정:

```markdown
# 모듈 계약 (Module Contract)

모든 `skill/modules/*/` 디렉토리는 이 규약을 따른다.

## 필수 파일

- `README.md` — 모듈 진입점, YAML frontmatter 필수
- `prompt.md` — 해당 Phase 에서 Claude 가 실행할 절차 (자연어)
- `examples/` — 최소 1개 작동 예시 (CRITICAL 규칙)

## README.md Frontmatter 스키마

{완성된 JSON Schema — module_contract_check.py 가 이걸 써서 검증}

## 필수 섹션 순서

README.md 본문은 다음 순서를 따른다:
1. 모듈 한 줄 요약
2. 입력 (reads_sot 섹션별 어떤 필드를 읽는가)
3. 출력 (writes_sot 섹션에 어떤 필드를 쓰는가)
4. 실행 절차 요약 (prompt.md 에 상세)
5. 검증 (이 모듈의 출력이 올바른지 확인하는 방법)
6. 금지사항
7. 예시 (examples/ 경로 안내)

## reads_sot / writes_sot 선언 규칙

- 값은 schema.yml 의 최상위 섹션명 배열
- 선언 외 섹션을 수정하면 module_contract_check.py 가 탐지
- `writes_sot` 가 `[]` 인 모듈은 순수 읽기 전용 (현재 설계상 없음)
- 여러 모듈이 같은 섹션을 `writes_sot` 에 선언하는 것 금지 (충돌)

## 금지사항 (모든 모듈 공통)

- SOT 우회: 산출물 파일 직접 수정
- 다른 모듈의 SOT 섹션 쓰기
- examples/ 비어있는 채 릴리스
- hardcoded 절대 경로 (`/Users/...` 등) 사용
```

### 2. `module_contract_check.py` 최종 강화

Step 1 에서 기본 검증을 구현했다. 이제 다음을 추가:

**A. Frontmatter 스키마 파싱**
- `_module-contract.md` 에서 JSON Schema 블록을 추출 (코드 블록 안의 JSON)
- 이 스키마로 각 모듈 README frontmatter 를 검증

**B. 실행 절차 정적 분석 (간단 버전)**
- `prompt.md` 텍스트에서 `SOT.` 로 시작하는 참조를 정규식 추출 (예: `SOT.intake.audience`)
- 해당 참조의 최상위 섹션 (예: `intake`) 이 모듈의 `reads_sot` 나 `writes_sot` 에 있는지 확인
- `writes_sot` 에 없는 섹션을 쓰려고 하면 경고 (heuristic; 실제 런타임 쓰기가 아니므로 warning 레벨)

**C. examples/ 비어있지 않음 확인**
- 각 모듈 폴더의 `examples/` 가 존재하고, 최소 1개 이상의 `.md` 또는 `.yml` 파일 포함
- 없으면 실패 (CRITICAL 규칙 "예시 동반 원칙")

**D. CLI 개선**
- 인자 없이: 모든 모듈 검사
- `<module-name>` 인자: 특정 모듈만
- `--fix-suggestions` 플래그: 위반 항목마다 수정 제안 출력

### 3. 샘플 모듈 생성 (검증용 더미)

`skill/modules/_sample/` 라는 더미 모듈을 생성. 실제 사용은 안 하지만:
- 올바른 계약 준수 예시
- `module_contract_check.py` 의 반례 테스트에도 사용
- Phase 1~3 에서 모듈 만들 때 참조

구성:
- `skill/modules/_sample/README.md` — 완성된 frontmatter + 7개 필수 섹션
- `skill/modules/_sample/prompt.md` — 최소 절차 서술
- `skill/modules/_sample/examples/minimal.yml` — SOT 형식 최소 예시

**이 _sample 모듈은 언더스코어 prefix 로 module_contract_check.py 가 스킵하도록 예외 처리한다** (검사 대상은 실제 phase 모듈만).

### 4. 단위 테스트 추가

`scripts/validators/tests/test_module_contract_check_v2.py`:
- 유효한 _sample 모듈 → pass
- 가짜 잘못된 모듈 디렉토리(`/tmp/fake_module`) 여러 variant 로 fail 케이스
- prompt.md 에서 SOT 참조 추출 테스트

## Acceptance Criteria

```bash
# 전체 validator 스위트
python3 scripts/validators/sot_validate.py skill/sot/example.yml
python3 scripts/validators/md_lint.py skill/
python3 scripts/validators/verify_hard_rules.py skill/sot/example.yml
python3 scripts/validators/module_contract_check.py

# 특정 모듈 검사 (샘플)
python3 scripts/validators/module_contract_check.py _sample

# 단위 테스트
python3 -m pytest scripts/validators/tests/ -v

# Phase 완료 최종 검증
test -f skill/SKILL.md
test -f skill/sot/schema.yml
test -f skill/sot/example.yml
test -f skill/sot/README.md
test -f skill/modules/_module-contract.md
test -d skill/modules/_sample/examples
test -s skill/modules/_sample/examples/minimal.yml
```

모두 exit 0.

## 검증 절차

1. 위 AC 모두 exit 0
2. `_sample` 모듈 README 의 frontmatter 를 일부러 깨뜨려(`writes_sot: [invalid]` 같은) `module_contract_check.py _sample` 가 실패하는지 확인 → 원상 복구
3. Phase 1~3 에서 이 프레임을 그대로 사용해 실제 모듈을 만들 수 있는 상태인지 점검 (spot check: `_sample` 구조를 phase-a-intake 로 복사해도 문제없어 보이는가)
4. `phases/0-foundation/index.json` 업데이트:
   - 성공 → `"status": "completed"`, `"summary": "모듈 계약 + _sample 모듈 + module_contract_check 강화 완료. Phase 0-foundation 전체 종료"`
   - 3회 실패 → `"status": "error"` + error_message

## 금지사항

- **실제 Phase 모듈(phase-a-intake 등)을 만들지 마라.** 이 step 의 scope 는 계약 확정과 더미 샘플. 실제 모듈은 Phase 1~3 에서.
- **`_sample` 을 실제 Phase 로 취급하지 마라.** frontmatter 의 module_id 는 `_sample` 로 (언더스코어 prefix).
- **`prompt.md` 의 SOT 참조 정적 분석을 너무 엄격하게 만들지 마라.** 이건 heuristic 이므로 warning 으로 충분. 반드시 실패로 만들면 false positive 가 빈번해진다.
- **기존 테스트를 깨뜨리지 마라.**
- **Phase 0 가 끝났다고 판단하기 전에 반드시 `phases/index.json` 의 `0-foundation` 상태도 업데이트해야 한다**. (execute.py 가 자동 처리하므로 수동 수정 금지)
