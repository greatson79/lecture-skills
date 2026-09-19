# sot-to-slides.md — 슬라이드 생성 절차

슬라이드는 발표용 시각 자료다. 강의자 노트에 스크립트를 포함한다.
body 불릿 ≤ 7 Hard Rule 3을 반드시 준수한다.

## 출처노트 집행 (출처 캡션) — 진실성 규칙 (필수)

> **AI 기억으로 출처를 지어내지 말 것.** 출처는 반드시 `research.evidence`에서 `evidence_id`로 역참조한 것만 표기한다(절대기준 — 사실 무오류).

통계·고유수치·인용이 실린 슬라이드마다:

1. 해당 불릿이 `content.factual_claims[]`의 어느 항목에서 왔는지 찾아 그 `evidence_id`를 읽는다.
2. `evidence_id`로 `research.evidence[]`를 역참조해 `{source_url, source_quote}`를 가져온다.
3. 그 출처를 **슬라이드 하단 출처 캡션**(작은 회색 텍스트)으로 부착한다: `출처: {source_url}`.
4. `evidence_id`가 있는 사실주장은 **출처 캡션 없이 슬라이드에 싣지 않는다**(출처노트 누락 금지). 비주얼 플레이스홀더와 별도 텍스트 박스로 둔다.

```python
claims = {c['id']: c for c in sot.get('content', {}).get('factual_claims', [])}
evidence = {e['id']: e for e in sot.get('research', {}).get('evidence', [])}

def source_caption(claim_id):
    ev_id = claims.get(claim_id, {}).get('evidence_id')
    if not ev_id:                      # orphan은 E-gate(HR-F2)에서 이미 차단됨
        return ""
    return f"출처: {evidence[ev_id]['source_url']}"  # research.evidence에서만 읽는다 (기억 금지)
# 통계 슬라이드 하단에 작은 회색(0x99,0x99,0x99) 캡션 텍스트 박스로 추가
```

## 슬라이드 구조

각 `content.slides` 항목을 슬라이드 1장으로 변환:

```
슬라이드 레이아웃:
- 제목: {slide.title}  (상단 또는 중앙 배치)
- 본문: {slide.body 불릿 목록}  (최대 7개)
- 비주얼 안내: [슬라이드 노트에 "{visuals}" 기재]
- 강의자 노트: {script.explain_simple}
```

## 특수 슬라이드 처리

### 표지 슬라이드 (S1)

```
레이아웃: Title Slide
제목: {meta.title}
부제목: {intake.audience.role} | {meta.duration_min}분
날짜: ___________ (강사 입력)
```

### 활동 슬라이드 (activity_ref가 있는 블록)

```
레이아웃: Two Content 또는 Blank
제목: "활동: {activity.goal 요약}"
왼쪽: 단계 목록 ({activity.steps})
오른쪽: 타이머 자리 표시 ({activity.duration_min}분)
강의자 노트: {activity.contingency}
```

### 마지막 슬라이드

```
레이아웃: Title Slide
제목: "감사합니다"
부제목: Q&A
강의자 노트: "Q&A 시간입니다. 손 들고 질문해주세요. 어려운 질문은 Q&A 대응집 참조."
```

## 디자인 규칙

| 요소 | 규칙 |
|------|------|
| body 불릿 | 최대 7개 (Hard Rule 3) |
| 폰트 | Pretendard → 나눔고딕 → 맑은 고딕 |
| 제목 크기 | 32–40pt |
| 본문 크기 | 20–24pt |
| 강의자 노트 | 11pt, explain_simple 전체 |
| 비주얼 | 실제 이미지 없음 — 슬라이드에 "[{visuals}]" 플레이스홀더 텍스트 박스 |

## python-pptx 핵심 코드 패턴

```python
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

prs = Presentation()
prs.slide_width = Inches(13.33)   # 16:9
prs.slide_height = Inches(7.5)

# 슬라이드 레이아웃: 1=제목슬라이드, 6=빈페이지
layouts = prs.slide_layouts

for slide_data in sot['content']['slides']:
    layout = layouts[1] if slide_data['id'] == 'S1' else layouts[6]
    slide = prs.slides.add_slide(layout)

    # 제목
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(12.3), Inches(1.2))
    title_box.text_frame.text = slide_data['title']
    title_box.text_frame.paragraphs[0].runs[0].font.size = Pt(36)
    title_box.text_frame.paragraphs[0].runs[0].font.bold = True

    # body 불릿 (최대 7개 — Hard Rule 3)
    body = slide_data['body'][:7]
    body_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.7), Inches(12.3), Inches(4.5))
    tf = body_box.text_frame
    tf.word_wrap = True
    for i, bullet in enumerate(body):
        p = tf.add_paragraph() if i > 0 else tf.paragraphs[0]
        p.text = f"• {bullet}"
        p.runs[0].font.size = Pt(22)

    # 비주얼 플레이스홀더
    if slide_data.get('visuals'):
        vis_text = " / ".join(slide_data['visuals'])
        vis_box = slide.shapes.add_textbox(Inches(0.5), Inches(6.2), Inches(12.3), Inches(0.8))
        vis_box.text_frame.text = f"[비주얼: {vis_text}]"
        vis_box.text_frame.paragraphs[0].runs[0].font.color.rgb = RGBColor(0x99, 0x99, 0x99)
        vis_box.text_frame.paragraphs[0].runs[0].font.size = Pt(12)

    # 강의자 노트
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = slide_data['script']['explain_simple']

output_path = f"output/{slug}/슬라이드.pptx"
prs.save(output_path)
```
