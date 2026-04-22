# Step 0: fixture-setup

## 읽어야 할 파일

- `/CLAUDE.md`
- `skill/SKILL.md`
- `skill/sot/schema.yml`
- `skill/modules/phase-a-intake/prompt.md`

## 작업

E2E 테스트용 픽스처를 설정한다.

### 1. `phases/4-e2e-test/fixture/request.md` 생성

사용자 요청 시뮬레이션:
```
강의 기획해줘.
- 주제: GA4(Google Analytics 4) 도입 워크숍
- 대상: 마케팅 실무자, 중급 수준, 12명, 사내 교육
- 시간: 90분 단발
- 형식: 오프라인, 프로젝터 있음, 인터넷 있음
- 목적: 팀이 실제로 GA4 이벤트를 설계하고 사용할 수 있도록
```

### 2. `output/2026-05-ga4-workshop/` 폴더 생성

`lecture-sot.yml` 초기 파일 생성:
```yaml
meta:
  title: "GA4 도입 워크숍 — 마케팅팀"
  status: phase_a_ready
  duration_min: 90
intake: {}
design: {}
research: {}
spine: {}
content: {}
artifacts: {}
validation: {}
```

### 3. 스킬 모듈 설치 확인

```bash
python3 scripts/validators/module_contract_check.py
python3 -m pytest scripts/validators/tests/ -q
```

## Acceptance Criteria

```bash
test -f phases/4-e2e-test/fixture/request.md
test -f output/2026-05-ga4-workshop/lecture-sot.yml
python3 scripts/validators/sot_validate.py output/2026-05-ga4-workshop/lecture-sot.yml --partial 2>/dev/null || python3 -c "
import yaml
from pathlib import Path
data = yaml.safe_load(Path('output/2026-05-ga4-workshop/lecture-sot.yml').read_text())
assert data['meta']['status'] == 'phase_a_ready'
print('OK')
"
python3 scripts/validators/module_contract_check.py
```

## 검증 절차

1. AC 모두 exit 0
2. `phases/4-e2e-test/index.json` 업데이트:
   - 성공 → `"status": "completed"`, `"summary": "E2E 픽스처 + 초기 SOT 생성 완료"`
   - 3회 실패 → `"status": "error"` + error_message
