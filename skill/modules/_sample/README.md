---
module_id: _sample
prerequisite_status: phase_a_ready
reads_sot:
  - meta
  - intake
writes_sot:
  - design
invokes_agents: []
parallel_execution: false
hooks: []
on_complete: phase_b_complete
on_error: phase_b_error
on_blocked: phase_b_blocked
---

# Sample Module (더미 참조용)

이 모듈은 Phase 1~3 에서 실제 모듈을 만들 때 참조하는 예시 템플릿이다.
프로덕션에서는 실행되지 않는다.

## 입력

- `meta`: 강의 제목, 상태, 전체 시간 (읽기 전용)
- `intake`: 대상, 시간, 형식, 제약 조건 (읽기 전용)

## 출력

`design` 섹션에 다음을 쓴다:

- `outcomes`: 측정 가능한 학습목표 2~4개
- `assessments`: 각 목표에 대한 평가 증거
- `moves`: 교수 전략 목록

## 실행 절차 요약

상세 절차는 `prompt.md` 참조.

1. `SOT.intake.audience` 와 `SOT.intake.duration` 을 읽어 맥락 파악
2. Bloom 분류표 기반으로 학습목표 도출
3. 각 목표에 평가 증거 설계
4. `SOT.design` 작성

## 검증

- `writes_sot: [design]` 에 선언된 섹션만 수정
- `sot_validate.py` 로 SOT 구조 검증

## 금지사항

- `intake`, `meta` 섹션 수정 불가 (reads_sot 전용)
- 슬라이드·활동 콘텐츠 직접 작성 불가 (Phase E 담당)

## 예시

`examples/minimal.yml` — GA4 워크숍 샘플 SOT design 섹션
