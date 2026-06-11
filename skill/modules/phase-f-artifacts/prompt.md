# Phase F 실행 절차 — 8종 산출물 생성

## 사전 검증

1. `SOT.meta.status == "phase_e_complete"` 확인. 아니면 즉시 중단.
2. SOT.content 완전성 확인:
   - 모든 slide에 `explain_simple`, `analogy`, `fallback_phrase`, `transition` 존재하는지
   - 모든 activity에 5요소(`goal`, `duration_min`, `materials`, `steps`, `contingency`) 존재하는지
   - 불완전 항목 발견 시 → `blocked` + 구체적 항목 명시
3. python-docx, python-pptx 설치 확인:
   ```bash
   python3 -c "import docx, pptx; print('OK')"
   ```
   미설치 시 → `blocked` + `pip install python-docx python-pptx` 안내
4. `output/{강의이름}/` 폴더 이미 존재하는지 확인:
   - 존재하면 → 사용자에게 덮어쓰기 확인 요청
   - 없으면 → 자동 생성

---

## 생성 순서 (절대 변경 금지 — Hard Rule 5 보장)

### 1. 교안.docx (`sot-to-instructor.md` 절차)

`sot-to-instructor.md`의 상세 지침을 따라 생성.
완료 후 → `SOT.artifacts.instructor_docx = "output/{이름}/교안.docx"` 기록.

### 2. 큐시트.docx (`sot-to-cuesheet.md` 절차)

`sot-to-cuesheet.md`의 상세 지침을 따라 생성.
완료 후 → `SOT.artifacts.cuesheet_docx = "output/{이름}/큐시트.docx"` 기록.

### 3. qa-guide.docx (`sot-to-qa-guide.md` 절차)

`sot-to-qa-guide.md`의 상세 지침을 따라 생성.
완료 후 → `SOT.artifacts.qa_guide_docx = "output/{이름}/qa-guide.docx"` 기록.

### 4. prep-guide.docx (`sot-to-prep-guide.md` 절차)

`sot-to-prep-guide.md`의 상세 지침을 따라 생성.
완료 후 → `SOT.artifacts.prep_guide_docx = "output/{이름}/prep-guide.docx"` 기록.

### 5. 핸드아웃.docx (`sot-to-handout.md` 절차)

`sot-to-handout.md`의 상세 지침을 따라 생성.
완료 후 → `SOT.artifacts.handout_docx = "output/{이름}/핸드아웃.docx"` 기록.

### 6. 워크시트.docx (`sot-to-worksheet.md` 절차)

`sot-to-worksheet.md`의 상세 지침을 따라 생성.
완료 후 → `SOT.artifacts.worksheet_docx = "output/{이름}/워크시트.docx"` 기록.

### 7. 복습과제.docx (`sot-to-assignment.md` 절차)

`sot-to-assignment.md`의 상세 지침을 따라 생성.
완료 후 → `SOT.artifacts.assignment_docx = "output/{이름}/복습과제.docx"` 기록.

### 8. 슬라이드.pptx (`sot-to-slides.md` 절차) — 반드시 마지막

`sot-to-slides.md`의 상세 지침을 따라 생성.
완료 후 → `SOT.artifacts.slides_pptx = "output/{이름}/슬라이드.pptx"` 기록.

---

## 각 파일 생성 실패 처리

- 실패 시 해당 파일만 재시도 (최대 3회)
- 3회 모두 실패 시 → `blocked` + `blocked_reason: "{파일명} 생성 실패: {에러 메시지}"`
- 성공한 파일은 건드리지 않음

---

## 완료 처리

모든 8개 파일 생성 + SOT.artifacts 기록 완료 시:

```yaml
artifacts:
  generated_at: "{ISO8601 타임스탬프}"  # 예: "2026-05-01T14:23:00+09:00"
```

→ `SOT.meta.status = "phase_f_complete"`
→ `SOT.meta.previous_status = "phase_e_complete"`
