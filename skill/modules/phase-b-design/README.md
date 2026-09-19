---
module_id: phase-b-design
prerequisite_status: phase_a_complete
reads_sot:
  - meta
  - intake
writes_sot:
  - design
invokes_agents: []
parallel_execution: false
hooks:
  - hook_2_design_confirm
on_complete: phase_b_complete
on_error: phase_b_error
on_blocked: phase_b_blocked
---

# phase-b-design

UbD(백워드 설계) 원칙에 따라 학습목표 → 평가증거 → 교수전략 순서로 강의 설계를 확정한다.

## 입력

- `meta`: 현재 status 확인 (`phase_a_complete` 필요)
- `intake.audience`: 대상 역할, 수준, 인원, 사전 지식, 동기
- `intake.duration`: 전체 강의 시간, 차시 구성
- `intake.format`: 온라인/오프라인/하이브리드
- `intake.constraints`: 환경 제약

## 출력

`design` 섹션에 다음을 쓴다:

### outcomes (학습목표)

- `id`: O1, O2, ... 형식
- `statement`: 측정 가능 동사로 완성된 학습목표 문장
- `bloom`: remember / understand / apply / analyze / evaluate / create 중 하나
- `evidence_refs`: 이 목표를 평가하는 assessment/activity ID 목록

### assessments (평가 증거)

- `id`: A1, A2, ... 또는 ACT1, ACT2, ... 형식
- `type`: quiz / practice / peer_review / output / observation 중 하나
- `targets`: 평가 대상 outcome ID 목록
- `description`: 평가 방법 구체적 설명

### moves (교수 전략)

- `id`: M1, M2, ... 형식
- `type`: lecture / worked_example / practice / discussion 중 하나
- `serves`: 이 전략이 지원하는 outcome ID 목록
- `minutes`: 소요 예상 시간 (정수)

## 실행 절차 요약

상세 절차는 `prompt.md` 참조.

1. `SOT.meta.status == phase_a_complete` 확인 — 미충족 시 즉시 차단
2. `SOT.intake` 읽어 대상·시간·맥락 파악
3. Bloom 분류 기반 학습목표(outcomes) 2~4개 도출
4. 각 목표마다 평가 증거(assessments) 1~2개 설계
5. 평가 증거를 달성하기 위한 교수 전략(moves) 설계
6. `SOT.design` 작성, `meta.status: phase_b_complete` 업데이트
7. `blocked` + Hook 2

## 검증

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
```

## 금지사항

- **교수 전략(moves)을 outcomes보다 먼저 결정하는 것 금지** — UbD 백워드 원칙 위반
- **모호 동사 허용 금지** — "이해한다", "알게 된다", "알 수 있다" → 측정 가능 동사로 자동 치환
- **평가 증거 없는 학습목표 허용 금지** — 강의 내 달성 확인 불가 목표는 수정 요청
- **SOT.intake 없이 진입 허용 금지** — prerequisite_status: phase_a_complete 강제
- **design 외 SOT 섹션 쓰기 금지**

## 예시

`examples/ga4-workshop.yml` — GA4 마케팅팀 90분 워크숍 설계 완성 예시
