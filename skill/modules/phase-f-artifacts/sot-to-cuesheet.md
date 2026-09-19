# sot-to-cuesheet.md — 큐시트 생성 절차

큐시트는 강의 당일 강의자가 옆에 두고 진행 상황을 확인하는 시간표다.
분 단위 타임라인 + 전환 신호 + 체크포인트를 담는다.

## 문서 구조

### 표지

```
강의명: {meta.title}
총 시간: {meta.duration_min}분
강의 시작 시각: ___:___  (강사가 직접 기입)
```

### 사용 안내

```
⏰ = 타이머 확인 필요    ▶ = 활동 시작    ☕ = 휴식
시작시각은 "00:00" 기준입니다. 실제 시작 시각을 더해서 계산하세요.
예: 14:30 시작이면 "00:05"는 "14:35"
```

### 큐시트 표 (spine.blocks 기반)

| 경과 | 슬라이드 | 블록명 | 할 일 | 체크포인트 |
|------|---------|--------|-------|----------|
| 00:00–00:05 | 1–2 | 도입/환영 | 강사 소개, 아젠다 안내 | 출석 확인 ✓ |
| ... | ... | ... | ... | ... |

#### 열 정의

- **경과**: `{start_min:02d}:{00}–{start_min+duration_min:02d}:{00}` 형식 (24시간제 아님, 경과 시간)
- **슬라이드**: `{slide_slots[0]}–{slide_slots[-1]}` (단일 슬라이드이면 숫자만)
- **블록명**: block.type 한국어 매핑:
  - opening → 도입
  - body → 본론
  - activity → 활동 ▶
  - break → 휴식 ☕
  - close → 마무리
- **할 일**: block.checkpoint 있으면 포함, 없으면 슬라이드 제목 요약
- **체크포인트**: block.checkpoint 값 (없으면 빈칸)

#### 활동 블록 확장 행

activity 타입 블록은 아래 행을 추가:

```
▶ 활동 [{activity_ref}]: {activity.goal}
  - 준비물: {materials}
  - 단계: {steps 간략 요약}
  - 돌발: {contingency}
  ⏰ {activity.duration_min}분 타이머 시작
```

### 마지막 행 — 마무리 체크리스트

```
강의 종료 전 확인:
□ Q&A 시간 안내
□ 복습과제 배포
□ 피드백 설문 링크 공유
□ 다음 단계 안내
```

## python-docx 핵심 코드 패턴

```python
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()
doc.add_heading(f"큐시트 — {sot['meta']['title']}", level=1)

table = doc.add_table(rows=1, cols=5)
table.style = 'Table Grid'
headers = ['경과', '슬라이드', '블록명', '할 일', '체크포인트']
for i, h in enumerate(headers):
    table.rows[0].cells[i].text = h

for block in sot['spine']['blocks']:
    start = block['start_min']
    end = start + block['duration_min']
    row = table.add_row()
    row.cells[0].text = f"{start:02d}:00–{end:02d}:00"
    slots = block.get('slide_slots', [])
    row.cells[1].text = f"{slots[0]}–{slots[-1]}" if len(slots) > 1 else str(slots[0]) if slots else "—"
    type_map = {'opening':'도입','body':'본론','activity':'활동 ▶','break':'휴식 ☕','close':'마무리'}
    row.cells[2].text = type_map.get(block['type'], block['type'])
    row.cells[3].text = block.get('checkpoint', '') or ''
    row.cells[4].text = block.get('checkpoint', '') or ''

output_path = f"output/{slug}/큐시트.docx"
doc.save(output_path)
```
