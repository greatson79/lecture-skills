---
module_id: phase-a-intake
prerequisite_status: phase_a_ready
reads_sot:
  - meta
writes_sot:
  - intake
invokes_agents: []
parallel_execution: false
hooks:
  - hook_1_intake_confirm
on_complete: phase_a_complete
on_error: phase_a_error
on_blocked: phase_a_blocked
---

# phase-a-intake

사용자 요청에서 강의 설계 요구사항을 완전 수집한다.

## 입력

- `meta`: 강의 제목, 현재 status, 전체 시간 (읽기 전용)

## 출력

`intake` 섹션에 다음을 쓴다:

- `audience.role`: 대상 역할 (예: "마케팅 실무자")
- `audience.level`: 수준 — enum: beginner / intermediate / advanced / mixed
- `audience.count`: 예상 인원수 (정수 ≥ 1)
- `audience.prior_knowledge`: 사전 지식 설명 (자유 텍스트)
- `audience.motivation`: 학습 동기 (자유 텍스트)
- `duration.total_min`: 전체 강의 시간 (정수 ≥ 30)
- `duration.sessions`: 차시 목록 (단회차면 빈 배열 `[]`)
- `format`: 강의 형식 — enum: online / offline / hybrid
- `constraints`: 환경 제약 목록 (예: ["프로젝터 있음", "인터넷 있음"])
- `deliverables`: 원하는 산출물 목록 (기본값: 7종 전체)
- `extensions`: 확장 옵션 (강의 산출물 외 부가 결과물 선택) — `intake` 섹션 하위에 기록
  - `extensions.nlm_report`: NotebookLM 요약보고서 생성 여부 (bool, 기본값 `false`)
  - `extensions.cardnews`: 홍보 카드뉴스 생성 여부 (bool, 기본값 `false`)
  - `extensions.sns.facebook`: 페이스북 홍보 문구 생성 여부 (bool, 기본값 `false`)
  - `extensions.sns.instagram`: 인스타그램 홍보 문구 생성 여부 (bool, 기본값 `false`)
  - `extensions.sns.blog`: 블로그 홍보 문구 생성 여부 (bool, 기본값 `false`)

> `extensions`는 `intake` 섹션의 하위 필드이므로 `writes_sot`의 `intake` 선언으로 이미 포함된다. 별도 top-level 선언을 추가하지 않는다(스키마 top-level 섹션이 아니므로 contract check 위반).

`meta.status`를 `phase_a_complete`로 업데이트한다.

## 실행 절차 요약

상세 절차는 `prompt.md` 참조.

1. 사용자 초기 요청에서 주제·대상·시간 파악
2. 빠진 정보를 `AskUserQuestion`으로 질문 (최대 3개 압축)
3. 필수 정보(주제·대상·시간) 확보 후 확장 옵션 수집 (`AskUserQuestion` 1문항 복수선택: NLM 요약보고서 / 홍보 카드뉴스 / SNS 페이스북·인스타그램·블로그). 미선택 시 모두 `false`
4. 인스타그램 선택 + 카드뉴스 미선택 시: 카드뉴스 자동 포함 안내 (캡션이 카드뉴스 이미지에 의존). 거부 시 텍스트 캡션만
5. 모든 필수 정보 확보 후 SOT.intake 작성 (`extensions` 포함)
6. `meta.status: phase_a_complete` 업데이트
7. `blocked` + `blocked_reason: "인테이크 카드 사용자 확인 필요"` → Hook 1

## 검증

```bash
python3 scripts/validators/module_contract_check.py phase-a-intake
python3 scripts/validators/md_lint.py skill/modules/phase-a-intake/
python3 -c "
import yaml
from pathlib import Path
data = yaml.safe_load(Path('skill/modules/phase-a-intake/examples/ga4-workshop.yml').read_text())
assert 'meta' in data and 'intake' in data
assert data['meta']['status'] == 'phase_a_complete'
print('OK')
"
```

## 금지사항

- `AskUserQuestion` 없이 대상·시간·형식을 임의 결정 불가 — 비전문가 강사의 강의는 대상·시간이 맞지 않으면 전체 설계가 무너진다
- 인테이크 없이 Phase B 진행 금지
- `design`, `research`, `spine`, `content`, `artifacts`, `validation` 섹션 수정 불가 (reads/writes_sot 외 섹션)
- `prompt.md`를 요약 수준으로 작성 금지 — Claude가 이 파일을 읽고 실제 Phase A를 실행하므로 절차가 명확해야 한다

## 예시

`examples/ga4-workshop.yml` — GA4 90분 워크숍 meta + intake 섹션 완성 예시
