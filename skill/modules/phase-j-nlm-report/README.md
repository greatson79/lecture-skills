---
module_id: phase-j-nlm-report
prerequisite_status: phase_i_complete
reads_sot: [meta, nlm]
writes_sot: [nlm]
invokes_agents: []
parallel_execution: false
hooks: []
on_complete: phase_j_complete
on_error: phase_j_error
on_blocked: phase_j_blocked
---

# Phase J — NotebookLM 요약보고서 생성 (갈래 α)

Phase I 에서 업로드한 소스를 바탕으로 NotebookLM 스튜디오 보고서(Briefing Doc)를 생성·다운로드한다.
CLI 가용성 실패 시 `ask_question` 종합 합성으로 폴백하되, **정식 보고서가 아님을 명시**한다.

## 선행조건

- Phase I 완료: `SOT.nlm.notebook_id` 존재 (없으면 중단 — 업로드 단계 미완)
- `SOT.meta.branch_status.nlm == "i_complete"` 권장 확인

## 입력 (reads_sot)

| 섹션 | 읽는 필드 |
|------|----------|
| meta | title, branch_status |
| nlm | notebook_id, source_ids |

## 출력 (writes_sot: nlm)

```yaml
nlm:
  report:
    artifact_id: "art-briefing-001"
    format: "Briefing Doc"
    local_path: "output/{강의이름}/nlm-요약보고서.md"
```

추가로 `SOT.meta.branch_status.nlm = "j_complete"` 전이.

## 실행 절차 요약

상세 절차는 `prompt.md` 참조.

1. `nlm_adapter.create_report(notebook_id, fmt="Briefing Doc")` → artifact 생성.
2. `nlm studio status` 로 완료 폴링(5초 간격).
3. `nlm_adapter.download_report(notebook_id, out_path)` → `output/{강의이름}/nlm-요약보고서.md` 저장.
4. `SOT.nlm.report` 기록, `branch_status.nlm = j_complete`.

## 폴백 (NlmUnavailable)

`create_report`/`download_report` 가 `NlmUnavailable`(CLI 미설치/실패)을 던지면:

- `ask_question`(NotebookLM MCP) 종합 합성으로 대체한다.
- **사용자에게 "NotebookLM 스튜디오 정식 보고서가 아닌, 합성 요약"임을 반드시 명시한다.**
- 합성 결과도 `output/{강의이름}/nlm-요약보고서.md` 에 저장하되, 파일 상단에 합성 고지 문구를 넣는다.
- `nlm.report.format = "synthesized-summary (fallback)"` 로 구분 기록.

## 진실성 주의 (README 명시 — 안전망 아님)

- 보고서는 **업로드 자료만 요약**한다. NotebookLM 의 grounding(소스 기반 응답)은 "소스에 충실"하다는 뜻이지,
  **소스 내용이 진실임을 보증하지 않는다 (grounding ≠ 진실).**
- 진실성의 근거는 **상류 검증**(Phase C fact-check, Phase E E-gate, HR-F1/F2)이다.
  이 보고서는 진실성 안전망이 아니며, 검증되지 않은 내용을 사후에 걸러주지 않는다.
- 따라서 Phase J 보고서를 사실 검증의 대체물로 신뢰해서는 안 된다.

## 검증

```bash
python3 scripts/validators/module_contract_check.py phase-j-nlm-report
python3 scripts/validators/md_lint.py skill/modules/phase-j-nlm-report/
```

보고서 기록 확인:

```bash
python3 -c "
import yaml
from pathlib import Path
for ex in ['success.yml', 'fallback.yml']:
    data = yaml.safe_load(Path(f'skill/modules/phase-j-nlm-report/examples/{ex}').read_text())
    rep = data['nlm']['report']
    assert rep['local_path'], f'{ex}: local_path 누락'
    assert rep['format'], f'{ex}: format 누락'
    assert data['meta']['branch_status']['nlm'] == 'j_complete'
print('OK')
"
```

## 금지사항

- Phase I 미완(`SOT.nlm.notebook_id` 부재)인데 실행
- 폴백 시 "정식 보고서 아님" 고지 누락
- 보고서를 진실성 안전망으로 제시 (grounding ≠ 진실)
- `nlm` 섹션 외 SOT 섹션 쓰기

## 예시

- `examples/success.yml` — 스튜디오 Briefing Doc 정상 생성·다운로드 케이스
- `examples/fallback.yml` — `NlmUnavailable` 폴백(합성 요약 + 고지) 케이스
