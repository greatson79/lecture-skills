---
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
---

# Phase E: 콘텐츠 저작

확정된 시간 척추(spine)의 각 슬롯을 완전 스크립트 수준으로 채운다. 비전문가 강사가 교안을 처음부터 끝까지 읽으면서 진행할 때 청중이 해당 도메인 전문가로 인식할 수 있는 수준이어야 한다.

## 입력

| SOT 섹션 | 사용 필드 |
|----------|---------|
| meta | title, duration_min |
| intake | audience.level, audience.role, format |
| design | outcomes, assessments |
| research | evidence_pack (evidence ID → script 근거) |
| spine | total_min, blocks (slide_slots, activity_ref, type) |

## 출력 (SOT.content)

```yaml
content:
  glossary:
    - term: "핵심 용어"
      definition: "정의 문장"
  slides:
    - id: S1
      block_ref: B1
      outcome_refs: [O1]
      title: "슬라이드 제목"
      body:
        - "불릿 1 (최대 7개)"
      visuals: ["권장 시각 자료 설명"]
      script:
        explain_simple: "읽으면 바로 전달되는 완성 문장"
        analogy: "이해 실패 시 꺼낼 비유"
        fallback_phrase: "모르는 질문 받았을 때 graceful하게 넘기는 문장"
        transition: "다음 슬라이드로 자연스럽게 이어지는 연결 문장"
  activities:
    - id: ACT1
      block_ref: B4
      goal: "활동 목표"
      duration_min: 25
      raw_min: 20
      materials: ["준비물"]
      steps: ["단계별 지시사항"]
      contingency: "시간 부족 시 대응"
```

## 실행 절차 요약

상세 절차는 `prompt.md` 참조.

1. SOT 전체(meta~spine) 읽기
2. 첫 슬라이드에서 glossary 확정 → 이후 동일 표기 유지
3. spine.blocks를 B1부터 **순서대로** 처리 (병렬화 금지)
4. 각 슬라이드: title/body(≤7)/visuals/script(4개 필드 모두) 작성
5. 각 activity: 5요소 + duration_min ≥ raw_min × 1.2 확인
6. 인라인 Hard Rule 검증 (규칙 3·4·6)
7. SOT.content 작성 → status: phase_e_complete

## 검증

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
```

## 금지사항

- **spine 수정** — Phase D에서 락됨. slide_slots 변경, block 추가/삭제 일체 금지
- **병렬 슬라이드 생성** — 반드시 B1부터 순서대로 처리
- **script 4개 필드를 선택사항으로 취급** — explain_simple/analogy/fallback_phrase/transition 모두 필수
- **research 없이 통계·수치 생성** — evidence_pack에 없는 숫자는 플레이스홀더 처리
- **SOT 외 파일 직접 수정**

## 예시

`examples/ga4-workshop.yml` — GA4 마케팅팀 90분 워크숍, 슬라이드 3개 + 활동 1개 완전 작성 예시
