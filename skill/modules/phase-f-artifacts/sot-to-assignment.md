# sot-to-assignment.md — 복습과제 생성 절차

복습과제는 강의 후 학습자가 실제 업무에 적용해보는 과제다.
이론 암기가 아닌 행동 변화가 목적이다.

## 문서 구조

### 표지

```
강의명: {meta.title}
복습과제
이름: _______________
제출 기한: _______________  (강사가 직접 기입)
제출 방법: _______________  (강사가 직접 기입)
```

### 과제 개요

```
이 과제는 강의에서 배운 내용을 본인 업무에 직접 적용하는 실습입니다.
완성된 과제는 {intake.audience.role}으로서 실제로 사용할 수 있는 결과물입니다.
```

### 학습목표별 과제 (design.outcomes 기반)

각 `design.outcomes` 별로 과제 1~2개 생성:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
과제 {번호}: [{outcome.id}] {outcome.statement}
Bloom 수준: {outcome.bloom} → 실무 적용
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[과제 설명]
{outcome.statement와 intake.audience.role을 연결한 실무 적용 과제 설명}

[제출 형식]
{outcome.bloom 수준별 결과물 형식}
- understand: 개념 요약 + 본인 업무 사례 연결 (A4 1페이지)
- apply: 실제 구현 결과 캡처/파일 + 설명 (A4 1~2페이지)
- analyze: 분석 보고서 + 의사결정 근거 (A4 2~3페이지)
- evaluate: 비교 평가표 + 권고안 (A4 2~3페이지)

[평가 기준]
□ {outcome.statement의 핵심 동사}를 수행했는가?
□ 본인 업무 맥락에 맞게 적용했는가?
□ 강의 내용(핸드아웃)을 근거로 활용했는가?

[참고 자료]
• 핸드아웃 — 용어집 및 핵심 내용 참조
• 강의 중 활동 결과물 (워크시트) 활용 가능
```

### 제출 안내

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
제출 안내
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

파일명: {meta.title 슬러그}_{이름}_{제출일}.{확장자}
예: ga4-workshop_홍길동_20260501.docx

제출 전 자가 점검:
□ 모든 과제에 본인 사례/업무 맥락이 포함되어 있는가?
□ 과제 설명의 평가 기준을 충족하는가?
□ 파일명 형식이 올바른가?
```

## Bloom 수준별 과제 설계 원칙

| Bloom 수준 | 과제 유형 | 결과물 |
|-----------|---------|--------|
| remember | 핵심 개념 정리 | 요약 노트 |
| understand | 본인 사례 연결 설명 | 사례 분석 문서 |
| apply | 실제 업무에 구현 | 구현 결과물 + 설명 |
| analyze | 데이터/상황 분석 | 분석 보고서 |
| evaluate | 옵션 비교 + 권고 | 비교 평가표 |
| create | 새로운 것 설계/제작 | 설계 문서 또는 프로토타입 |

## python-docx 핵심 코드 패턴

```python
from docx import Document

doc = Document()
doc.add_heading(f"복습과제 — {sot['meta']['title']}", level=1)

for i, outcome in enumerate(sot['design']['outcomes'], 1):
    doc.add_heading(f"과제 {i}: {outcome['statement']}", level=2)
    doc.add_paragraph(f"Bloom 수준: {outcome['bloom']}")
    
    # 과제 설명 (outcome + intake.role 결합)
    role = sot['intake']['audience']['role']
    doc.add_heading("[과제 설명]", level=4)
    doc.add_paragraph(f"{role}으로서 {outcome['statement']}에 해당하는 실무 상황을 찾아 적용해보세요.")
    
    # 평가 기준
    doc.add_heading("[평가 기준]", level=4)
    criteria = [
        f"□ {outcome['statement']}을 달성했는가?",
        "□ 본인 업무 맥락에 맞게 적용했는가?",
        "□ 강의 내용을 근거로 활용했는가?",
    ]
    for c in criteria:
        doc.add_paragraph(c, style='List Bullet')

output_path = f"output/{slug}/복습과제.docx"
doc.save(output_path)
```
