# Step 0: sot-schema

## 읽어야 할 파일

먼저 아래 파일들을 읽고 프로젝트의 설계 의도를 파악하라:

- `/CLAUDE.md` (CRITICAL 규칙 3개)
- `/docs/SKILL_DESIGN.md` (SOT 스키마 개요가 섹션 2에 있음)
- `/docs/ARCHITECTURE.md` (SOT 섹션 목록)
- `/docs/ADR.md` ADR-002 (SOT 채택 배경)

## 작업

**SOT 스키마 + 예시 파일을 작성한다.** 이 파일들은 이후 모든 phase의 입출력 계약이 된다.

### 생성할 파일

1. **`skill/sot/schema.yml`** — JSON Schema (draft-07) 형식으로 SOT 전체 구조 정의.

   최상위 섹션(필수): `meta`, `intake`, `design`, `research`, `spine`, `content`, `artifacts`, `validation`

   각 섹션의 구조는 `/docs/SKILL_DESIGN.md` 섹션 2의 각 Phase 출력 YAML 예시를 참조하되, 스키마로 엄밀화한다.

   핵심 제약:
   - `meta.status` 는 enum: `["phase_a_ready", "phase_a_complete", "phase_b_ready", ..., "phase_h_complete"]`
   - `meta.duration_min` 는 정수, ≥ 30
   - `design.outcomes[*].bloom` 는 enum: `["remember", "understand", "apply", "analyze", "evaluate", "create"]`
   - `design.outcomes[*].id` 는 정규식 `^O[0-9]+$`
   - `design.assessments[*].id` 는 정규식 `^A[0-9]+$` 또는 `^ACT[0-9]+$`
   - `spine.blocks[*].type` 는 enum: `["opening", "body", "activity", "break", "close"]`
   - `content.slides[*].body` 는 array, maxItems 7 (Hard Rule 3)
   - `content.activities[*]` 는 required: `[goal, duration_min, raw_min, materials, steps, contingency]` (Hard Rule 4+6)
   - `content.slides[*].script` 는 required: `[explain_simple, analogy, fallback_phrase, transition]`
     - `explain_simple`: 비전문가가 읽으면 바로 전달 가능한 완성 문장
     - `analogy`: 청중이 이해 못할 때 즉시 꺼낼 수 있는 비유
     - `fallback_phrase`: 질문을 모를 때 gracefully 넘기는 문장
     - `transition`: 다음 슬라이드로 자연스럽게 넘어가는 연결 문장
   - `artifacts` 는 파일 경로 9개: `slides_pptx`, `instructor_docx`, `handout_docx`, `worksheet_docx`, `cuesheet_docx`, `assignment_docx`, `qa_guide_docx`, `prep_guide_docx`, `generated_at`
     - `slides_pptx`: 슬라이드 (학습자용)
     - `instructor_docx`: 교안 (강의자용 — 완전 낭독 스크립트)
     - `handout_docx`: 핸드아웃 (학습자용 — 요약+용어집)
     - `worksheet_docx`: 워크시트 (학습자용 — 강의 중 활동지, 핸드아웃과 분리)
     - `cuesheet_docx`: 큐시트 (강의자용 — 분 단위 운영지침)
     - `assignment_docx`: 복습과제 (학습자용)
     - `qa_guide_docx`: Q&A 대응집 (강의자용 — 예상 질문 15-20개 + 전문가 답변 + fallback 문장)
     - `prep_guide_docx`: 강의자 준비 가이드 (D-1/당일/강의후 체크리스트)
   - `validation.hard_rules` 는 6개 룰의 pass/fail 기록
   - `validation.g2_instructor.issues` 와 `validation.g3_learner.confusion_points` 는 array of `{location, type?, description, severity}`
   - `severity` 는 enum: `["low", "medium", "high"]`

2. **`skill/sot/example.yml`** — schema.yml을 따르는 완전히 채워진 예시. 주제: "마케팅 실무자용 GA4 도입 90분 워크숍". 모든 섹션이 완료된 상태 (`meta.status: phase_h_complete`).

3. **`skill/sot/README.md`** — SOT 사용 규율 설명 (1쪽 이내):
   - SOT가 무엇이고 왜 중앙 상태인지
   - 각 섹션을 누가(어느 Phase가) 쓰는지 표
   - 금지 사항 (SOT 우회 산출물 수정, 다른 모듈 섹션 수정)
   - 재실행 시 어느 섹션을 invalidate해야 하는지

