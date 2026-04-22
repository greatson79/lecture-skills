# Step 0: phase-a-intake

## 읽어야 할 파일

- `/CLAUDE.md` (CRITICAL 규칙)
- `/docs/PRD.md` 섹션 4 (Phase A 상세)
- `/docs/ARCHITECTURE.md` 섹션 4 (에이전트 격리 원칙)
- `/docs/ADR.md` ADR-002, ADR-011
- `skill/sot/schema.yml` (intake 섹션 구조 확인)
- `skill/sot/example.yml` (완성 예시 — intake 섹션 참조)
- `skill/modules/_module-contract.md` (모듈 계약 규약)
- `skill/modules/_sample/README.md` (모듈 구조 참조 템플릿)

## 작업

`skill/modules/phase-a-intake/` 폴더를 생성하고 인테이크 모듈을 완성한다.

### 생성할 파일

#### 1. `skill/modules/phase-a-intake/README.md`

frontmatter:
```yaml
module_id: phase-a-intake
prerequisite_status: phase_a_ready
reads_sot: [meta]
writes_sot: [meta, intake]
invokes_agents: []
parallel_execution: false
hooks: [hook_1_intake_confirm]
on_complete: phase_a_complete
on_error: phase_a_error
on_blocked: phase_a_blocked
```

본문 필수 섹션 (순서 준수):
1. **모듈 한 줄 요약** — "사용자 요청에서 강의 설계 요구사항을 완전 수집한다"
2. **입력** — `meta` 섹션에서 읽는 필드 명시
3. **출력** — `intake` 섹션에 쓰는 필드 전체 (audience, duration, format, constraints, deliverables)
4. **실행 절차 요약** — prompt.md 참조
5. **검증** — `sot_validate.py`로 intake 섹션 확인
6. **금지사항** — 인테이크 없이 Phase B 진행 금지, 대상·시간 임의 결정 금지 명시
7. **예시** — examples/ 경로 안내

#### 2. `skill/modules/phase-a-intake/prompt.md`

비전문가 강사를 위한 인테이크 절차. Claude가 이 파일을 읽고 Phase A를 실행한다.

**핵심 절차 (반드시 포함):**

1. 사용자 초기 요청 파싱 — 주제/대상/시간 세 가지 중 어떤 것이 있고 없는지 파악
2. 빠진 정보는 `AskUserQuestion`으로 질문 — 한 번에 최대 3개로 압축
3. 질문 포함 사항:
   - 대상 역할·수준·인원수·사전 지식·동기 (audience)
   - 총 시간·차시 구성 (duration)
   - 형식 (온/오프라인), 제약 조건 (장비, 인터넷 등)
   - 원하는 산출물 확인 (기본값: 7종 전체)
4. 에러 처리:
   - 강의 시간 < 30분 → 안내 후 계속 여부 질문
   - 강의 시간 > 8시간 → 다회차 분리 권고
   - 대상이 극단적으로 이질적 → 페르소나 분리 제안
   - 주제가 민감하거나 비윤리적 → 진행 거부
   - 주제가 너무 광범위 → 범위 좁히기 질문 3개 이내
5. 모든 필수 정보 확보 후 SOT.intake 작성
6. `status: phase_a_complete` 로 업데이트
7. `blocked` + `blocked_reason: "인테이크 카드 사용자 확인 필요"` → Hook 1

**SOT.intake 작성 시 주의:**
- `audience.level` 은 enum: beginner/intermediate/advanced/mixed
- `duration.total_min` 은 정수 ≥ 30
- `deliverables` 기본값: `["교안", "큐시트", "qa-guide", "prep-guide", "슬라이드", "핸드아웃", "워크시트", "복습과제"]`

#### 3. `skill/modules/phase-a-intake/examples/ga4-workshop.yml`

`skill/sot/example.yml`에서 `meta`와 `intake` 섹션만 추출한 예시 파일.
나머지 섹션(design, research 등)은 포함하지 않는다.
`meta.status: phase_a_complete`로 설정.

## Acceptance Criteria

```bash
# 모듈 계약 검증
python3 scripts/validators/module_contract_check.py phase-a-intake

# 마크다운 유효성
python3 scripts/validators/md_lint.py skill/modules/phase-a-intake/

# examples/ 파일이 SOT 스키마 부분 유효 (meta+intake만)
python3 -c "
import yaml
from pathlib import Path
data = yaml.safe_load(Path('skill/modules/phase-a-intake/examples/ga4-workshop.yml').read_text())
assert 'meta' in data and 'intake' in data, 'meta/intake 섹션 없음'
assert data['meta']['status'] == 'phase_a_complete', 'status 불일치'
print('OK')
"

# 단위 테스트 유지
python3 -m pytest scripts/validators/tests/ -q
```

## 검증 절차

1. AC 커맨드 모두 exit 0
2. prompt.md에 에러 처리 6가지 케이스가 명시되었는지 확인
3. examples/ga4-workshop.yml이 실제 강의에서 나올 법한 자연스러운 데이터인지 확인
4. `phases/1-modules-core/index.json` 업데이트:
   - 성공 → `"status": "completed"`, `"summary": "phase-a-intake 모듈 완성: README+prompt+examples 생성"`
   - 3회 실패 → `"status": "error"` + error_message

## 금지사항

- **`AskUserQuestion` 없이 대상·시간을 임의 결정하지 마라.** 이유: 비전문가 강사의 강의는 대상·시간이 맞지 않으면 전체 설계가 무너진다.
- **prompt.md를 요약 수준으로 쓰지 마라.** Claude가 이 파일을 읽고 실제로 Phase A를 실행하므로, 절차가 명확하고 완전해야 한다.
- **SOT schema.yml을 수정하지 마라.** Phase 0에서 확정됨.
- **기존 테스트를 깨뜨리지 마라.**
