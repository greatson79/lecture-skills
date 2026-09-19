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

# phase-f-artifacts — 8종 산출물 생성

SOT.content를 읽어 8종 파일(docx × 7 + pptx × 1)을 직렬로 생성한다. 각 파일은 SOT에서만 파생되며, 생성 순서는 고정이다. 사실주장에는 **출처 노트**를 부착해 강사가 통계·인용을 방어할 수 있게 한다(진실성).

## 입력 (reads_sot)

| 섹션 | 읽는 필드 |
|------|----------|
| meta | title, status, duration_min |
| intake | audience, duration, format, constraints |
| design | outcomes, assessments |
| research | evidence_pack, evidence (출처 노트용 source_url·source_quote) |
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

## 출처 노트 (Source Notes) — 진실성 규칙

산출물의 **사실주장**(통계·고유수치·인용·검증 가능한 사실 단언)에는 SOT의 검증된 근거를 역참조하는 **출처 노트**를 부착한다. 강사가 강의 중·후에 통계·인용을 방어할 수 있게 하는 진실성 장치다.

### 역참조 경로

```
content.factual_claims[].evidence_id  ──▶  research.evidence[].{source_url, source_quote, reliability}
        (E-gate가 채운 검증된 매핑)              (fact-checker가 원문 실독 후 기록한 출처)
```

- 산출물에 사실주장이 본문으로 들어갈 때, 그 주장의 `factual_claims` 항목에서 `evidence_id`를 찾아 `research.evidence`의 해당 항목(`source_url`·`source_quote`)을 추적한다.
- 추적한 출처를 **각주 또는 "출처:" 표기**로 산출물에 부착한다.

### 산출물별 부착 방식

| 산출물 | 출처 노트 형식 |
|--------|---------------|
| 교안.docx | 해당 스크립트 문단 끝 각주 `[출처: {source_url}]` |
| 핸드아웃.docx | 통계·인용 옆 인라인 `(출처: {도메인}, {source_quote 요약})` |
| 슬라이드.pptx | 통계가 실린 슬라이드 하단 출처 캡션 |
| qa-guide.docx | 근거 인용 시 출처 URL 병기 |

### 규율

- **출처 노트 누락 금지**: `evidence_id`가 있는 사실주장은 산출물에 출처 노트 없이 실리지 않는다.
- **orphan 차단**: `evidence_id: null`(미검증·미참조)인 주장은 E-gate(HR-F2)에서 이미 차단되므로, F 진입 시점에 산출물에 들어가는 사실주장은 전부 추적 가능하다.
- **AI 기억 인용 금지**: 출처는 반드시 `research.evidence`에서 읽는다. 모델 기억으로 출처를 지어내지 않는다(절대기준 — 사실 무오류).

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

각 파일 생성 직후 SOT.artifacts 경로 기록. 사실주장이 포함된 파일은 위 **출처 노트** 규칙을 함께 적용한다.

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
