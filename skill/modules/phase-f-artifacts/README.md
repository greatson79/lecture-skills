---
module_id: phase-f-artifacts
prerequisite_status: phase_e_complete
reads_sot: [meta, intake, design, research, spine, content]
writes_sot: [artifacts]
invokes_agents: []
parallel_execution: false
hooks: []
on_complete: phase_f_complete
on_error: phase_f_error
on_blocked: phase_f_blocked
---

# phase-f-artifacts — 7종 산출물 생성

SOT.content를 읽어 7종 파일을 직렬로 생성한다. 각 파일은 SOT에서만 파생되며, 생성 순서는 고정이다.

## 입력 (reads_sot)

| 섹션 | 읽는 필드 |
|------|----------|
| meta | title, status, duration_min |
| intake | audience, duration, format, constraints |
| design | outcomes, assessments |
| research | evidence_pack |
| spine | total_min, blocks |
| content | glossary, slides, activities |

## 출력 (writes_sot: artifacts)

```yaml
artifacts:
  instructor_docx: "output/{강의이름}/교안.docx"
  cuesheet_docx:   "output/{강의이름}/큐시트.docx"
  qa_guide_docx:   "output/{강의이름}/qa-guide.docx"
  prep_guide_docx: "output/{강의이름}/prep-guide.docx"
  handout_docx:    "output/{강의이름}/핸드아웃.docx"
  worksheet_docx:  "output/{강의이름}/워크시트.docx"
  assignment_docx: "output/{강의이름}/복습과제.docx"
  slides_pptx:     "output/{강의이름}/슬라이드.pptx"
  generated_at:    "2026-05-01T14:00:00+09:00"
```

## 실행 절차 요약

상세 절차는 `prompt.md` 참조. 생성 순서 (변경 금지):

1. 교안.docx
2. 큐시트.docx
3. qa-guide.docx
4. prep-guide.docx
5. 핸드아웃.docx
6. 워크시트.docx
7. 복습과제.docx
8. 슬라이드.pptx ← 마지막

각 파일 생성 직후 SOT.artifacts 경로 기록.

## 검증

```bash
python3 scripts/validators/module_contract_check.py phase-f-artifacts
python3 -c "
import yaml
from pathlib import Path
data = yaml.safe_load(Path('skill/modules/phase-f-artifacts/examples/ga4-workshop.yml').read_text())
arts = data['artifacts']
required = ['slides_pptx','instructor_docx','handout_docx','worksheet_docx',
            'cuesheet_docx','assignment_docx','qa_guide_docx','prep_guide_docx','generated_at']
for k in required:
    assert k in arts, f'artifacts.{k} 누락'
print('OK')
"
```

## 금지사항

- 생성 순서 변경 (Hard Rule 5 — 용어 일관성은 직렬 처리로 보장)
- SOT 우회: 산출물 파일 직접 수정
- 핸드아웃에 워크시트 내용 포함 (ADR-010)
- 병렬 파일 생성

## 예시

`examples/ga4-workshop.yml` — artifacts 섹션까지 채운 완성 SOT 예시
