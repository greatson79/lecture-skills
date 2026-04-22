# sot-to-handout.md — 핸드아웃 생성 절차

핸드아웃은 강의 후에도 참고할 수 있는 요약본이다.
**워크시트(강의 중 활동지)와 절대 혼합하지 않는다** — ADR-010.

## 핸드아웃 ≠ 워크시트

| 핸드아웃 | 워크시트 |
|---------|---------|
| 강의 후 참고용 요약본 | 강의 중 직접 채우는 활동지 |
| 완성된 내용 제공 | 빈칸·표·작성란 포함 |
| 가져가서 보관 | 강의 중 사용 후 폐기 가능 |
| `핸드아웃.docx` | `워크시트.docx` (별도 파일) |

## 문서 구조

### 표지

```
강의명: {meta.title}
학습자 핸드아웃
```

### 학습목표 요약 (1페이지)

```
오늘 이 강의를 마치면:

1. {design.outcomes[0].statement}
2. {design.outcomes[1].statement}
...
```

### 학습목표별 핵심 내용 섹션

`design.outcomes` 각 outcome 별로 섹션 생성:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[학습목표 {outcome.id}]
{outcome.statement}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

핵심 내용:
• {해당 outcome과 연관된 slides의 body 불릿 요약}
• (슬라이드 body에서 최대 5개 불릿 선별)

핵심 포인트:
{해당 슬라이드의 explain_simple에서 1~2문장 추출}
```

outcome.evidence_refs에 activity가 있으면:
```
실습 활동:
• 목표: {activity.goal}
• 핵심 학습: {activity.goal 요약}
```

### 용어집

`content.glossary`의 모든 항목:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
용어집
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

{term}
  {definition}

{term}
  {definition}
...
```

### 참고자료

`research.evidence_pack`에서 `type: citation`인 항목:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
참고자료
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

• {citation.content} — {citation.source} ({citation.year})
```

citation이 없으면 이 섹션 생략.

### 다음 단계 (선택)

```
이 강의 후 실천할 수 있는 것:
1. (intake.deliverables와 design.outcomes 기반으로 생성)
2.
3.
```

## 포함 금지 항목

- 워크시트 활동 빈칸·작성란
- 강사용 스크립트·교안 내용
- Q&A 대응집 내용
- 큐시트 시간표

## python-docx 핵심 코드 패턴

```python
from docx import Document

doc = Document()
doc.add_heading(f"핸드아웃 — {sot['meta']['title']}", level=1)

# 학습목표
doc.add_heading("오늘의 학습목표", level=2)
for i, outcome in enumerate(sot['design']['outcomes'], 1):
    doc.add_paragraph(f"{i}. {outcome['statement']}", style='List Number')

# outcome별 섹션
for outcome in sot['design']['outcomes']:
    doc.add_heading(f"[{outcome['id']}] {outcome['statement']}", level=2)
    related_slides = [s for s in sot['content']['slides'] if outcome['id'] in s['outcome_refs']]
    for slide in related_slides:
        for bullet in slide['body'][:5]:
            doc.add_paragraph(bullet, style='List Bullet')

# 용어집
doc.add_page_break()
doc.add_heading("용어집", level=2)
for entry in sot['content']['glossary']:
    p = doc.add_paragraph()
    p.add_run(entry['term']).bold = True
    p.add_run(f": {entry['definition']}")

output_path = f"output/{slug}/핸드아웃.docx"
doc.save(output_path)
```
