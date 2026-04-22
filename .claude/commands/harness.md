이 프로젝트는 Harness 프레임워크를 사용한다. 아래 워크플로우에 따라 작업을 진행하라.

---

## 워크플로우

### A. 탐색

`/docs/` 하위 문서(PRD, ARCHITECTURE, ADR, SKILL_DESIGN)를 읽고 프로젝트의 기획·아키텍처·설계 의도를 파악한다. 필요시 Explore 에이전트를 병렬로 사용한다.

### B. 논의

구현을 위해 구체화하거나 기술적으로 결정해야 할 사항이 있으면 사용자에게 제시하고 논의한다.

### C. Step 설계

사용자가 구현 계획 작성을 지시하면 여러 step으로 나뉜 초안을 작성해 피드백을 요청한다.

설계 원칙:

1. **Scope 최소화** — 하나의 step에서 하나의 레이어 또는 모듈만 다룬다. 여러 모듈을 동시에 수정해야 하면 step을 쪼갠다.
2. **자기완결성** — 각 step 파일은 독립된 Claude 세션에서 실행된다. "이전 대화에서 논의한 바와 같이" 같은 외부 참조는 금지한다. 필요한 정보는 전부 파일 안에 적는다.
3. **사전 준비 강제** — 관련 문서 경로와 이전 step에서 생성/수정된 파일 경로를 명시한다. 세션이 코드를 읽고 맥락을 파악한 뒤 작업하도록 유도한다.
4. **시그니처 수준 지시** — 함수/클래스의 인터페이스만 제시하고 내부 구현은 에이전트 재량에 맡긴다. 단, 설계 의도에서 벗어나면 안 되는 핵심 규칙(SOT 우선, 모듈 계약 등)은 반드시 명시한다.
5. **AC는 실행 가능한 커맨드** — "~가 동작해야 한다" 같은 추상적 서술이 아닌 `python3 scripts/validators/sot_validate.py skill/sot/schema.yml` 같은 실제 실행 가능한 검증 커맨드를 포함한다.
6. **주의사항은 구체적으로** — "조심해라" 대신 "X를 하지 마라. 이유: Y" 형식으로 적는다.
7. **네이밍** — step name은 kebab-case slug로, 해당 step의 핵심 모듈/작업을 한두 단어로 표현한다 (예: `sot-schema`, `phase-a-intake`, `verify-scripts`).

### D. 파일 생성

사용자가 승인하면 아래 파일들을 생성한다.

#### D-1. `phases/index.json` (전체 현황)

이미 존재하면 `phases` 배열의 해당 항목 상태를 업데이트한다. 새 phase는 추가한다.

#### D-2. `phases/{task-name}/index.json` (task 상세)

```json
{
  "project": "lecture-design-v2-modular",
  "phase": "<task-name>",
  "steps": [
    { "step": 0, "name": "sot-schema", "status": "pending" },
    { "step": 1, "name": "verify-scripts", "status": "pending" },
    { "step": 2, "name": "skill-md-skeleton", "status": "pending" }
  ]
}
```

상태 전이:

| 전이 | 기록 | 주체 |
|------|-----|----|
| → `completed` | `completed_at`, `summary` | Claude (summary), execute.py (ts) |
| → `error` | `failed_at`, `error_message` | Claude (msg), execute.py (ts) |
| → `blocked` | `blocked_at`, `blocked_reason` | Claude (reason), execute.py (ts) |

#### D-3. `phases/{task-name}/step{N}.md` (각 step마다 1개)

```markdown
# Step {N}: {이름}

## 읽어야 할 파일

먼저 아래 파일들을 읽고 프로젝트의 아키텍처와 설계 의도를 파악하라:

- `/docs/SKILL_DESIGN.md` (설계의 진실 원천)
- `/docs/ARCHITECTURE.md`
- `/docs/ADR.md`
- {이전 step에서 생성/수정된 파일 경로}

## 작업

{구체적 구현 지시. 파일 경로, 스키마, 핵심 규칙 포함.
시그니처·인터페이스 수준만 제시하고 내부 구현은 재량에 맡김.}

## Acceptance Criteria

```bash
python3 scripts/validators/sot_validate.py skill/sot/schema.yml   # SOT 스키마 유효
python3 scripts/validators/md_lint.py skill/                      # 마크다운 유효
python3 -m pytest scripts/validators/tests/                       # 단위 테스트 통과
```

## 검증 절차

1. 위 AC 커맨드 실행
2. 아키텍처 체크리스트:
   - ARCHITECTURE.md 디렉토리 구조 준수
   - CLAUDE.md CRITICAL 규칙 위반 없음
   - SOT 모듈 계약(reads_sot / writes_sot) 선언 일치
3. 결과에 따라 `phases/{task-name}/index.json` 업데이트:
   - 성공 → `"status": "completed"` + `"summary"`
   - 3회 실패 → `"status": "error"` + `"error_message"`
   - 사용자 개입 필요 → `"status": "blocked"` + `"blocked_reason"` 후 즉시 중단

## 금지사항

- SOT를 우회해 산출물 직접 수정 금지
- 다른 모듈의 SOT 섹션에 쓰기 금지
- 기존 테스트를 깨뜨리지 말 것
```

### E. 실행

```bash
python3 scripts/execute.py {task-name}        # 순차 실행
python3 scripts/execute.py {task-name} --push # 실행 후 push
```

execute.py 자동 처리:
- `feat-{task-name}` 브랜치 생성/checkout
- 가드레일 주입 — CLAUDE.md + docs/*.md 내용을 매 step 프롬프트에 포함
- 컨텍스트 누적 — 완료된 step의 summary를 다음 step 프롬프트에 전달
- 자가 교정 — 실패 시 최대 3회 재시도
- 2단계 커밋 — 코드 변경(`feat`) + 메타데이터(`chore`) 분리

에러 복구:
- **error**: `phases/{task-name}/index.json`에서 해당 step `status`를 `"pending"`으로, `error_message` 삭제 → 재실행
- **blocked**: `blocked_reason` 해결 → `status`를 `"pending"`으로, `blocked_reason` 삭제 → 재실행
