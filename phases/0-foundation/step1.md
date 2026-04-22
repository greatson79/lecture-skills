# Step 1: verify-scripts

## 읽어야 할 파일

- `/CLAUDE.md`
- `/docs/SKILL_DESIGN.md` 섹션 3 (Hard Rules 6개)
- `/docs/ARCHITECTURE.md`
- `/docs/ADR.md` ADR-001, ADR-002
- `skill/sot/schema.yml` (Step 0에서 작성됨)
- `skill/sot/example.yml` (Step 0에서 작성됨)
- `scripts/validators/sot_validate.py` (Step 0에서 구현됨)
- `scripts/validators/verify_hard_rules.py` (STUB 상태)
- `scripts/validators/md_lint.py` (STUB 상태)
- `scripts/validators/tests/test_smoke.py`

## 작업

**나머지 3개 validator 스크립트를 실제 구현으로 교체하고 단위 테스트를 추가한다.**

### 1. `verify_hard_rules.py` 실제 구현

`<sot_path>` 를 입력받아 Hard Rules 1~6 중 SOT 만으로 검사 가능한 것을 모두 실행:

**Rule 1 (시간 합계)**
- `sum(spine.blocks[*].duration_min) == meta.duration_min ± 5`
- 통과 시: `{rule: time_sum, status: pass, value: X, target: Y, tolerance: 5}`
- 실패 시: 위와 동일한 dict + `status: fail`

**Rule 2 (outcome 커버리지)**
- 모든 `design.outcomes[*]` 에 대해:
  - `design.assessments` 또는 `design.activities`(if exists) 에서 targets/serves 가 해당 outcome 을 가리키는 것 ≥ 1
  - `content.slides[*].outcome_refs` 에 해당 outcome 이 등장 ≥ 1
- 둘 다 만족해야 pass

**Rule 3 (슬라이드 불릿 ≤ 7)**
- 모든 `content.slides[*].body` 의 길이 ≤ 7
- 위반 슬라이드 ID 목록 반환

**Rule 4 (활동 5요소)**
- 모든 `content.activities[*]` 에 `goal, duration_min, materials, steps, contingency` 모두 존재 AND 비어있지 않음
- 위반 활동 ID 목록 반환

**Rule 5 (용어 일관성)**
- `artifacts.*` 의 파일 경로가 존재하는 경우에만 수행 (빌드 중에는 스킵 가능)
- `python-docx`, `python-pptx` 로 파일 파싱
- 미리 지정된 핵심 용어 목록(SOT에 `meta.key_terms: [...]` 필드가 있다면 그것, 없으면 `design.outcomes[*].statement` 에서 대문자 고유명사 추출)을 파일 전체 텍스트에서 string-match
- 모든 파일에서 동일 철자·동일 대소문자여야 pass
- `artifacts.*` 가 비어있으면 `status: skipped` 반환 (Phase F 이전 단계에서는 정상)

**Rule 6 (활동 버퍼)**
- SOT 스키마에 `activities[*].raw_min` 필드가 있는 경우: `duration_min >= raw_min * 1.2 + 2`
- `raw_min` 필드가 없으면 `status: skipped` 반환 (Step 0의 schema.yml 설계 시 raw_min 필드를 추가해둘 것 — 만약 빠져있으면 blocked 처리)

**출력 형식** (exit code 0 또는 1):
```
=== Hard Rules Verification ===
Rule 1 (time_sum):           PASS  90 min ± 5 (actual: 89)
Rule 2 (outcome_coverage):   PASS  3 outcomes, all covered
Rule 3 (bullet_count):       PASS  max 6 bullets
Rule 4 (activity_5elements): PASS  2 activities
Rule 5 (term_consistency):   SKIP  (artifacts not generated yet)
Rule 6 (activity_buffer):    PASS  2 activities

RESULT: 5 passed, 0 failed, 1 skipped
```

실패 시 위반 내역 상세 출력. Exit 1.

### 2. `md_lint.py` 실제 구현

`<dir_or_file>` 인자로 받아 재귀적으로 `.md` 파일을 모두 검사:

