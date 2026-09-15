# lecture_skill_build
> 이 저장소가 Wave AI Networks의 강의 설계 스킬 정본입니다.

강의 기획 스킬 `lecture-design-v2-modular` 의 **빌드 프로젝트** (Harness 기반).

이 프로젝트는 **스킬을 만드는 개발 환경**이다. 최종 산출물은 `skill/` 폴더에 누적되는 스킬 본체이고, 스킬이 실행됐을 때 생성되는 강의 패키지는 `output/{강의이름}/` 에 저장된다.

## 빠른 시작 — Claude Code 에서 빌드 실행

### 1. 사전 준비 (한 번만)

```bash
# 현재 위치 확인
cd ~/Desktop/Ai_works/Claude_skills/lecture_skill_build

# git 초기화 (Harness 는 git 브랜치를 사용)
git init
git add -A
git commit -m "chore: initial harness scaffolding"

# .claude/settings.json 활성화 (보안 상 .template 로 제공됨)
mv .claude/settings.json.template .claude/settings.json

# Python 의존성 설치
pip3 install pyyaml jsonschema pytest python-docx python-pptx
```

필요 도구 확인:
- `claude` (Claude Code CLI, 터미널에서 동작)
- `python3` 3.10+
- `git`

### 2. Phase 0 실행

```bash
python3 scripts/execute.py 0-foundation
```

execute.py 가 자동으로 진행하는 일:
- `feat-0-foundation` 브랜치 생성/체크아웃
- step0.md 부터 순차 실행 (각각 독립 Claude 세션)
- 매 step 마다 `CLAUDE.md + docs/*.md` 가드레일 주입
- AC 실패 시 최대 3회 재시도
- 완료된 step 의 summary 를 다음 step 에 컨텍스트로 전달
- 2단계 커밋 (feat 코드 + chore 메타)
- 사용자 개입 필요 시 `blocked` 상태로 중단

### 3. Phase 0 완료 후

```bash
# 상태 확인
cat phases/index.json
cat phases/0-foundation/index.json

# 모든 step 이 completed 인지 확인
# 다음 phase 로 진행
python3 scripts/execute.py 1-modules-core
```

### 4. 전체 빌드 순서

```bash
python3 scripts/execute.py 0-foundation       # ~3~4시간 (Claude 세션 기준)
python3 scripts/execute.py 1-modules-core     # ~5~6시간
python3 scripts/execute.py 2-modules-content  # ~3~4시간
python3 scripts/execute.py 3-modules-validation  # ~4~5시간
python3 scripts/execute.py 4-e2e-test         # ~반나절
python3 scripts/execute.py 5-deploy --push    # ~1시간 (자동 push 포함)
```

※ Phase 1~5 의 각 step.md 는 **해당 phase 실행 시점에 작성**된다. Harness 의 just-in-time 패턴 — 이전 phase 산출물을 보고 다음 phase step 을 정제한다.

## 디렉토리 구조

```
lecture_skill_build/
├── CLAUDE.md                    # 프로젝트 CRITICAL 규칙
├── docs/                        # 가드레일 (매 step 프롬프트에 자동 주입)
│   ├── PRD.md
│   ├── ARCHITECTURE.md
│   ├── ADR.md
│   └── SKILL_DESIGN.md
├── .claude/
│   ├── settings.json.template   # 사용 전 .template 제거
│   └── commands/
│       ├── harness.md           # /harness 워크플로우
│       └── review.md            # /review 체크리스트
├── phases/                      # 빌드 작업 단위
│   ├── index.json               # 6 phase 전체 인덱스
│   ├── 0-foundation/            # step0~3.md 상세 작성됨
│   ├── 1-modules-core/          # README.md + step.md 는 phase 실행 시 생성
│   ├── 2-modules-content/
│   ├── 3-modules-validation/
│   ├── 4-e2e-test/
│   └── 5-deploy/
├── scripts/
│   ├── execute.py               # Harness 실행기
│   ├── test_execute.py
│   └── validators/              # STUB 상태. Phase 0 에서 실구현
│       ├── sot_validate.py
│       ├── md_lint.py
│       ├── verify_hard_rules.py
│       ├── module_contract_check.py
│       └── tests/test_smoke.py
├── skill/                       # ★ 빌드 산출물 — Phase 0 부터 누적
└── output/                      # ★ 스킬 런타임 산출물 — 스킬 실행 후 누적
```

## 중간 개입 (blocked 상태 대응)

step 이 `blocked` 상태로 멈추면:

1. `phases/{phase}/index.json` 에서 해당 step 의 `blocked_reason` 확인
2. 사유 해결 (예: pip 설치 권한 허용, SOT 섹션 사용자 합의 등)
3. 해당 step 의 `status` 를 `"pending"` 으로 되돌리고 `blocked_reason` 삭제
4. 재실행: `python3 scripts/execute.py {phase}`

## 에러 복구

step 이 3회 재시도 후 `error` 상태가 되면:

1. `phases/{phase}/index.json` 에서 `error_message` 확인
2. step{N}.md 를 수정하여 지시를 명확히 하거나, 해당 step 의 사전 조건을 확인
3. 해당 step 의 `status` 를 `"pending"` 으로 되돌리고 `error_message` 삭제
4. 재실행

## 완성된 스킬 설치

모든 phase 완료 후:

1. `dist/lecture-design-v2-modular-{date}.zip` 파일 생성 (Phase 5 산출물)
2. `dist/INSTALL.md` 의 설치 절차 따르기
3. Cowork 에서 "강의 기획해줘" 같은 트리거로 테스트

## 강의 생산 (배포 이후)

스킬이 Cowork 에 설치되면, 새 강의를 만들 때마다:

```
사용자: "중고등 교사 대상 2시간 AI 리터러시 특강 강의 만들어줘"
Claude: (이 스킬 호출) → Phase A 부터 진행 → output/2026-06-ai-literacy/ 에 5종 산출물 생성
```

## 비용 안내 (정직)

Harness 는 매 step 마다 `claude -p` (독립 세션)를 호출한다. 따라서:
- 빌드 전체(6 phase, 약 20~25 step): API 사용료 또는 Claude 구독 포함 사용량 차감
- 사전에 사용량·요금제 확인 권장
- 실패 재시도 시 추가 호출 발생

## 설계 근거

이 프로젝트의 모든 설계 결정은 `docs/ADR.md` 에 기록되어 있다. 읽어보면 왜 이런 구조를 택했는지 이해할 수 있다.

주요 결정 요약:
- **시간 척추 우선** (ADR-001)
- **SOT 단일 원천** (ADR-002)
- **모듈화 + 계약** (ADR-003)
- **Harness 를 빌드 인프라로** (ADR-004)
- **서브에이전트는 3곳만** (ADR-006)
- **Phase 5 산출물은 직렬 생성** (ADR-007)
