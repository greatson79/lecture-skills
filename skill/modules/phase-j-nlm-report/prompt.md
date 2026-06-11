# Phase J 실행 절차 — NotebookLM 요약보고서 생성

> 갈래 α. 선행: Phase I 완료(`SOT.nlm.notebook_id` 존재).
> 도구: `skill/scripts/nlm_adapter.py`(create_report/download_report, NlmUnavailable), `nlm` CLI.

## 0. 선행조건 확인

1. `SOT.nlm.notebook_id` 존재 확인. 없으면 → 중단: "Phase I 미완 — 먼저 자료 업로드 필요."
2. `SOT.meta.branch_status.nlm` 이 `i_complete` 인지 확인(권장).
3. 실행 시작 시 `SOT.meta.branch_status.nlm = "j_running"` 기록.

## 1. 보고서 생성 (create_report)

```bash
python3 -c "
import sys
sys.path.insert(0, 'skill/scripts')
from nlm_adapter import create_report, NlmUnavailable
try:
    out = create_report('{notebook_id}', fmt='Briefing Doc')
    print('CREATED', out)
except NlmUnavailable as e:
    print('FALLBACK', e)
"
```

- 성공 → 출력에서 artifact 식별자 파싱(가능하면), 2단계로.
- `NlmUnavailable`(CLI 미설치/실패) → **4단계 폴백**으로 전환.

## 2. 완료 폴링 (studio status)

```bash
nlm studio status
```

- 5초 간격으로 폴링하며 해당 artifact 의 status 가 완료(ready/done)인지 확인.
- 합리적 횟수(예: 최대 ~12회 = 1분) 내 미완료면 한 번 더 대기 안내 후 재폴링.
- 생성 실패(에러 status)면 → **재시도 1회**, 그래도 실패면 4단계 폴백.

## 3. 다운로드 (download_report)

```bash
python3 -c "
import sys
sys.path.insert(0, 'skill/scripts')
from nlm_adapter import download_report, NlmUnavailable
try:
    path = download_report('{notebook_id}', 'output/{강의이름}/nlm-요약보고서.md')
    print('DOWNLOADED', path)
except NlmUnavailable as e:
    print('FALLBACK', e)
"
```

- 다운로드 실패 시 → 경로·권한 확인(`output/{강의이름}/` 디렉토리 존재·쓰기 권한). 1회 재시도 후 폴백.
- 성공 → 5단계 기록.

## 4. 폴백 — ask_question 종합 합성 (NlmUnavailable 시)

CLI 가용성 실패(`create`/`download`)일 때만 진입.

1. NotebookLM MCP `ask_question`(또는 `nlm notebook query`)으로 업로드 소스 기반 종합 요약을 합성한다.
   예: "이 노트북의 소스를 바탕으로 강의 핵심 요지, 주요 개념, 청중이 얻을 학습 결과를 요약하라."
2. 합성 결과를 `output/{강의이름}/nlm-요약보고서.md` 에 저장하되, **파일 상단에 고지 문구**를 넣는다:

   ```markdown
   > ⚠️ 이 문서는 NotebookLM 스튜디오 정식 보고서가 아니라, ask_question 으로 생성한 **합성 요약**입니다.
   > 사실성의 근거는 상류 검증(Phase C/E)이며, 이 합성 요약은 진실성 안전망이 아닙니다.
   ```
3. 사용자에게도 동일하게 "정식 보고서가 아닌 합성 요약"임을 명시 보고한다.
4. `SOT.nlm.report.format = "synthesized-summary (fallback)"` 로 구분 기록.

## 5. SOT 기록 + 상태 전이

1. `SOT.nlm.report` 기록:
   - `artifact_id`: 스튜디오 artifact 식별자(폴백 시 비워두거나 `"fallback"`).
   - `format`: `"Briefing Doc"`(정상) 또는 `"synthesized-summary (fallback)"`(폴백).
   - `local_path`: `"output/{강의이름}/nlm-요약보고서.md"`.
2. `SOT.meta.branch_status.nlm = "j_complete"` 전이(갈래 α 마감 — 분기 상태의 단일 권위 소스).
3. 하네스 `on_complete: phase_j_complete` 이벤트로 갈래 α 완료를 알린다.
   - **주의**: 갈래 α·β가 G 후 병렬 실행되므로 분기 모듈은 `meta.status`(메인 체인 상태)를 **덮어쓰지 않는다**. `meta.status`의 `phase_h_complete` 전이는 H가 `branch_status.nlm`·`branch_status.promo` 두 갈래 완료를 확인한 뒤 수행한다.
4. 사용자 보고: 보고서 경로, 생성 방식(정식/합성 폴백), 진실성 주의(아래) 안내.

## 진실성 주의 (보고 시 반드시 전달)

- 보고서는 **업로드 자료만 요약**한다. grounding(소스 충실)은 **진실 보증이 아니다 (grounding ≠ 진실).**
- 진실성 근거는 상류 검증(Phase C fact-check, Phase E E-gate, HR-F1/F2)이며,
  이 보고서는 안전망이 아니다. 검증되지 않은 내용을 사후에 걸러주지 않는다.

## 에러 처리 요약

| 상황 | 처리 |
|------|------|
| Phase I 미완(notebook_id 부재) | 중단 + 업로드 선행 안내 |
| create 가용성 실패 (NlmUnavailable) | 폴백(ask_question) + "정식 보고서 아님" 고지 |
| 생성 실패 (studio status 에러) | 재시도 1회 → 그래도 실패 시 폴백 |
| 다운로드 실패 | 경로·권한 확인 + 1회 재시도 → 폴백 |
