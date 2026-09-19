# Phase I 실행 절차 — NotebookLM 자료 업로드

> 갈래 α(opt-in). `SOT.intake.extensions.nlm_report == true` 일 때만 실행.
> 실행 위치: **G 검증 통과 후, H 최종 전달 전**(`…→F→G→(α: I→J ∥ β: K→L)→H`). H가 분기 완료를 기다린다.
> 도구: `skill/scripts/md_bundle.py`(build_bundle), `nlm` CLI(v0.5.27).

## 0. 게이트 확인 (필수 — 가장 먼저)

1. `SOT.intake.extensions.nlm_report` 읽기.
   - `true` 가 아니면(또는 미설정) → 갈래 α 스킵:
     - `SOT.meta.branch_status.nlm = "skipped"` 기록
     - 사용자에게 "NotebookLM 확장 미선택 — Phase I/J 스킵" 안내 후 종료.
2. `SOT.meta.status == "phase_g_complete"` 확인(3중 검증 완료). 아니면 즉시 중단(상류 미완).
3. 실행 시작 시 `SOT.meta.branch_status.nlm = "i_running"` 기록.

## 1. nlm CLI · 인증 확인

1. `nlm` 가 PATH 에 있는지 확인:
   ```bash
   which nlm || export PATH="$HOME/.local/bin:$PATH"
   ```
   PATH 추가 후에도 없으면 → `blocked`: "nlm CLI 미설치. `uv tool install notebooklm-mcp-cli` 안내."
2. 인증 상태 확인:
   ```bash
   nlm login --check
   ```
   - 유효하지 않으면(만료/미인증) → `blocked`:
     "NotebookLM 로그인 만료. `nlm login` 재실행 후 다시 시도하세요." 안내하고 **재시도 대기**.
   - 인증 자동 강행 금지 — 사용자에게 안내만 한다.

## 2. 노트북 생성/선택 (강의명 기반)

1. 노트북명 = `SOT.meta.title` (없으면 "강의").
2. 기존 노트북 재사용 여부:
   - `SOT.nlm.notebook_id` 가 이미 있으면 그 노트북을 사용(재실행 대비).
   - 없으면 새로 생성:
     ```bash
     nlm notebook create "{SOT.meta.title}"
     ```
   - 출력에서 notebook id 를 파싱해 `SOT.nlm.notebook_id` 에 기록.
3. 노트북 생성 실패 시 → `error`: 출력 메시지와 함께 중단.

## 3. 업로드용 md 번들 생성

NotebookLM 은 docx 업로드를 지원하지 않으므로, `SOT.content` 를 순수 마크다운으로 추출한다.

```bash
python3 -c "
import yaml, sys
sys.path.insert(0, 'skill/scripts')
from md_bundle import build_bundle
sot = yaml.safe_load(open('<SOT 경로>').read())
md = build_bundle(sot)
open('output/{강의이름}/nlm-bundle.md', 'w').write(md)
print(len(md), 'chars')
"
```

- **업로드 대상 제한**: `build_bundle` 은 `SOT.content.slides` 의 title/body 만 추출한다.
  SOT.content 는 상류(Phase C fact-check, Phase E E-gate)에서 `verified=true` 만 통과시켰으므로,
  이 번들은 검증된 콘텐츠 기반이다. **번들 외의 미검증 자료를 임의로 추가하지 마라.**
- 번들이 비었거나(제목만, 슬라이드 0개) 의미 있는 본문이 없으면 → `blocked`:
  "업로드할 검증 콘텐츠 0건 — 상류 Phase E/C 검증 결과를 재확인하세요." (중단, 빈 업로드 금지)

## 4. 업로드 + 인덱싱 대기

```bash
nlm source add {notebook_id} \
  --text "$(cat output/{강의이름}/nlm-bundle.md)" \
  --title "{SOT.meta.title} — 강의 콘텐츠" \
  --wait --wait-timeout 60
```

- `--wait` 로 인덱싱(통상 5~30초) 완료까지 대기.
- 출력에서 source id 를 파싱해 `SOT.nlm.source_ids` 에 append.
- **인덱싱 타임아웃**: 60초 내 미완료 시 → `--wait` 없이 1회 재시도하고 부분 진행으로 간주.
  source 가 생성은 됐으나 인덱싱 미완이면 source_id 는 기록하되, Phase J 진입 전 잠시 더 대기 권고를 남긴다.
- **업로드 자료 0건**: source add 가 모두 실패해 `source_ids` 가 비면 → 중단(상류 검증 재확인). `i_complete` 전이 금지.

## 5. SOT 기록 + 상태 전이

1. `SOT.nlm.notebook_id`, `SOT.nlm.source_ids`, `SOT.nlm.status = "i_complete"` 기록.
2. `SOT.meta.branch_status.nlm = "i_complete"` 전이(분기 상태의 단일 권위 소스).
3. 하네스 `on_complete: phase_i_complete` 이벤트로 J 진입을 트리거한다.
   - **주의**: 갈래 α·β가 G 후 병렬 실행되므로 분기 모듈은 `meta.status`(메인 체인 상태)를 **덮어쓰지 않는다**. 분기 진행은 `branch_status.nlm`/`branch_status.promo`로만 추적하고, `meta.status`는 H가 분기 완료를 확인한 뒤 `phase_h_complete`로 전이한다.
4. 사용자에게 보고: 노트북명, 업로드된 소스 수, 다음 단계(Phase J 요약보고서) 안내.

## 에러 처리 요약

| 상황 | 처리 |
|------|------|
| nlm CLI 미설치 | `blocked` + 설치 안내 |
| 인증 만료 | `blocked` + `nlm login` 재시도 안내 (자동 강행 금지) |
| 노트북 생성 실패 | `error` + 출력 메시지 |
| 업로드 자료 0건 | 중단 + 상류 검증 재확인 (`i_complete` 금지) |
| 인덱싱 타임아웃 | `--wait` 없이 1회 재시도 + 부분 진행 |
