# Step 0: phase-g-hard-rules

## 읽어야 할 파일

- `/CLAUDE.md`
- `/docs/SKILL_DESIGN.md` 섹션 3 (Hard Rules 6개 상세)
- `/docs/ARCHITECTURE.md` 섹션 7 (Hard Rules 표)
- `skill/sot/schema.yml`
- `scripts/validators/verify_hard_rules.py` (Phase 0에서 구현된 검증 스크립트)
- `skill/modules/_module-contract.md`
- `skill/modules/phase-f-artifacts/README.md` (선행 모듈)

## 작업

`skill/modules/phase-g-validate/` 폴더 안에 Hard Rules 검증 모듈을 생성한다.

### 생성할 파일

#### 1. `skill/modules/phase-g-validate/README.md`

Phase G 전체 오케스트레이션 모듈.

frontmatter:
```yaml
module_id: phase-g-validate
prerequisite_status: phase_f_complete
reads_sot: [meta, intake, design, spine, content, artifacts, validation]
writes_sot: [validation]
invokes_agents: [instructor-walkthrough, learner-walkthrough]
parallel_execution: false
hooks: [hook_4_validation_confirm]
on_complete: phase_g_complete
on_error: phase_g_error
on_blocked: phase_g_blocked
```

본문: G1(Hard Rules) → G2||G3(병렬 워크스루) 순서 명시.

#### 2. `skill/modules/phase-g-validate/hard-rules.md`

6개 Hard Rule 상세 정의 + 실패 시 인라인 수정 절차:

| Rule | 측정 | 실패 시 조치 |
|------|------|------------|
| 1 시간 합계 | sum(spine.blocks.duration_min) == total_min ±5 | 버퍼 블록 자동 조정 → 재검증 |
| 2 outcome 커버리지 | 모든 outcome → slide ≥1 + assessment ≥1 | Phase E 재작업 (SOT.content 해당 섹션 invalidate) |
| 3 불릿 ≤ 7 | content.slides[*].body.length ≤ 7 | 즉시 축소 |
| 4 activity 5요소 | goal/duration_min/materials/steps/contingency 모두 존재 | 즉시 보완 |
| 5 용어 일관성 | artifacts 파일 파싱 → 핵심 용어 동일 표기 | Phase F 재생성 |
| 6 활동 버퍼 | duration_min ≥ raw_min × 1.2 | Phase E 재조정 |

#### 3. `skill/modules/phase-g-validate/prompt.md`

Phase G 실행 절차:

1. `verify_hard_rules.py` 실행 (G1)
2. 실패 Rule별 인라인 수정 (hard-rules.md 절차 따름)
3. 수정 후 재검증 — 최대 3회
4. 3회 실패 시 `error` + 구체적 Rule + 원인
5. G1 통과 후 G2/G3 병렬 소환:
   - G2에게 전달: `artifacts.instructor_docx` + `artifacts.cuesheet_docx` 경로만
   - G3에게 전달: `artifacts.slides_pptx` + `artifacts.handout_docx` + `artifacts.worksheet_docx` 경로만
   - 절대 전달 금지: SOT 파일, docs/, 설계 노트
6. G2/G3 결과 수신 → SOT.validation에 저장
7. `status: phase_g_complete`
8. `blocked` + Hook 4

#### 4. `skill/modules/phase-g-validate/examples/ga4-workshop.yml`

validation 섹션까지 채운 완성 예시. `meta.status: phase_g_complete`.
hard_rules: 6개 룰 결과, g2_instructor.issues 2~3개, g3_learner.confusion_points 3~4개 포함.

## Acceptance Criteria

```bash
python3 scripts/validators/module_contract_check.py phase-g-validate
python3 scripts/validators/md_lint.py skill/modules/phase-g-validate/
python3 -c "
import yaml
from pathlib import Path
data = yaml.safe_load(Path('skill/modules/phase-g-validate/examples/ga4-workshop.yml').read_text())
v = data['validation']
assert 'hard_rules' in v
assert 'g2_instructor' in v and 'g3_learner' in v
for issue in v['g2_instructor']['issues']:
    assert issue['severity'] in ['low','medium','high']
print('OK')
"
python3 -m pytest scripts/validators/tests/ -q
```

## 검증 절차

1. AC 모두 exit 0
2. hard-rules.md가 6개 Rule의 실패 시 조치를 모두 명시하는지 확인
3. prompt.md가 G2/G3 에이전트 격리 원칙 (SOT 전달 금지)을 명확히 명시하는지 확인
4. `phases/3-modules-validation/index.json` 업데이트:
   - 성공 → `"status": "completed"`, `"summary": "phase-g-validate 모듈 완성: Hard Rules + G2/G3 병렬 워크스루 오케스트레이션"`
   - 3회 실패 → `"status": "error"` + error_message

## 금지사항

- **G2/G3 에이전트에게 SOT를 전달하는 절차를 쓰지 마라.** 저자 시점 탈피가 이 단계의 핵심 가치.
- **Hard Rule 실패를 무시하고 다음 단계로 진행하지 마라.** 인라인 수정 후 반드시 재검증.
- **기존 테스트를 깨뜨리지 마라.**
