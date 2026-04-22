# 모듈 계약 템플릿

모든 `skill/modules/{phase}/README.md` 최상단에 아래 YAML frontmatter를 포함한다.

```yaml
---
module_id: phase-x-name
prerequisite_status: phase_w_complete
reads_sot:
  - meta
  - intake
writes_sot:
  - design
invokes_agents: []
parallel_execution: false
hooks: []
on_complete: phase_x_complete
on_error: phase_x_error
on_blocked: phase_x_blocked
---
```

## 필드 설명

| 필드 | 필수 | 타입 | 설명 |
|---|---|---|---|
| `module_id` | Y | string | 모듈 식별자. 디렉토리명과 일치 |
| `prerequisite_status` | Y | string | 이 모듈 실행 전 SOT.meta.status가 갖춰야 할 값 |
| `reads_sot` | Y | list | 읽기 허용된 SOT 섹션 목록 |
| `writes_sot` | Y | list | 쓰기 허용된 SOT 섹션 목록 |
| `invokes_agents` | N | list | 서브에이전트 사용 시 에이전트 식별자 |
| `parallel_execution` | N | bool | 병렬 실행 여부 (기본 false) |
| `hooks` | N | list | 완료 후 트리거되는 사용자 게이트 |
| `on_complete` | Y | string | 성공 시 SOT.meta.status 전이 값 |
| `on_error` | N | string | 실패 시 상태 값 |
| `on_blocked` | N | string | 사용자 게이트 대기 시 상태 값 |

## 검증

`module_contract_check.py`가 다음을 자동 검증한다:

- 필수 키(`module_id`, `prerequisite_status`, `reads_sot`, `writes_sot`, `on_complete`) 존재
- `reads_sot`/`writes_sot` 값이 `schema.yml` 섹션명과 일치
- `on_complete` 값이 `schema.yml` meta.status enum에 존재
- 두 모듈이 같은 `writes_sot` 섹션을 선언하지 않음 (충돌 검출)

## 규칙

- 선언하지 않은 SOT 섹션을 읽거나 쓰지 않는다.
- SOT 스키마 변경 시 영향받는 모든 모듈의 계약을 같은 step에서 업데이트한다.
- `meta` 섹션은 Orchestrator가 관리하며, 개별 모듈은 `reads_sot`에만 선언할 수 있다 (Orchestrator 제외).
