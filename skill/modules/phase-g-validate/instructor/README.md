---
module_id: phase-g-validate-instructor
reads_sot: [artifacts]
writes_sot: [validation]
---

# Phase G2: 교수자 워크스루 서브모듈

phase-g-validate의 하위 모듈. G2 서브에이전트를 통해 강의자 시점에서 교안+큐시트만 보고 문제 지점을 탐지한다.

## 목적

강의 설계자의 시점(전체 SOT, 설계 의도)을 제거한 상태에서, 실제 강의자가 처음 교안과 큐시트를 받았을 때 겪을 막힘·혼란·위험 지점을 식별한다.

에이전트는 **교안.docx + 큐시트.docx만** 받는다. SOT, 리서치, 설계 노트는 전달하지 않는다.

## 에이전트 수신 자료

| 자료 | 경로 | 전달 여부 |
|------|------|----------|
| 교안.docx | `artifacts.instructor_docx` | **전달** |
| 큐시트.docx | `artifacts.cuesheet_docx` | **전달** |
| SOT | — | 전달 금지 |
| 리서치 결과 | — | 전달 금지 |
| 설계 노트 | — | 전달 금지 |

## 에이전트 출력 형식

```json
[
  {
    "location": "교안 p.X / 큐시트 N분",
    "type": "stumbling|transition|timing|qa_risk",
    "description": "구체적 설명",
    "severity": "high|medium|low"
  }
]
```

### type 정의

| type | 의미 |
|------|------|
| `stumbling` | 설명이 불충분해 강사가 즉흥으로 말해야 하는 부분 |
| `transition` | 이전 슬라이드/섹션과 연결이 끊기는 부분 |
| `timing` | 큐시트 시간이 타이트해 초과 위험이 있는 구간 |
| `qa_risk` | 청중 질문을 받으면 답하기 어려울 내용 |

### severity 기준

| severity | 의미 |
|---------|------|
| `high` | 강의 전달 불가 수준 — 수정 필수 |
| `medium` | 어색하거나 불안정한 수준 — 수정 권장 |
| `low` | 개선하면 좋지만 강의 진행에 지장 없음 |

## 오케스트레이터 호출 방법

`skill/modules/phase-g-validate/README.md`의 G2 호출 절차 참조.
에이전트 브리핑은 `instructor-prompt.md`를 그대로 사용한다.

## 격리 원칙 (ADR-006)

G2 에이전트는 저자 시점을 제거하기 위해 교안+큐시트만 받는다.
모든 설계 의도를 알면 실제 강의자 경험을 시뮬레이션할 수 없다.
에이전트가 다른 자료를 요청하면 요청을 거부하고 교안+큐시트만 재전달한다.
