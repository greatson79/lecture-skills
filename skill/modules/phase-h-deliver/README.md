---
module_id: phase-h-deliver
prerequisite_status: phase_g_complete
reads_sot: [meta, artifacts, validation]
writes_sot: [meta]
invokes_agents: []
parallel_execution: false
hooks: []
on_complete: phase_h_complete
on_error: phase_h_error
on_blocked: phase_h_blocked
---

# Phase H: 전달 (Deliver)

## 목적

강의 패키지 완성을 사용자에게 알리고, 7종 파일 링크와 요약을 전달한다.
재작업 요청 시 어떤 Phase를 재실행해야 하는지 안내한다.

## 전제 조건

- `SOT.meta.status == phase_g_complete`
- `SOT.artifacts` 에 7종 파일 경로 모두 기록됨
- `SOT.validation` 에 Hard Rules + G2/G3 결과 기록됨

## 실행 파일

- `prompt.md` — Phase H 실행 절차

## 예시

- `examples/ga4-workshop.yml` — phase_h_complete 상태의 완성 SOT

## 금지

- 재작업 안내 없이 Phase H 종료
- SOT.artifacts 외의 섹션 수정
