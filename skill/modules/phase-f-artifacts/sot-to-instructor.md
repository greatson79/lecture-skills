# sot-to-instructor.md — 교안 생성 절차

교안은 강의자가 읽으면서 강의할 수 있는 완전한 낭독 스크립트다.
비전문가 강사가 전문가처럼 보이게 하는 핵심 산출물.

## 문서 구조

### 표지

```
강의명: {meta.title}
강사명: ___________  (강사가 직접 기입)
일시:   ___________  (강사가 직접 기입)
대상:   {intake.audience.role} ({intake.audience.count}명)
총 시간: {meta.duration_min}분
```

### 사용 안내 (1페이지)

```
이 교안은 처음부터 끝까지 읽으면서 강의할 수 있도록 설계되었습니다.
- [설명] 항목은 청중에게 직접 전달하는 문장입니다.
- [비유] 항목은 청중이 이해 못할 때 꺼내는 대체 설명입니다.
- [Q&A] 항목은 예상 질문과 답변입니다.
- [전환] 항목은 다음 슬라이드로 넘어가는 연결 문장입니다.
- [모를 때] 항목은 대답하기 어려운 질문이 나왔을 때 사용합니다.
```

### 슬라이드별 섹션 (slides 순서대로)

각 슬라이드마다 아래 구조로 작성:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
슬라이드 {slide.id} | {spine.block의 start_min}분~
제목: {slide.title}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[설명]
{script.explain_simple}

[비유]
{script.analogy}

[예상 Q&A]
(content.slides의 activity가 있는 슬라이드는 qa_guide에서 관련 항목 참조)
Q: (해당 슬라이드 주제와 연관된 예상 질문)
A: (전문가 답변)
[모를 때] {script.fallback_phrase}

[전환]
→ {script.transition}
```

활동(activity) 블록이 있는 경우 추가:

```
━━━ 활동: {activity.id} ━━━
목표: {activity.goal}
소요: {activity.duration_min}분
준비물: {activity.materials 쉼표 연결}

진행 단계:
{activity.steps 번호 목록}

돌발 대응: {activity.contingency}
━━━━━━━━━━━━━━━━━━━━━━━━
```

### 부록 A — fallback_phrase 전체 목록

모든 슬라이드의 `script.fallback_phrase`를 모아 한 페이지로 정리.
"강의 중 모르는 질문이 나왔을 때 즉시 사용하세요."

```
슬라이드 {id}: "{fallback_phrase}"
슬라이드 {id}: "{fallback_phrase}"
...
```

### 부록 B — 용어집

`content.glossary`의 모든 항목:

```
{term}: {definition}
```

## 폰트 설정

| 요소 | 폰트 | 크기 |
|------|------|------|
| 제목 (표지) | Pretendard → 나눔고딕 → 맑은 고딕 | 20pt |
| 섹션 헤더 | Pretendard → 나눔고딕 → 맑은 고딕 | 14pt Bold |
| 본문 | Pretendard → 나눔고딕 → 맑은 고딕 | 11pt |
| 부록 | Pretendard → 나눔고딕 → 맑은 고딕 | 10pt |

## python-docx 핵심 코드 패턴

```python
from docx import Document
from docx.shared import Pt
from datetime import datetime

doc = Document()
doc.core_properties.author = "lecture-design-v2-modular"

# 표지
doc.add_heading(sot['meta']['title'], level=0)
doc.add_paragraph(f"강사명: ___________")
doc.add_paragraph(f"대상: {sot['intake']['audience']['role']}")
doc.add_page_break()

# 슬라이드별 섹션
for slide in sot['content']['slides']:
    block = next(b for b in sot['spine']['blocks'] if b['id'] == slide['block_ref'])
    doc.add_heading(f"슬라이드 {slide['id']} | {block['start_min']}분~", level=2)
    doc.add_heading(slide['title'], level=3)
    doc.add_paragraph(f"[설명]\n{slide['script']['explain_simple']}")
    doc.add_paragraph(f"[비유]\n{slide['script']['analogy']}")
    doc.add_paragraph(f"[모를 때] {slide['script']['fallback_phrase']}")
    doc.add_paragraph(f"[전환]\n→ {slide['script']['transition']}")

# 부록 A
doc.add_page_break()
doc.add_heading("부록 A — fallback_phrase 전체 목록", level=1)
for slide in sot['content']['slides']:
    doc.add_paragraph(f"슬라이드 {slide['id']}: \"{slide['script']['fallback_phrase']}\"")

output_path = f"output/{slug}/교안.docx"
doc.save(output_path)
```
