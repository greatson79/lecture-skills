# Phase E 실행 절차 — 콘텐츠 저작

## 전제 조건

이 절차를 시작하기 전에 `SOT.meta.status == phase_d_complete` 임을 확인한다. spine이 락된 상태여야 한다.

---

## Step 1: 전체 SOT 읽기

SOT의 meta~spine 섹션 전체를 읽는다.

확인 항목:
- `meta.duration_min` — 총 시간
- `intake.audience` — 대상 수준, 역할, 규모
- `design.outcomes` — 학습목표 ID 목록
- `research.evidence_pack` — 활용 가능한 증거 목록
- `spine.blocks` — 처리해야 할 블록 목록

---

## Step 2: Glossary 확정

첫 슬라이드를 작성하기 전에 핵심 용어 목록을 확정한다.

- `design.outcomes`의 서술어에서 도메인 핵심 용어 추출
- 각 용어에 학습자 수준(intake.audience.level)에 맞는 정의 작성
- 이 목록이 `content.glossary`가 된다
- **이후 모든 슬라이드에서 동일 표기를 유지한다** — 용어 일관성(Hard Rule 5)의 기초

---

## Step 3: 블록별 처리 (순서 강제)

`spine.blocks`를 id 순서대로 하나씩 처리한다. **병렬화 금지.**

### 3a. opening / body / close 블록

해당 블록의 `slide_slots` 번호에 따라 슬라이드를 순서대로 작성한다.

각 슬라이드에 다음을 모두 작성한다:

**title**
- 슬라이드 1장 = 메시지 1개 원칙
- 행동/주장이 담긴 제목 (소제목이 아닌 명제)

**body**
- 불릿 ≤ 7개 (Hard Rule 3)
- 각 불릿은 완결된 짧은 문장 또는 핵심 구절
- 규칙·원칙을 제시하는 불릿은 이유(why) 1문장을 괄호나 부연으로 포함 (예: "snake_case 소문자 사용 — GA4가 대소문자를 구분하기 때문")
- 검증: 작성 직후 `len(body) <= 7` 확인. 초과 시 즉시 축소

**visuals**
- 이 슬라이드에 어울리는 시각 자료 설명
- "비교 다이어그램", "스크린샷", "표" 등 생성 지침 포함

**script** (4개 필드 모두 필수):

1. `explain_simple`
   - 강사가 읽으면 바로 전달되는 완성 문장 (2~4문장)
   - 새 용어가 처음 등장하면 그 자리에서 즉시 정의 (glossary 용어와 대조 필수)
   - 기술·전문 용어가 처음 등장하면 일상 언어로 풀어쓴 설명 1문장 포함
   - UI 메뉴명은 큰따옴표로 표기하고 메뉴 경로를 함께 기술 (예: "탐색 분석" — 왼쪽 메뉴 > 탐색 > 탐색 분석)
   - `script-template.md` 의 explain_simple 원칙 참조

2. `analogy`
   - 청중이 이해에 막힐 때 즉시 꺼낼 수 있는 비유
   - **기술 용어(개발자 언어 계열) 슬라이드는 반드시 일상 언어 비유 포함** — 개념 이해와 비유를 같은 슬라이드에 배치
   - 일상 / 직업 / 역사 중 대상 수준에 맞는 유형 선택
   - `script-template.md` 의 analogy 유형 참조

3. `fallback_phrase` (공식 필드명: `fallback_phrase`)
   - 강사가 모르는 질문을 받았을 때 graceful하게 넘기는 문장
   - `script-template.md` 의 예시 5개 중 맥락에 맞는 것 선택 또는 변형
   - 절대 "모르겠습니다" 단문으로 끝내지 않는다
   - **주의**: 설계 명세(SKILL_DESIGN.md)의 `fallback` 표기는 오래된 약어. SOT와 이 모듈의 공식 필드명은 `fallback_phrase`임

