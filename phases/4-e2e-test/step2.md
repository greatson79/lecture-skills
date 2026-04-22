# Step 2: dry-run-phase-e-to-g

## 읽어야 할 파일

- `output/2026-05-ga4-workshop/lecture-sot.yml` (Step 1 산출물)
- `skill/modules/phase-e-content/prompt.md`
- `skill/modules/phase-e-content/script-template.md`
- `skill/modules/phase-f-artifacts/prompt.md`
- `skill/modules/phase-g-validate/prompt.md`
- `skill/modules/phase-g-validate/hard-rules.md`

## 작업

Phase E~G를 시뮬레이션 실행한다.

### 실행 순서

1. **Phase E 시뮬레이션**: SOT.spine의 각 블록을 순서대로 처리
   - 슬라이드 3~5개, 활동 1개 완전 저작 (script 4개 필드 모두 포함)
   - 나머지 슬롯은 플레이스홀더로 처리 (E2E 테스트 범위 축소)
   - SOT.content 작성

2. **Phase F 시뮬레이션**: 실제 docx/pptx 생성 대신 파일 경로만 SOT.artifacts에 기록
   - `output/2026-05-ga4-workshop/교안.docx` 등 경로 기록
   - 실제 파일은 빈 텍스트 파일로 생성 (내용 검증 제외)

3. **Phase G1 실행**: `verify_hard_rules.py` 실제 실행
4. **Phase G2/G3 시뮬레이션**: 에이전트 소환 없이 example 기반 이슈 목록 SOT.validation에 기록
5. `status: phase_g_complete`

## Acceptance Criteria

```bash
python3 -c "
import yaml
from pathlib import Path
data = yaml.safe_load(Path('output/2026-05-ga4-workshop/lecture-sot.yml').read_text())
assert data['meta']['status'] == 'phase_g_complete'
# 콘텐츠 검증
slides = data['content']['slides']
for s in slides[:3]:  # 첫 3개만 완전 검증
    sc = s.get('script', {})
    for f in ['explain_simple','analogy','fallback_phrase','transition']:
        assert sc.get(f), f'{s[\"id\"]} script.{f} 누락'
# Hard Rules
assert 'hard_rules' in data['validation']
print('OK — Phase E~G 완료')
"
python3 scripts/validators/verify_hard_rules.py output/2026-05-ga4-workshop/lecture-sot.yml
python3 scripts/validators/sot_validate.py output/2026-05-ga4-workshop/lecture-sot.yml
```

## 검증 절차

1. AC 모두 exit 0
2. `phases/4-e2e-test/index.json` 업데이트:
   - 성공 → `"status": "completed"`, `"summary": "Phase E~G 시뮬레이션 완료, Hard Rules 통과, SOT 검증 통과"`
   - 3회 실패 → `"status": "error"` + error_message
