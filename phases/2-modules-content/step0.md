# Step 0: phase-e-content

## 읽어야 할 파일

- `/CLAUDE.md`
- `/docs/PRD.md` 섹션 4 (Phase E), 섹션 4-3 (교안 스크립트 깊이 기준)
- `/docs/ADR.md` ADR-007 (직렬 강제), ADR-011 (낭독 가능 수준)
- `skill/sot/schema.yml` (content 섹션 구조 — slides, activities)
- `skill/sot/example.yml` (content 섹션 완성 예시)
- `skill/modules/_module-contract.md`
- `skill/modules/phase-d-spine/README.md` (선행 모듈)

## 작업

`skill/modules/phase-e-content/` 폴더를 생성하고 콘텐츠 저작 모듈을 완성한다.

**핵심**: 비전문가 강사가 교안을 처음부터 끝까지 읽으면서 진행할 때 청중이 전문가로 인식할 수준의 완전 스크립트를 생성하는 것이 이 모듈의 목적이다.

### 생성할 파일

#### 1. `skill/modules/phase-e-content/README.md`

frontmatter:
```yaml
module_id: phase-e-content
prerequisite_status: phase_d_complete
reads_sot: [meta, intake, design, research, spine]
writes_sot: [content]
invokes_agents: []
parallel_execution: false
hooks: []
on_complete: phase_e_complete
on_error: phase_e_error
on_blocked: phase_e_blocked
```

#### 2. `skill/modules/phase-e-content/prompt.md`

Phase E 실행 절차 (직렬 강제):

1. SOT 전체(meta~spine) 읽기
2. spine.blocks를 B1부터 **순서대로** 처리 (병렬화 금지)
3. 각 슬라이드 슬롯마다 다음 모두 작성:
   - `title`: 슬라이드 제목 (메시지 1개 원칙)
   - `body`: 불릿 ≤ 7개 (Hard Rule 3)
   - `visuals`: 권장 시각 자료 설명
   - `script`:
     - `explain_simple`: 읽으면 바로 전달 가능한 완성 문장 (암기 불필요 수준)
     - `analogy`: 청중 이해 실패 시 즉시 꺼낼 비유 (필수)
     - `fallback_phrase`: 모르는 질문 받았을 때 graceful하게 넘기는 문장 (필수)
     - `transition`: 다음 슬라이드로 자연스럽게 이어지는 연결 문장 (필수)
   - `outcome_refs`: 연결된 학습목표 ID
4. 각 activity 슬롯마다:
   - `goal`, `duration_min`, `raw_min`, `materials`, `steps`, `contingency` 모두 작성 (Hard Rule 4)
   - `duration_min >= raw_min * 1.2` 확인 (Hard Rule 6)
5. research.evidence_pack에서 관련 증거를 script.explain_simple과 핸드아웃 근거로 활용
6. **용어 일관성**: 첫 슬라이드에서 핵심 용어 확정 → 이후 슬라이드에서 동일 표기
7. 인라인 검증:
   - body 불릿 수 > 7 → 즉시 축소
   - activity 5요소 미충족 → 즉시 보완
   - script 4개 필드 누락 → 즉시 보완
8. SOT.content 작성 후 `status: phase_e_complete`

**에러 처리:**
- research 없이 통계/수치 인용 시도 → 플레이스홀더로 처리 + 경고
- spine 수정 시도 → 차단 (spine은 락됨)
- script 필드 누락 슬라이드 → 불완전 처리, Phase F 진입 차단

#### 3. `skill/modules/phase-e-content/script-template.md`

슬라이드 스크립트 작성 가이드. Claude가 각 슬라이드 script를 쓸 때 참조.

포함 내용:
- explain_simple 작성 원칙 (평균 2~4문장, 전문용어 등장 시 즉시 정의)
- analogy 유형 (일상 비유 / 직업 비유 / 역사 사례)
- fallback_phrase 예시 문장 5개
  - "좋은 질문입니다. 잠깐 메모해두고 Q&A 시간에 더 자세히 다루겠습니다."
  - "이 부분은 저도 계속 공부하고 있는 영역인데요, 지금 제가 아는 선에서 말씀드리면..."
  - "정확한 답변을 드리기 위해 자료를 한 번 확인해볼게요."
  - "그 질문은 오늘 범위를 조금 넘어가는데, 핸드아웃 뒷면에 참고자료를 적어드렸습니다."
  - "솔직히 말씀드리면 제가 확신이 없어서, 오늘 이후에 확인하고 공유드리겠습니다."
- transition 유형별 예시

#### 4. `skill/modules/phase-e-content/examples/ga4-workshop.yml`

example.yml에서 meta~content 섹션 포함.
`meta.status: phase_e_complete`.
슬라이드 3~4개 + 활동 1개를 완전히 채운 상태.
각 슬라이드 script에 explain_simple/analogy/fallback_phrase/transition 모두 포함.

## Acceptance Criteria

```bash
python3 scripts/validators/module_contract_check.py phase-e-content
python3 scripts/validators/md_lint.py skill/modules/phase-e-content/
python3 -c "
import yaml
from pathlib import Path
data = yaml.safe_load(Path('skill/modules/phase-e-content/examples/ga4-workshop.yml').read_text())
slides = data['content']['slides']
for s in slides:
    assert len(s['body']) <= 7, f'불릿 초과: {s[\"id\"]}'
    sc = s.get('script', {})
    for f in ['explain_simple','analogy','fallback_phrase','transition']:
        assert sc.get(f), f'{s[\"id\"]} script.{f} 누락'
activities = data['content']['activities']
for a in activities:
    for f in ['goal','duration_min','raw_min','materials','steps','contingency']:
        assert a.get(f), f'{a[\"id\"]} {f} 누락'
    assert a['duration_min'] >= a['raw_min'] * 1.2, f'{a[\"id\"]} 버퍼 부족'
print('OK')
"
python3 -m pytest scripts/validators/tests/ -q
```

## 검증 절차

1. AC 모두 exit 0
2. examples의 script 필드가 실제 강단에서 읽을 수 있는 수준인지 사람이 확인
3. script-template.md의 fallback_phrase가 5개 이상인지 확인
4. `phases/2-modules-content/index.json` 업데이트:
   - 성공 → `"status": "completed"`, `"summary": "phase-e-content 모듈 완성: 완전 스크립트 저작 절차+script-template+examples"`
   - 3회 실패 → `"status": "error"` + error_message

## 금지사항

- **병렬로 슬라이드를 생성하는 절차를 쓰지 마라.** prompt.md에 "순서대로 처리" 명시. 이유: 용어·톤 일관성.
- **script 4개 필드(explain_simple/analogy/fallback_phrase/transition)를 선택사항으로 만들지 마라.** 비전문가 강사의 핵심 지원 수단이다.
- **spine.blocks를 수정하는 절차를 쓰지 마라.** spine은 Phase D에서 락됨.
- **기존 테스트를 깨뜨리지 마라.**
