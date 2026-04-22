# SOT (Single Source of Truth)

`lecture-sot.yml`은 강의 설계 전 과정의 **중앙 상태 파일**이다. 모든 Phase가 이 파일을 통해서만 데이터를 읽고 쓴다. 산출물(.docx, .pptx)은 SOT에서 파생되며 직접 수정하지 않는다.

## 섹션 소유권

| 섹션 | 쓰기 Phase | 읽기 Phase |
|------|-----------|-----------|
| `meta` | Orchestrator | 전체 |
| `intake` | Phase A | B, C, D, E, F, G, H |
| `design` | Phase B | C, D, E, F, G |
| `research` | Phase C | E, F |
| `spine` | Phase D | E, F, G, H |
| `content` | Phase E | F, G |
| `artifacts` | Phase F | G, H |
| `validation` | Phase G | H |

## 금지 사항

- SOT를 우회하여 산출물 파일을 직접 수정하지 않는다. 수정은 SOT 먼저 → Phase F 재실행.
- 다른 Phase의 소유 섹션을 수정하지 않는다 (예: Phase E가 `design`을 수정).
- SOT에 없는 데이터를 산출물에 임의로 추가하지 않는다.

## 재실행 Invalidation

| 재실행 Phase | Invalidate 섹션 | 후속 재실행 |
|------------|----------------|-----------|
| A | intake | B ~ H |
| B | design | C(부분), D ~ H |
| C | research | E(부분), F, G |
| D | spine | E ~ H |
| E | content | F ~ H |
| F | artifacts | G(G1), H |
| G | validation | H |

## 스키마 검증

```bash
python3 scripts/validators/sot_validate.py <sot_path>
python3 scripts/validators/sot_validate.py skill/sot/schema.yml --schema-only
```
