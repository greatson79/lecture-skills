# Step 1: dry-run-phase-a-to-d

## 읽어야 할 파일

- `phases/4-e2e-test/fixture/request.md`
- `output/2026-05-ga4-workshop/lecture-sot.yml`
- `skill/modules/phase-a-intake/prompt.md`
- `skill/modules/phase-b-design/prompt.md`
- `skill/modules/phase-c-research/prompt.md`
- `skill/modules/phase-d-spine/prompt.md`
- `skill/modules/phase-d-spine/time-budgeting.md`

## 작업

픽스처 요청을 기반으로 Phase A~D를 시뮬레이션 실행하고 SOT를 채운다.

**주의**: 이 step은 사용자 게이트(Hook 1~3)를 자동 통과 처리한다. 실제 사용 시에는 각 Hook에서 blocked 상태로 멈춘다.

### 실행 순서

1. **Phase A 시뮬레이션**: fixture/request.md를 인테이크로 처리 → `SOT.intake` 작성
2. Hook 1 자동 통과 (E2E 테스트 모드)
3. **Phase B 시뮬레이션**: → `SOT.design` 작성 (outcomes 2~3개)
4. Hook 2 자동 통과
5. **Phase C 시뮬레이션**: 리서치 에이전트 없이 example.yml의 research 섹션 재활용 → `SOT.research` 채움
6. **Phase D 시뮬레이션**: time-budgeting.md의 90분 패턴 적용 → `SOT.spine` 작성
7. Hard Rule 1 검증: `verify_hard_rules.py output/2026-05-ga4-workshop/lecture-sot.yml`
8. Hook 3 자동 통과

모든 변경사항은 `output/2026-05-ga4-workshop/lecture-sot.yml`에 저장.

## Acceptance Criteria

```bash
python3 -c "
import yaml
from pathlib import Path
data = yaml.safe_load(Path('output/2026-05-ga4-workshop/lecture-sot.yml').read_text())
assert data['meta']['status'] == 'phase_d_complete'
assert data['intake']['audience']['role']
assert len(data['design']['outcomes']) >= 2
assert len(data['spine']['blocks']) >= 5
total = sum(b['duration_min'] for b in data['spine']['blocks'])
assert abs(total - 90) <= 5, f'시간 오차: {total}'
print('OK — Phase A~D 완료')
"
python3 scripts/validators/verify_hard_rules.py output/2026-05-ga4-workshop/lecture-sot.yml
```

## 검증 절차

1. AC 모두 exit 0
2. `phases/4-e2e-test/index.json` 업데이트:
   - 성공 → `"status": "completed"`, `"summary": "Phase A~D 시뮬레이션 완료, Hard Rule 1 통과"`
   - 3회 실패 → `"status": "error"` + error_message
