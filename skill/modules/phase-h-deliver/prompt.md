# Phase H: 전달 실행 절차

## 전제 확인

```python
assert sot.meta.status == "phase_g_complete"
```

상태가 `phase_g_complete`가 아니면 Phase G를 먼저 완료하세요.

---

## 실행 절차

### 1. artifacts 확인

`SOT.artifacts`에서 7종 파일 경로를 읽는다.

```yaml
필수 키:
  - slides_pptx
  - instructor_docx
  - handout_docx
  - worksheet_docx
  - cuesheet_docx
  - assignment_docx
  - qa_guide_docx
  - prep_guide_docx
```

누락된 키가 있으면 `phase_h_error`로 중단하고 누락 파일을 명시한다.

### 2. validation 요약

`SOT.validation`에서 다음을 추출한다:

- Hard Rules 결과: 6개 중 pass/fail 수
- G2 이슈: severity별 개수 (HIGH/MEDIUM/LOW)
- G3 혼란 지점: severity별 개수

### 3. 사용자에게 전달

아래 형식으로 출력한다:

---

## 강의 패키지 완성

**강의**: {SOT.meta.title}
**시간**: {SOT.meta.duration_min}분

### 파일 다운로드

| 파일 | 경로 |
|------|------|
| 슬라이드 | computer://{slides_pptx} |
| 교안 | computer://{instructor_docx} |
| 핸드아웃 | computer://{handout_docx} |
| 워크시트 | computer://{worksheet_docx} |
| 큐시트 | computer://{cuesheet_docx} |
| 복습과제 | computer://{assignment_docx} |
| Q&A 대응집 | computer://{qa_guide_docx} |
| 강의자 준비 가이드 | computer://{prep_guide_docx} |

### 검증 결과

- Hard Rules: 6/6 통과 (또는 실패 항목 명시)
- 교수자 워크스루(G2): {이슈 수}개 발견 ({HIGH n개, MEDIUM n개, LOW n개})
- 학습자 워크스루(G3): {혼란 지점 수}개 발견 ({HIGH n개, MEDIUM n개, LOW n개})

{잔여 이슈가 있으면 HIGH 이슈만 명시}
예: "G2에서 발견된 MEDIUM 이슈: ACT1 시작 전 팀 구성 시간이 큐시트에 없음 (교안 보완 권장)"

---

### 4. 상태 업데이트

```yaml
meta:
  previous_status: phase_g_complete
  status: phase_h_complete
```

---

## 재작업 요청 처리

사용자가 수정을 요청하면 아래 표에 따라 안내한다.

| 재작업 요청 | invalidate 섹션 | 재실행 Phase |
|-----------|----------------|------------|
| 학습목표 변경 | design + content + artifacts + validation | B → C → D → E → F → G → H |
| 시간 조정 | spine + content + artifacts + validation | D → E → F → G → H |
| 특정 슬라이드 수정 | content(해당 슬라이드) + artifacts + validation | E(해당 슬롯) → F → G → H |
| 리서치 보강 | research + content + artifacts + validation | C → E → F → G → H |

### 재작업 실행 방법

1. `SOT.meta.status`를 해당 Phase의 ready 상태로 되돌린다
   - 예: 시간 조정 → `status: phase_d_ready`
2. 해당 섹션을 `invalidated: true`로 마킹한다
3. 해당 Phase부터 H까지 순서대로 재실행한다

### 재실행 멱등성 보장

동일 Phase를 다시 실행해도 SOT 해당 섹션은 덮어쓰기된다.
기존 파일은 `{파일명}.bak`으로 백업 후 새 파일 생성된다.
