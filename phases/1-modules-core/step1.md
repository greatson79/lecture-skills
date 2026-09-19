# Step 1: phase-b-design

## 읽어야 할 파일

- `/CLAUDE.md`
- `/docs/PRD.md` 섹션 4 (Phase B 백워드 설계)
- `/docs/ADR.md` ADR-001 (시간 척추 우선), ADR-011 (교안 스크립트 깊이)
- `skill/sot/schema.yml` (design 섹션 구조)
- `skill/sot/example.yml` (design 섹션 참조)
- `skill/modules/_module-contract.md`
- `skill/modules/phase-a-intake/README.md` (Step 0 산출물 — 선행 모듈)

## 작업

`skill/modules/phase-b-design/` 폴더를 생성하고 백워드 설계 모듈을 완성한다.

### 생성할 파일

#### 1. `skill/modules/phase-b-design/README.md`

frontmatter:
```yaml
module_id: phase-b-design
prerequisite_status: phase_a_complete
reads_sot: [meta, intake]
writes_sot: [design]
invokes_agents: []
parallel_execution: false
hooks: [hook_2_design_confirm]
on_complete: phase_b_complete
on_error: phase_b_error
on_blocked: phase_b_blocked
```

본문 필수 섹션:
1. 모듈 한 줄 요약
2. 입력 (meta, intake에서 읽는 필드)
3. 출력 (design 섹션 전체: outcomes, assessments, moves)
4. 실행 절차 요약
5. 검증
6. 금지사항
7. 예시

#### 2. `skill/modules/phase-b-design/prompt.md`

UbD(백워드 설계) 기반 절차. 핵심:

1. `SOT.intake.audience`와 `SOT.intake.duration`을 읽어 맥락 파악
2. **학습목표(outcomes) 도출** — Bloom 동사 기반, 2~4개, SMART 원칙
   - `apply`/`analyze`/`create` 수준 동사 우선 (실무자 대상)
   - "이해한다", "알게 된다" 같은 모호 동사 자동 치환 규칙 포함
   - 90분 기준 최대 3개, 초과 시 경고
3. **평가 증거(assessments) 설계** — 각 outcome당 1~2개
   - 타입: quiz/activity/output/observation 중 택
   - 강의 내에서 달성 여부 확인 불가한 목표 → 목표 수정 요청
4. **교수 전략(moves) 설계** — lecture/worked_example/practice/discussion 중 택
   - 백워드 원칙: 평가 증거를 먼저 정한 뒤 전략 선택
   - 교수 전략 먼저 정하는 것 금지 (ADR-001)
5. SOT.design 작성 후 `status: phase_b_complete`
6. `blocked` + Hook 2

**에러 처리:**
- SOT.intake 없이 진입 → 강제 차단
- 모호 동사 사용 → 자동 치환 + 사용자 확인
- 평가 증거 설계 불가 목표 → 목표 수정 요청

#### 3. `skill/modules/phase-b-design/bloom-verbs.md`

Bloom 분류표 동사 목록 — 수준별 측정 가능 동사 참조표.
Claude가 학습목표 작성 시 이 파일을 참조한다.

| 수준 | 동사 예시 |
|------|----------|
| remember | 나열한다, 정의한다, 식별한다 |
| understand | 설명한다, 요약한다, 분류한다 |
| apply | 실행한다, 적용한다, 계산한다, 사용한다 |
| analyze | 분석한다, 비교한다, 구분한다, 도출한다 |
| evaluate | 평가한다, 판단한다, 정당화한다 |
| create | 설계한다, 구성한다, 개발한다, 제안한다 |

#### 4. `skill/modules/phase-b-design/examples/ga4-workshop.yml`

example.yml에서 `meta`, `intake`, `design` 섹션만 추출.
`meta.status: phase_b_complete`.
outcomes 2~3개, assessments와 moves 포함 완성 상태.

## Acceptance Criteria

```bash
python3 scripts/validators/module_contract_check.py phase-b-design
python3 scripts/validators/md_lint.py skill/modules/phase-b-design/
python3 -c "
import yaml
from pathlib import Path
data = yaml.safe_load(Path('skill/modules/phase-b-design/examples/ga4-workshop.yml').read_text())
assert 'design' in data, 'design 섹션 없음'
assert len(data['design']['outcomes']) >= 2, 'outcomes 부족'
for o in data['design']['outcomes']:
    assert o['bloom'] in ['remember','understand','apply','analyze','evaluate','create'], f'bloom 값 오류: {o}'
print('OK')
"
python3 -m pytest scripts/validators/tests/ -q
```

## 검증 절차

1. AC 모두 exit 0
2. bloom-verbs.md가 6단계 전부 포함하는지 확인
3. prompt.md가 "평가 먼저 → 전략 나중" 순서를 명확히 강제하는지 확인
4. `phases/1-modules-core/index.json` 업데이트:
   - 성공 → `"status": "completed"`, `"summary": "phase-b-design 모듈 완성: UbD 절차+bloom-verbs+examples"`
   - 3회 실패 → `"status": "error"` + error_message

## 금지사항

- **교수 전략(moves)을 outcomes보다 먼저 쓰지 마라.** UbD 역방향 설계 원칙 위반.
- **모호 동사("이해한다", "알게 된다")를 outcomes에 허용하지 마라.** prompt.md에 자동 치환 규칙 포함.
- **SOT.intake 없이 Phase B 진입을 허용하지 마라.** prerequisite_status: phase_a_complete 강제.
- **기존 테스트를 깨뜨리지 마라.**
