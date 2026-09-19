# sot-to-qa-guide.md — Q&A 대응집 생성 절차

Q&A 대응집은 비전문가 강사가 청중 질문에 막히지 않도록 하는 핵심 안전망이다.
"모를 때" 우아하게 넘기는 문장까지 포함한다.

## 출처노트 집행 (URL 병기) — 진실성 규칙 (필수)

> **AI 기억으로 출처를 지어내지 말 것.** 출처는 반드시 `research.evidence`에서 `evidence_id`로 역참조한 것만 표기한다(절대기준 — 사실 무오류).

전문가 답변이 통계·고유수치·인용 등 검증 가능한 사실에 근거할 때마다:

1. 그 근거가 `content.factual_claims[]`의 어느 항목에서 왔는지 찾아 그 `evidence_id`를 읽는다.
2. `evidence_id`로 `research.evidence[]`를 역참조해 `{source_url, source_quote}`를 가져온다.
3. 그 출처를 **답변 끝에 URL 병기**로 부착한다: `(근거: {source_url})`.
4. `evidence_id`가 있는 사실주장은 **출처 병기 없이 답변에 싣지 않는다**(출처노트 누락 금지). 근거 없는 일반 안내·회피 문장에는 출처를 붙이지 않는다.

```python
claims = {c['id']: c for c in sot.get('content', {}).get('factual_claims', [])}
evidence = {e['id']: e for e in sot.get('research', {}).get('evidence', [])}

def answer_source(claim_id):
    ev_id = claims.get(claim_id, {}).get('evidence_id')
    if not ev_id:                      # orphan은 E-gate(HR-F2)에서 이미 차단됨
        return ""
    return f"(근거: {evidence[ev_id]['source_url']})"  # research.evidence에서만 읽는다 (기억 금지)
```

## 문서 구조

### 표지

```
강의명: {meta.title}
Q&A 대응집 — 강사 전용 (배포 금지)
총 {N}개 예상 질문
```

### 사용 안내

```
이 대응집은 강의 전 숙지하고, 강의 중 바로 펼쳐볼 수 있도록 준비하세요.
- 전문가 답변은 그대로 읽어도 자연스럽게 설계되어 있습니다.
- [모를 때] 문장은 모르는 질문에 즉시 사용하세요. 신뢰를 잃지 않습니다.
```

### 질문 항목 (최소 15개)

질문 소스 우선순위:
1. `research.evidence_pack`에서 `type: faq`인 항목 — 실제 검색된 질문 우선
2. `design.outcomes`의 학습목표별로 예상되는 질문 생성
3. `content.slides`의 어려운 개념 슬라이드에서 추가 생성

각 항목 형식:

```
Q{번호}. {질문}
관련 슬라이드: {slide.id} — {slide.title}

[전문가 답변]
{완성 문장 답변 — 2~4문장, 읽으면 바로 전달 가능}

[모를 때]
"{fallback_phrase 또는 생성된 우아한 회피 문장}"
예: "좋은 질문입니다. 이 부분은 좀 더 심층적인 내용이라, 강의 후 개별적으로 더 자세히 알려드리겠습니다."
```

### 마지막 섹션 — 모르는 질문 대처 5원칙

```
─────────────────────────────────────────
모르는 질문이 나왔을 때: 5원칙
─────────────────────────────────────────

1. 인정하되 무너지지 않는다
   "좋은 질문입니다. 솔직히 지금 바로 정확한 답을 드리기 어렵습니다."

2. 다음 단계를 제시한다
   "강의 후 확인해서 이메일로 알려드리겠습니다."

3. 청중에게 되돌린다
   "혹시 이 부분 경험이 있으신 분 계신가요?"

4. 핸드아웃으로 연결한다
   "핸드아웃 {페이지}에 관련 참고자료가 있습니다. 함께 확인해보시겠어요?"

5. 시간을 번다
   "잠깐, 관련 내용을 {다음 슬라이드/활동}에서 다루니 조금만 기다려주세요."
─────────────────────────────────────────
```

## 질문 생성 가이드라인

- faq 축 항목이 15개 미만이면 `design.outcomes` + `content.slides`에서 보충
- 각 학습목표(outcome)당 최소 3개 질문
- 난이도 분산: 기초(30%) / 응용(50%) / 심화(20%)
- 답변은 항상 완성 문장 (요약·불릿 금지)

## python-docx 핵심 코드 패턴

```python
from docx import Document

doc = Document()
doc.add_heading(f"Q&A 대응집 — {sot['meta']['title']}", level=1)
doc.add_paragraph("강사 전용 (배포 금지)", style='Intense Quote')

# FAQ 항목 수집
faq_items = [e for e in sot['research']['evidence_pack'] if e['type'] == 'faq']
# 부족하면 outcomes 기반으로 보충 (최소 15개 보장)

for i, item in enumerate(all_questions, 1):
    doc.add_heading(f"Q{i}. {item['question']}", level=3)
    doc.add_paragraph(f"[전문가 답변]\n{item['answer']}")
    doc.add_paragraph(f"[모를 때]\n\"{item['fallback']}\"")

# 5원칙 섹션
doc.add_page_break()
doc.add_heading("모르는 질문 대처 5원칙", level=2)
principles = [
    ("1. 인정하되 무너지지 않는다", "\"좋은 질문입니다. 솔직히 지금 바로 정확한 답을 드리기 어렵습니다.\""),
    ("2. 다음 단계를 제시한다", "\"강의 후 확인해서 이메일로 알려드리겠습니다.\""),
    ("3. 청중에게 되돌린다", "\"혹시 이 부분 경험이 있으신 분 계신가요?\""),
    ("4. 핸드아웃으로 연결한다", "\"핸드아웃에 관련 참고자료가 있습니다. 함께 확인해보시겠어요?\""),
    ("5. 시간을 번다", "\"잠깐, 관련 내용을 다음 활동에서 다루니 조금만 기다려주세요.\""),
]
for title, example in principles:
    p = doc.add_paragraph(style='List Number')
    p.add_run(title).bold = True
    doc.add_paragraph(example, style='Quote')

output_path = f"output/{slug}/qa-guide.docx"
doc.save(output_path)
```