4. `transition`
   - 이 슬라이드에서 다음 슬라이드로 자연스럽게 이어지는 연결 문장
   - "그러면", "이제", "여기서" 등으로 시작하는 흐름 문장
   - 마지막 슬라이드(close 블록)의 transition은 강의 마무리 문장

**outcome_refs**
- 이 슬라이드가 기여하는 학습목표 ID 목록
- `design.outcomes`의 id 값 사용

### 3b. activity 블록

`activity_ref` 필드에 명시된 activity ID에 대해 다음 5요소를 모두 작성한다.

**goal** — 이 활동 후 학습자가 할 수 있는 것 (1문장)

**duration_min** — 버퍼 포함 실제 배정 시간
- `duration_min >= raw_min * 1.2` (Hard Rule 6)
- 검증: 작성 직후 확인. 미달 시 duration_min을 올려 조정

**raw_min** — 활동 자체 소요 예상 시간 (버퍼 전)

**materials** — 필요한 준비물 목록

**steps** — 단계별 지시사항 (시간 배분 명시)
- 각 단계: `(N분) 지시사항` 형식
- 단계 소계가 raw_min과 일치하는지 확인

**contingency** — 시간 부족 또는 돌발 상황 시 대응 방법

activity 블록에도 해당 `slide_slots`의 슬라이드 작성 포함 (활동 안내 슬라이드).

### 3c. break 블록

`slide_slots`가 비어 있으면 슬라이드 없이 통과.
휴식 안내가 필요하면 간단한 "휴식" 슬라이드 1장 작성 (script 4개 필드 필수).

---

## Step 4: Research 활용

`research.evidence_pack`의 증거를 script에 통합할 때:

- 통계(stat): `explain_simple`에 수치 인용, 출처 언급 ("[연도] [출처] 에 따르면...")
- 사례(case): `analogy` 또는 `explain_simple`의 구체적 예시로 활용
- FAQ: 해당 슬라이드의 `fallback_phrase` 또는 Q&A 대응집 소재로 활용
- 반론(counter): 관련 슬라이드의 `body`에 "주의할 점" 불릿으로 포함
- 인용(citation): `explain_simple` 마지막 문장에 권위 부여용으로 활용

**research에 없는 통계·수치를 만들어 쓰지 않는다.** 근거 없는 수치는 플레이스홀더 `[통계 필요: 주제]`로 처리하고 경고 메시지를 남긴다.

---

## Step 5: 인라인 Hard Rule 검증

각 블록 처리 완료 후 즉시 검증:

| 규칙 | 검증 시점 | 실패 시 |
|------|----------|--------|
| HR3: body ≤ 7 불릿 | 슬라이드 작성 직후 | 즉시 축소 후 재검증 |
| HR4: activity 5요소 | activity 작성 직후 | 누락 필드 즉시 보완 |
| HR6: duration ≥ raw×1.2 | activity 작성 직후 | duration_min 상향 조정 |

---

## Step 6: SOT 작성 및 완료

모든 블록 처리 완료 후:

1. `content.glossary` 확정 기록
2. `content.slides` 전체 기록
3. `content.activities` 전체 기록
4. `meta.status = phase_e_complete` 로 갱신

---

## 에러 처리

| 상황 | 처리 |
|------|------|
| spine 수정 시도 | 즉시 차단. "spine은 Phase D에서 락됨" 메시지 |
| script 4개 필드 중 하나라도 누락 또는 `[플레이스홀더]` 미완성 상태 | 해당 슬라이드 불완전 처리, Phase F 진입 차단. **플레이스홀더는 허용되지 않는다** — 모든 script 필드는 Phase E 내에서 실제 내용으로 채워야 한다. |
| research 없이 통계 인용 | 플레이스홀더 `[통계 필요: 주제]` + 경고 기록 (이 플레이스홀더만 허용) |
| body 불릿 7개 초과 | 즉시 인라인 축소 |
| activity duration 미달 | duration_min 상향 조정 |
| SOT content 작성 실패 | phase_e_error 기록 + error_message |
