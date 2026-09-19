---
module_id: phase-g-learner-walkthrough
prerequisite_status: phase_f_complete
reads_sot: [meta, intake, artifacts]
writes_sot: [validation]
invokes_agents: [g3_learner_agent]
parallel_execution: true
hooks: []
on_complete: phase_g_learner_complete
on_error: phase_g_learner_error
on_blocked: phase_g_learner_blocked
---

# Phase G3: 학습자 워크스루

## 목적

학습자 시점에서 슬라이드·핸드아웃·워크시트만 보고 혼란 지점을 탐지한다. 에이전트는 설계 의도를 모르는 상태에서 실제 학습 경험을 시뮬레이션한다.

## 격리 원칙

에이전트에게 전달하는 자료:
- `artifacts.slides_pptx` 경로
- `artifacts.handout_docx` 경로
- `artifacts.worksheet_docx` 경로

전달하지 않는 자료:
- SOT 원본
- 교안, 큐시트
- 설계 노트, 학습목표 문서
- 리서치 결과

이유: 저자가 설계 의도를 알면 실제 학습자의 혼란을 시뮬레이션할 수 없다.

## 페르소나 결정

`persona-design.md`의 절차에 따라 `SOT.intake`에서 동적으로 결정한다. 페르소나를 고정값으로 쓰지 않는다.

## 에이전트 브리핑

`learner/learner-prompt.md` 참조. 오케스트레이터가 페르소나 변수를 채워 에이전트에 전달한다.

## 출력

```yaml
g3_learner:
  persona: "페르소나 한 줄 설명"
  confusion_points:
    - location: "슬라이드 N / 핸드아웃 p.X"
      description: "구체적 설명"
      severity: "high|medium|low"
```

결과는 `SOT.validation.g3_learner`에 저장한다.

## 예시

`examples/confusion-sample.yml` 참조.