- UTF-8 인코딩 확인
- 빈 파일 탐지 → 실패
- Markdown frontmatter (`---` 로 둘러싸인 YAML 블록) 가 있으면 YAML 파싱 성공 확인
- 내부 링크 검사: `[text](relative/path.md)` 형식의 링크가 가리키는 파일이 존재 (절대 경로는 검사 대상 아님, 외부 URL도 제외)
- 모듈 README (`skill/modules/*/README.md`) 에 frontmatter 필수 키 존재 확인 (module_contract_check.py 와 중복 검사 허용)

Exit 0 (통과), 1 (위반), 3 (경로 없음)

### 3. `module_contract_check.py` 강화

Step 0 에서는 기본 구조 검증만 했다. 이제 추가로:

- `writes_sot` 에 선언된 섹션이 `skill/sot/schema.yml` 의 최상위 섹션과 일치
- `reads_sot` 도 동일
- 같은 writes_sot 섹션을 두 모듈이 선언하고 있지 않음 (충돌 탐지)
- `on_complete` 값이 `skill/sot/schema.yml` 의 `meta.status` enum 에 존재

특정 모듈 이름 인자 지원: `module_contract_check.py phase-b-design` → 해당 모듈만 검사

### 4. 단위 테스트 확장

`scripts/validators/tests/` 에 다음 테스트 파일 추가:

- `test_verify_hard_rules.py` — 각 Rule 별 pass/fail 케이스 최소 2개씩 (fixture SOT 생성)
- `test_md_lint.py` — 유효/빈 파일/깨진 링크/잘못된 frontmatter 케이스
- `test_module_contract_check.py` — 유효 모듈 / 키 누락 / 섹션 충돌 / 존재하지 않는 섹션 참조 케이스
- 기존 `test_smoke.py` 는 삭제하지 말고 보존 (여전히 통과해야 함)

Fixture SOT 는 `scripts/validators/tests/fixtures/` 폴더에 YAML 파일로 저장.

## Acceptance Criteria

```bash
# 모든 validator 실제 구현이 동작
python3 scripts/validators/sot_validate.py skill/sot/example.yml
python3 scripts/validators/verify_hard_rules.py skill/sot/example.yml
python3 scripts/validators/md_lint.py skill/
python3 scripts/validators/md_lint.py docs/
python3 scripts/validators/module_contract_check.py

# 단위 테스트 모두 통과
python3 -m pytest scripts/validators/tests/ -v
```

모든 커맨드 exit 0.

## 검증 절차

1. 위 AC 모두 exit 0
2. `skill/sot/example.yml` 을 일부러 깨뜨려 실패 탐지 확인 (예: 시간 합계 무너뜨리기) — 실패 후 원상 복구
3. `md_lint.py` 가 빈 .md 파일 하나 생성했을 때 실패를 반환 → 원상 복구
4. `module_contract_check.py` 가 가짜 모듈 README (writes_sot: [invalid_section]) 에 대해 실패 반환 → 원상 복구
5. `phases/0-foundation/index.json` 업데이트:
   - 성공 → `"status": "completed"`, `"summary": "4개 validator 실구현 완료, 단위 테스트 N개 추가"`
   - 3회 실패 → `"status": "error"` + error_message

## 금지사항

- **validator 가 False positive 를 내도 통과시키지 마라.** 한 번 실패한 스펙을 무시하면 이후 모든 phase의 검증이 무의미해진다.
- **fixture 없이 unit test 를 쓰지 마라.** 모든 검증 스크립트는 결정론적 입력에 대한 결정론적 출력을 가져야 한다.
- **skill/ 외부 또는 scripts/validators/ 외부를 수정하지 마라.** 이 step 의 scope 는 validator 4개의 실구현이다.
- **Rule 5 (용어 일관성) 를 아무리 어려워도 프로즈로 대체하지 마라.** artifacts 파일이 없는 시점에는 `skipped` 상태로 정직하게 반환하고 종료하라.
- **기존 테스트를 깨뜨리지 마라.**
