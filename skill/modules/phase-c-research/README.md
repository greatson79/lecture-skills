---
module_id: phase-c-research
prerequisite_status: phase_b_complete
reads_sot:
  - meta
  - intake
  - design
writes_sot:
  - research
invokes_agents:
  - researcher-stat
  - researcher-case
  - researcher-faq
  - researcher-counter
  - researcher-citation
parallel_execution: true
hooks: []
on_complete: phase_c_complete
on_error: phase_c_error
on_blocked: phase_c_blocked
---

# phase-c-research

5개 서브에이전트를 병렬 실행하여 도메인 리서치를 수집하고 `SOT.research.evidence_pack`에 저장한다. 메인 Claude는 직접 WebSearch를 실행하지 않는다 — 컨텍스트 오염 방지.

## 에이전트 격리 원칙

**각 에이전트가 받는 것:**
- 강의 주제, 대상 역할·수준, 학습목표 요약 (텍스트)
- 담당 검색 축 (stat / case / faq / counter / citation)

**각 에이전트가 받지 않는 것:**
- SOT 파일 원본
- 다른 에이전트의 검색 결과
- 본 대화 컨텍스트

**각 에이전트가 반환하는 것:**
- 정제된 `evidence_pack` 배열 (raw 검색 결과 금지)

## 입력

- `meta`: 현재 status 확인 (`phase_b_complete` 필요), 강의 제목
- `intake.audience`: 대상 역할·수준 (에이전트 브리핑에 전달)
- `design.outcomes`: 학습목표 목록 (에이전트 브리핑에 전달, relevance 매핑용)

## 출력

`research` 섹션에 다음을 쓴다:

### evidence_pack

각 항목:
- `id`: E1, E2, ... 형식
- `type`: stat / case / faq / counter / citation 중 하나
- `content`: 정제된 증거 내용 (한 문장~두 문장, 수치·출처 포함)
- `source`: URL (에이전트가 수집한 실제 출처)
- `year`: 출처 발행 연도 (정수)
- `relevance`: 관련 outcome ID 목록 (예: [O1, O2])

5개 축에서 각 2~3개 이상 수집을 목표로 한다. 실패한 축은 빈 배열이 허용된다.

## 실행 절차 요약

상세 절차는 `prompt.md` 참조.

1. `SOT.meta.status == phase_b_complete` 확인 — 미충족 시 즉시 차단
2. `SOT.meta`, `SOT.intake`, `SOT.design` 읽어 에이전트 브리핑 준비
3. `agent-prompt.md` 템플릿에 실제 값을 채워 5개 에이전트 브리핑 완성
4. 5개 서브에이전트 **병렬** 소환 (각자 독립 검색 축 담당)
5. 각 에이전트 결과를 `evidence_pack`에 병합 (ID 중복 없이 순번 부여)
6. 실패 에이전트 처리: 1회 재시도 → 실패 시 해당 축 빈 배열 기록 + 경고 메시지
7. `SOT.research` 작성, `meta.status: phase_c_complete` 업데이트

## 검증

```bash
python3 scripts/validators/module_contract_check.py phase-c-research
python3 scripts/validators/md_lint.py skill/modules/phase-c-research/
python3 -c "
import yaml
from pathlib import Path
data = yaml.safe_load(Path('skill/modules/phase-c-research/examples/ga4-workshop.yml').read_text())
assert 'research' in data, 'research 섹션 없음'
ep = data['research']['evidence_pack']
types = {e['type'] for e in ep}
assert types >= {'stat','case','faq'}, f'필수 축 누락: {types}'
for e in ep:
    assert e.get('source'), f'출처 없는 항목: {e}'
print('OK')
"
```

## 금지사항

- **메인 Claude가 WebSearch 직접 실행 금지** — 반드시 서브에이전트에 위임 (ADR-006)
- **에이전트에게 SOT 원본 전달 금지** — 주제·대상·학습목표 요약만 전달
- **raw 검색 결과를 SOT에 저장 금지** — 에이전트가 정제된 evidence_pack 형식으로만 반환
- **출처 없는 수치·사실 허용 금지** — source 필드 필수
- **research 외 SOT 섹션 쓰기 금지**

## 예시

`examples/ga4-workshop.yml` — GA4 마케팅팀 90분 워크숍 리서치 완성 예시 (5축 모두 포함)
