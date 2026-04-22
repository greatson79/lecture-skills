# sot-to-worksheet.md — 워크시트 생성 절차

워크시트는 강의 중 학습자가 직접 채우는 활동지다.
**핸드아웃(요약본)과 절대 혼합하지 않는다** — ADR-010.

## 워크시트 ≠ 핸드아웃

| 워크시트 | 핸드아웃 |
|---------|---------|
| 강의 중 직접 채우는 활동지 | 강의 후 참고용 요약본 |
| 빈칸·표·작성란 포함 | 완성된 내용 제공 |
| `워크시트.docx` | `핸드아웃.docx` (별도 파일) |

## 문서 구조

### 표지

```
강의명: {meta.title}
학습자 워크시트 — 강의 중 작성
이름: _______________  날짜: _______________
```

### 활동별 작업 페이지 (content.activities 기반)

`content.activities` 각 activity 별로 작업 페이지 생성:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
활동 [{activity.id}]
목표: {activity.goal}
소요 시간: {activity.duration_min}분
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

`activity.steps`를 빈칸·표·작성란으로 변환:

단계별 작성란 예시:

```
[단계 1] {step 설명에서 행동 지시 추출}

작성:
┌─────────────────────────────────────────┐
│                                         │
│                                         │
│                                         │
└─────────────────────────────────────────┘

[단계 2] {step 설명}

작성:
┌─────────────────────────────────────────┐
│                                         │
└─────────────────────────────────────────┘
```

표 형식이 필요한 활동 (예: 이벤트 설계):

```
나의 맞춤 이벤트 설계:

| 이벤트명 | 트리거 상황 | 주요 파라미터 |
|---------|----------|-------------|
|         |           |             |
|         |           |             |
|         |           |             |
```

팀 피드백 칸 (activity.steps에 "교차 피드백" 포함 시):

```
팀 피드백 메모:

팀원 1 코멘트: ________________________________
팀원 2 코멘트: ________________________________
개선할 점: ________________________________
```

### 강사용 답안 섹션 (별도 페이지 — 인쇄 시 분리 가능)

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[강사 전용] 활동 {activity.id} 모범 답안
인쇄 시 이 페이지를 분리하여 보관하세요
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

{activity.goal을 달성한 모범 예시 작성}

평가 포인트:
• {outcome.statement에서 측정 기준 추출}
• {activity의 핵심 학습 목표 확인 포인트}

contingency 대응:
"{activity.contingency}"
```

## 변환 규칙

| activity.steps 내용 | 변환 형식 |
|--------------------|---------|
| 선택·결정 요구 | 빈칸 + 선택지 |
| 분석·설계 요구 | 표 형식 |
| 작성·생성 요구 | 큰 작성란 |
| 토론·공유 | 메모란 |
| 확인·체크 | 체크박스 목록 |

## python-docx 핵심 코드 패턴

```python
from docx import Document
from docx.shared import Inches

doc = Document()
doc.add_heading(f"워크시트 — {sot['meta']['title']}", level=1)

for activity in sot['content']['activities']:
    doc.add_heading(f"활동 [{activity['id']}]", level=2)
    doc.add_paragraph(f"목표: {activity['goal']}")
    doc.add_paragraph(f"소요 시간: {activity['duration_min']}분")

    for i, step in enumerate(activity['steps'], 1):
        doc.add_heading(f"단계 {i}: {step}", level=4)
        # 작성란 — 빈 줄 3개
        for _ in range(3):
            doc.add_paragraph("_" * 60)

    # 답안 섹션 — 페이지 나누기 후
    doc.add_page_break()
    doc.add_heading(f"[강사 전용] {activity['id']} 모범 답안", level=3)
    doc.add_paragraph("(강사가 직접 작성)")

output_path = f"output/{slug}/워크시트.docx"
doc.save(output_path)
```