### sot_validate.py 구현

`scripts/validators/sot_validate.py`의 STUB을 실제 구현으로 교체한다.

- `pyyaml`과 `jsonschema` 패키지 사용 (있으면 `pip install`; 없으면 installation 안내 후 `blocked`)
- 인자 `--schema-only`: schema.yml 파일 자체의 유효성만 검사 (JSON Schema draft-07 파서로 파싱)
- 기본 모드: `<sot_path>` 를 받아 schema.yml 에 대해 검증
- Cross-reference 검사:
  - 모든 `outcome.evidence_refs[*]` 가 `assessments[*].id` 또는 `activities[*].id` 중 존재
  - 모든 `assessment.targets[*]` 가 `outcomes[*].id` 중 존재
  - 모든 `spine.blocks[*].slide_slots[*]` 가 `content.slides[*].id` 의 숫자 suffix 와 대응 (콘텐츠 단계 완료 후에만)
  - 모든 `content.slides[*].block_ref` 가 `spine.blocks[*].id` 중 존재
  - 모든 `content.activities[*].block_ref` 가 `spine.blocks[*].id` 중 존재

- Exit codes: 0 유효, 1 스키마 위반, 2 cross-ref 깨짐, 3 파싱 에러

### module_contract_check.py 구현 (부분)

이 step에서는 **스키마 검증 부분만** 구현. 실제 모듈 파일 검증은 다음 step에서 추가.

- 인자 없이 호출 시: `skill/modules/*/README.md` 를 찾아 frontmatter YAML 파싱
- Frontmatter 필수 키: `module_id`, `prerequisite_status`, `reads_sot`, `writes_sot`, `on_complete`
- `reads_sot`/`writes_sot` 값이 schema.yml 의 최상위 섹션명에 존재하는지 확인
- 이 step 시점에는 modules 폴더가 없으므로 "0개 모듈 검사" 통과 허용

## Acceptance Criteria

```bash
# Python 패키지 설치 (한 번만)
pip3 install pyyaml jsonschema pytest 2>&1

# SOT 스키마 유효성
python3 scripts/validators/sot_validate.py skill/sot/schema.yml --schema-only

# 예시 SOT가 스키마를 만족
python3 scripts/validators/sot_validate.py skill/sot/example.yml

# 모듈 계약 검사 (모듈 없는 상태에서도 통과)
python3 scripts/validators/module_contract_check.py

# 단위 테스트
python3 -m pytest scripts/validators/tests/ -q
```

모든 커맨드가 exit 0 이어야 한다.

## 검증 절차

1. 위 AC 커맨드 모두 exit 0
2. `skill/sot/schema.yml` 이 `/docs/SKILL_DESIGN.md` 섹션 2의 모든 YAML 예시를 수용 가능한지 시각적 확인
3. `skill/sot/example.yml` 이 모든 섹션을 완료된 상태로 포함하며, Hard Rule 1 (시간 합계 = 90분 ±5) 만족
4. `module_contract_check.py` 가 schema.yml 의 섹션 목록과 어긋난 선언을 탐지할 수 있는지 수동 테스트 (가짜 README 하나 만들어서 검사 → 복원)
5. `phases/0-foundation/index.json` 업데이트:
   - 성공 → `"status": "completed"`, `"summary": "SOT schema.yml + example.yml + sot_validate 구현 완료"`
   - 3회 실패 → `"status": "error"` + error_message
   - jsonschema 패키지 설치 권한 없음 등 사용자 개입 필요 → `"status": "blocked"` + blocked_reason

## 금지사항

- **스키마를 프로즈로 쓰지 마라.** 반드시 machine-readable JSON Schema (draft-07) YAML로 작성. 이유: 검증이 자동화되어야 한다.
- **example.yml 의 시간 계산을 근사로 하지 마라.** spine.blocks[*].duration_min 합계가 정확히 90 (±5 허용) 이어야 한다. 이유: v1의 큐시트 타임라인 오류(15:32 vs 15:30) 재발 방지.
- **schema.yml 외부에 SOT 구조를 분산시키지 마라.** 모든 필드 정의는 이 한 파일에 수렴. 이유: SOT = Single Source of Truth.
- **스킬 폴더(`skill/`) 바깥을 수정하지 마라.** 이 step은 `skill/sot/`, `scripts/validators/` 내부만 수정한다.
- **기존 테스트를 깨뜨리지 마라.** 기존 smoke test가 통과 상태를 유지해야 한다.
