---
module_id: phase-d-spine
prerequisite_status: phase_c_complete
reads_sot: [meta, intake, design, research]
writes_sot: [spine]
invokes_agents: []
parallel_execution: false
hooks: [hook_3_spine_confirm]
on_complete: phase_d_complete
on_error: phase_d_error
on_blocked: phase_d_blocked
---

# Phase D: 시간 척추 (Time Spine)

콘텐츠를 쓰기 전에 분 단위 빈 큐시트 골격을 확정한다. 이 시점에는 슬라이드 내용이 없고, 슬롯 번호만 예약된다.

## 입력

| SOT 섹션 | 사용 필드 |
|----------|---------|
| meta | duration_min |
| intake | duration.total_min, audience.level, format |
| design | outcomes, moves |
| research | (활동 설계 참고 — 직접 인용 없음) |

## 출력 (SOT.spine)

```yaml
spine:
  total_min: 90
  blocks:
    - id: B1
      start_min: 0
      duration_min: 5
      type: opening        # opening|body|activity|break|close
      slide_slots: [1, 2]  # 숫자만 예약. 콘텐츠 없음.
      activity_ref: null
      checkpoint: "출석 확인"
```

## 실행 절차 요약

상세 절차는 `prompt.md` 참조.

1. `time-budgeting.md`의 `total_min` 패턴 적용 → 블록 구성
2. 각 블록에 id, start_min, duration_min, type, slide_slots(예약 숫자), activity_ref, checkpoint 배정
3. **Hard Rule 1 인라인 검증**: `sum(duration_min) == total_min ± 5`
4. 검증 통과 → SOT.spine 작성 → Hook 3 (blocked)

## 검증

```bash
python3 scripts/validators/module_contract_check.py phase-d-spine
python3 scripts/validators/verify_hard_rules.py skill/modules/phase-d-spine/examples/ga4-workshop.yml
```

## 금지사항

- **spine 블록에 실제 슬라이드 콘텐츠를 쓰지 말 것** — slide_slots는 숫자(슬롯 번호)만
- **활동 블록을 강제 삽입하지 말 것** — 경고만 하고 사용자 결정에 맡김
- **Hard Rule 1 실패를 무시하고 진행하지 말 것** — 3회 조정 실패 시 error 상태

## 예시

`examples/ga4-workshop.yml` — GA4 마케팅팀 90분 워크숍 척추 예시
