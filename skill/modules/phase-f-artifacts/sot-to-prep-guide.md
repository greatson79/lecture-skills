# sot-to-prep-guide.md — 강의자 준비 가이드 생성 절차

준비 가이드는 강의 전날부터 당일까지의 체크리스트다.
내용을 아는 것만큼 준비 과정이 강의 품질을 결정한다.

## 문서 구조

### 표지

```
강의명: {meta.title}
강의자 준비 가이드 — 강사 전용
대상: {intake.audience.role} ({intake.audience.count}명)
형식: {intake.format} / {meta.duration_min}분
```

### D-1 (전날) 체크리스트

```
□ 자료 준비
  □ 슬라이드.pptx 최종 확인 (슬라이드 수: {content.slides 수}장)
  □ 핸드아웃 인쇄 ({intake.audience.count}부 + 여유 3부)
  □ 워크시트 인쇄 ({intake.audience.count}부 + 여유 3부)
  □ 복습과제 인쇄 또는 공유 링크 준비
  □ Q&A 대응집 출력 (강사 전용)
  □ 큐시트 출력 및 앞자리에 배치

□ 장비 확인
  □ 노트북 충전 완료
  □ 발표자 도구(pointer/리모컨) 준비
  □ 연결 케이블 (HDMI/USB-C) 준비
  □ 타이머 앱 또는 스탑워치 준비

□ 장소 답사 (가능하면)
  □ 프로젝터 해상도 확인 (슬라이드 비율 16:9 기준)
  □ 마이크 유무 확인
  □ 좌석 배치 확인 ({intake.format} 형식에 맞는지)
  □ 와이파이 비밀번호 확인 (인터넷 필요 활동 있는 경우)

□ 내용 숙지
  □ 교안 처음부터 끝까지 1회 통독
  □ fallback_phrase 전체 목록 암기 (부록 A 참조)
  □ 어려운 활동 단계 1회 직접 해보기
  □ 첫 문장 암기: "{content.slides[0].script.explain_simple 첫 문장}"
```

### D-day 1시간 전 체크리스트

```
□ 현장 세팅
  □ 슬라이드 프로젝터 연결 및 테스트
  □ 발표자 도구 슬라이드 1로 이동
  □ 핸드아웃·워크시트 좌석 배치 완료
  □ 화이트보드/플립차트 펜 확인

□ 활동 준비
  {content.activities 각 activity 별}
  □ [{activity.id}] 준비물: {activity.materials 목록}
  □ [{activity.id}] 타이머 설정: {activity.duration_min}분

□ 환경 점검
  □ 실내 온도 확인 (너무 덥거나 춥지 않게)
  □ 조명 밝기 확인 (슬라이드 가시성)
  □ 소음 환경 확인
```

### D-day 5분 전 체크리스트

```
□ 마음 준비
  □ 큐시트 한 번 더 확인
  □ 첫 슬라이드가 화면에 표시되어 있는지
  □ 타이머 앱 열어두기
  □ Q&A 대응집 손 닿는 곳에 배치

□ 첫 문장 확인
  "{content.slides[0].script.opening 또는 explain_simple 첫 문장}"

□ 심호흡 3회
```

### 강의 후 체크리스트

```
□ 피드백 수집
  □ 설문지/링크 배포 (5분 이내 완료 요청)
  □ 구두 피드백 1~2가지 메모

□ 핵심 Q&A 메모
  □ 예상 못했던 질문 기록
  □ 다음 강의를 위해 Q&A 대응집 보완

□ 시간 사용 실적 기록
  □ 실제 소요 시간 vs 큐시트 계획 비교
  □ 초과/미달 블록 메모

□ 개선사항 3가지 기록
  1. ____________________________
  2. ____________________________
  3. ____________________________
```

## python-docx 핵심 코드 패턴

```python
from docx import Document
from docx.shared import Pt

doc = Document()
doc.add_heading(f"강의자 준비 가이드 — {sot['meta']['title']}", level=1)

sections = [
    ("D-1 (전날)", d_minus_1_items),
    ("D-day 1시간 전", d_day_1h_items),
    ("D-day 5분 전", d_day_5m_items),
    ("강의 후", post_lecture_items),
]

for title, items in sections:
    doc.add_heading(title, level=2)
    for item in items:
        p = doc.add_paragraph(style='List Bullet')
        if item.startswith('□'):
            p.text = item

output_path = f"output/{slug}/prep-guide.docx"
doc.save(output_path)
```
