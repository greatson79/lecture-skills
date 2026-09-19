---
module_id: phase-i-nlm-upload
prerequisite_status: phase_g_complete
reads_sot: [meta, intake, artifacts, content]
writes_sot: [nlm]
invokes_agents: []
parallel_execution: false
hooks: []
on_complete: phase_i_complete
on_error: phase_i_error
on_blocked: phase_i_blocked
---

# Phase I — NotebookLM 자료 업로드 (갈래 α, opt-in)

검증(G) 통과한 강의 콘텐츠를 NotebookLM 노트북에 업로드해, Phase J 요약보고서 생성의 소스로 삼는다.
이 모듈은 **선택적 확장**이며 `intake.extensions.nlm_report == true` 일 때만 실행된다.

> **실행 위치(PRD 모델)**: 갈래 α는 **G 검증 통과 후, H 최종 전달 전**에 실행된다(`A→B→C★→D→E→[E-gate]→F→G→(α: I→J ∥ β: K→L)→H`). H는 두 갈래(α·β) 완료를 `branch_status`로 기다리는 **최종 통합 전달**이다. 즉 부가 자료는 H 이후가 아니라 **H가 기다리는 분기 산출물**이다.

## 선행조건

- `SOT.meta.status == phase_g_complete` (3중 검증 통과한 콘텐츠 기반 부가 자료 생성. H 최종 전달 전 분기 실행)
- `SOT.intake.extensions.nlm_report == true` — `false` 또는 미설정이면 갈래 α 전체 스킵
  (`SOT.meta.branch_status.nlm = "skipped"` 기록 후 종료)
- `nlm` CLI 가 PATH 에 있어야 함. 없으면 `$HOME/.local/bin` 을 PATH 에 추가해야 할 수 있다.

## 입력 (reads_sot)

| 섹션 | 읽는 필드 |
|------|----------|
| meta | title (노트북명 기반), status, branch_status |
| intake | extensions.nlm_report (실행 여부 게이트) |
| artifacts | (참고용 — 산출물 경로. docx 는 업로드 불가하므로 직접 업로드하지 않음) |
| content | glossary, slides (업로드용 md 번들의 원천) |

## 출력 (writes_sot: nlm)

```yaml
nlm:
  notebook_id: "nb-abc123"
  source_ids: ["src-001"]
  status: "i_complete"
```

추가로 `SOT.meta.branch_status.nlm` 을 `i_running` → `i_complete` 로 전이한다.
(`branch_status` 가 분기 상태의 단일 권위 소스이며, `nlm.status` 는 요약/표시용이다.)

## 실행 절차 요약

상세 절차는 `prompt.md` 참조.

1. 게이트 확인 (`extensions.nlm_report`) → false 면 skip.
2. `nlm login --check` 로 인증 확인. 만료 시 안내 후 중단.
3. 노트북 생성/선택 (강의명 기반) → `notebook_id` 기록.
4. `md_bundle.build_bundle(SOT)` 로 검증 통과 content 를 md 번들 추출 (docx 업로드 불가 대응).
5. `nlm source add ... --text ... --wait` 로 업로드 + 인덱싱 대기 → `source_ids` 기록.
6. `SOT.nlm` 기록, `branch_status.nlm = i_complete`.

## 업로드 대상 제한 (사실 무오류)

- **`verified=true` 콘텐츠 기반 자료만 업로드한다.** 상류(Phase C fact-check / Phase E E-gate)에서
  검증된 content 만 SOT 에 들어와 있으므로, `build_bundle` 이 추출하는 `SOT.content` 가 업로드 대상이다.
- 미검증·추측성 자료를 별도로 만들어 업로드하지 않는다. 업로드는 SOT.content 의 충실한 추출이어야 한다.

## 검증

```bash
python3 scripts/validators/module_contract_check.py phase-i-nlm-upload
python3 scripts/validators/md_lint.py skill/modules/phase-i-nlm-upload/
```

업로드 결과 확인:

```bash
python3 -c "
import yaml
from pathlib import Path
data = yaml.safe_load(Path('skill/modules/phase-i-nlm-upload/examples/success.yml').read_text())
nlm = data['nlm']
assert nlm['notebook_id'], 'notebook_id 누락'
assert nlm['source_ids'], 'source_ids 0건 — 업로드 실패'
assert data['meta']['branch_status']['nlm'] == 'i_complete'
print('OK')
"
```

## 금지사항

- `intake.extensions.nlm_report != true` 인데 실행
- 미검증 자료 업로드 (SOT.content 외의 임의 자료 생성·업로드)
- docx 파일 직접 업로드 시도 (NotebookLM 미지원 — md 번들로 변환)
- `nlm` 섹션 외 SOT 섹션 쓰기
- 업로드 자료 0건인데 `i_complete` 로 전이

## 예시

- `examples/success.yml` — `nlm.notebook_id` + `source_ids` 기록된 `i_complete` 상태 SOT 예시
