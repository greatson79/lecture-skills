# Step 3: phase-h-deliver

## 읽어야 할 파일

- `/CLAUDE.md`
- `/docs/PRD.md` 섹션 4 (Phase H)
- `skill/sot/schema.yml` (meta.status — phase_h_complete)
- `skill/modules/phase-g-validate/README.md`
- `skill/modules/_module-contract.md`

## 작업

`skill/modules/phase-h-deliver/` 폴더를 생성하고 전달 모듈을 완성한다.

### 생성할 파일

#### 1. `skill/modules/phase-h-deliver/README.md`

frontmatter:
```yaml
module_id: phase-h-deliver
prerequisite_status: phase_g_complete
reads_sot: [meta, artifacts, validation]
writes_sot: [meta]
invokes_agents: []
parallel_execution: false
hooks: []
on_complete: phase_h_complete
on_error: phase_h_error
on_blocked: phase_h_blocked
```

#### 2. `skill/modules/phase-h-deliver/prompt.md`

Phase H 실행 절차:

1. SOT.artifacts의 7종 파일 경로 확인
2. SOT.validation 요약 (Hard Rules 결과 + G2/G3 잔여 이슈)
3. 사용자에게 전달:
   - 7종 파일 링크 (computer:// 형식)
   - 2~3줄 강의 요약 (주제, 대상, 시간, 학습목표 수)
   - 잔여 이슈 있으면 명시 ("G2에서 발견된 HIGH 이슈 1개: ...")
   - 재작업 요청 시 처리 절차 안내:
     - "교안 톤 바꿔주세요" → SOT.content 해당 슬라이드 invalidate → Phase E 해당 슬롯 재실행
     - "시간이 너무 빡빡해요" → SOT.spine invalidate → Phase D 재실행
4. `status: phase_h_complete`

**재작업 요청 처리 안내 (prompt.md에 포함):**

| 재작업 요청 | invalidate 섹션 | 재실행 Phase |
|-----------|----------------|------------|
| 학습목표 변경 | design + content + artifacts + validation | B~H |
| 시간 조정 | spine + content + artifacts + validation | D~H |
| 특정 슬라이드 수정 | content(해당 슬라이드) + artifacts + validation | E(해당) + F + G + H |
| 리서치 보강 | research + content + artifacts + validation | C~H |

#### 3. `skill/modules/phase-h-deliver/examples/ga4-workshop.yml`

phase_h_complete 상태의 완성 SOT 전체.
모든 8개 섹션 완성. artifacts 7종 경로 포함.

## Acceptance Criteria

```bash
python3 scripts/validators/module_contract_check.py phase-h-deliver
python3 scripts/validators/md_lint.py skill/modules/phase-h-deliver/
python3 scripts/validators/module_contract_check.py
python3 -c "
import yaml
from pathlib import Path
data = yaml.safe_load(Path('skill/modules/phase-h-deliver/examples/ga4-workshop.yml').read_text())
assert data['meta']['status'] == 'phase_h_complete'
arts = data['artifacts']
for k in ['slides_pptx','instructor_docx','handout_docx','worksheet_docx',
          'cuesheet_docx','assignment_docx','qa_guide_docx','prep_guide_docx']:
    assert k in arts, f'artifacts.{k} 누락'
print('OK')
"
python3 -m pytest scripts/validators/tests/ -q
```

## 검증 절차

1. AC 모두 exit 0
2. `module_contract_check.py` (인자 없음)로 전체 8개 모듈 계약 유효 확인
3. prompt.md의 재작업 안내 표가 4가지 케이스를 포함하는지 확인
4. `phases/3-modules-validation/index.json` 업데이트:
   - 성공 → `"status": "completed"`, `"summary": "phase-h-deliver 모듈 완성 + 전체 8개 모듈 계약 검증. Phase 3 종료."`
   - 3회 실패 → `"status": "error"` + error_message

## 금지사항

- **재작업 안내 없이 Phase H를 종료하지 마라.** 사용자가 수정 요청 시 어디서 재실행하는지 알아야 한다.
- **기존 테스트를 깨뜨리지 마라.**
