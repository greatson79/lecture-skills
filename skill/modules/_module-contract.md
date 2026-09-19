# 모듈 계약 (Module Contract)

모든 `skill/modules/*/` 디렉토리는 이 규약을 따른다.

## 필수 파일

- `README.md` — 모듈 진입점, YAML frontmatter 필수
- `prompt.md` — 해당 Phase 에서 Claude 가 실행할 절차 (자연어)
- `examples/` — 최소 1개 작동 예시 (`.md` 또는 `.yml`) (CRITICAL 규칙)

## README.md Frontmatter 스키마

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["module_id", "prerequisite_status", "reads_sot", "writes_sot", "on_complete"],
  "additionalProperties": false,
  "properties": {
    "module_id": {
      "type": "string",
      "minLength": 1,
      "pattern": "^[a-z_][a-z0-9_-]*$",
      "description": "모듈 식별자. 디렉토리명과 일치 (소문자, 숫자, 하이픈, 언더스코어만 허용)"
    },
    "prerequisite_status": {
      "type": "string",
      "minLength": 1,
      "description": "이 모듈 실행 전 SOT.meta.status 가 갖춰야 할 값"
    },
    "reads_sot": {
      "type": "array",
      "items": {"type": "string"},
      "description": "읽기 허용된 SOT 섹션 목록"
    },
    "writes_sot": {
      "type": "array",
      "items": {"type": "string"},
      "description": "쓰기 허용된 SOT 섹션 목록"
    },
    "invokes_agents": {
      "type": "array",
      "items": {"type": "string"},
      "description": "서브에이전트 사용 시 에이전트 식별자 목록"
    },
    "parallel_execution": {
      "type": "boolean",
      "description": "병렬 실행 여부"
    },
    "hooks": {
      "type": "array",
      "items": {"type": "string"},
      "description": "완료 후 트리거되는 사용자 게이트 목록"
    },
    "on_complete": {
      "type": "string",
      "minLength": 1,
      "description": "성공 시 SOT.meta.status 전이 값"
    },
    "on_error": {
      "type": "string",
      "description": "실패 시 상태 값"
    },
    "on_blocked": {
      "type": "string",
      "description": "사용자 게이트 대기 시 상태 값"
    }
  }
}
```

## 필수 섹션 순서

README.md 본문은 다음 순서를 따른다:

1. 모듈 한 줄 요약
2. 입력 (reads_sot 섹션별 어떤 필드를 읽는가)
3. 출력 (writes_sot 섹션에 어떤 필드를 쓰는가)
4. 실행 절차 요약 (prompt.md 에 상세)
5. 검증 (이 모듈의 출력이 올바른지 확인하는 방법)
6. 금지사항
7. 예시 (examples/ 경로 안내)

## reads_sot / writes_sot 선언 규칙

- 값은 `schema.yml` 의 최상위 섹션명 배열
- 선언 외 섹션을 수정하면 `module_contract_check.py` 가 탐지
- `writes_sot` 가 `[]` 인 모듈은 순수 읽기 전용 (현재 설계상 없음)
- 여러 모듈이 같은 섹션을 `writes_sot` 에 선언하는 것 금지 (충돌)
- `meta` 섹션은 Orchestrator 가 관리하며, 개별 모듈은 `reads_sot` 에만 선언 가능

## 금지사항 (모든 모듈 공통)

- SOT 우회: 산출물 파일 직접 수정
- 다른 모듈의 SOT 섹션 쓰기
- `examples/` 비어있는 채 릴리스
- hardcoded 절대 경로 (`/Users/...` 등) 사용
- `writes_sot` 에 선언되지 않은 섹션에 데이터 쓰기

## 언더스코어 prefix 규칙

`_` 로 시작하는 디렉토리(`_module-contract.md` 가 있는 디렉토리, `_sample/` 등)는
`module_contract_check.py` 가 검사 대상에서 자동 제외한다.
