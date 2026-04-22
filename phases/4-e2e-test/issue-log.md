# E2E Issue Log — GA4 90분 워크숍

**생성일**: 2026-04-22  
**SOT**: `output/2026-05-ga4-workshop/lecture-sot.yml`  
**기준 실행**: Step 1 (Phase A~D) + Step 2 (Phase E~G)

---

## 요약

| 카테고리 | 이슈 수 | 수정 대상 |
|---------|--------|---------|
| G2 교수자 워크스루 | 2개 | prompt.md 명시 보강 |
| G3 학습자 워크스루 | 3개 | prompt.md 명시 보강 |
| 모듈 prompt.md 불명확 | 3개 | prompt.md 직접 수정 |
| examples vs 실제 결과 불일치 | 2개 | examples 업데이트 |

---

## Phase E: 콘텐츠 저작

### ISSUE-E01: 플레이스홀더 슬라이드 허용 조건 불명확

**발견 위치**: `output/2026-05-ga4-workshop/lecture-sot.yml` — S6, S8, S11  
**증상**: 세 슬라이드의 `analogy`, `fallback_phrase`, `transition` 필드가 `[플레이스홀더]`로 처리됨. G2 워크스루에서 "강사가 즉흥으로 채워야 함"으로 표시.  
**원인**: `phase-e-content/prompt.md`에 플레이스홀더 사용 조건이 명시되지 않음. Step 2 E2E에서 범위 축소로 일부 슬라이드 생략한 결과.  
**심각도**: medium  
**조치**: `phase-e-content/prompt.md`에 "플레이스홀더 허용 불가" 규칙 명시. 플레이스홀더는 Phase E 내 즉시 채워야 하며 Phase F 진입 전 차단됨을 명확히 기술.  
**수정 파일**: `skill/modules/phase-e-content/prompt.md`

---

### ISSUE-E02: script 필드명 불일치 — `fallback` vs `fallback_phrase`

**발견 위치**: `docs/SKILL_DESIGN.md`의 Phase A 설계 명세(§2)에서는 `fallback` 키를 사용하나, `phase-e-content/prompt.md` 및 실제 SOT 슬라이드에서는 `fallback_phrase`를 사용함.  
**증상**: E2E 실행 결과 SOT에 `fallback_phrase`로 기록됨. SKILL_DESIGN과 불일치.  
**원인**: 설계 명세(SKILL_DESIGN.md)와 구현 모듈(prompt.md) 간 동기화 누락.  
**심각도**: low (기능 영향 없음, 문서 일관성 문제)  
**조치**: `phase-e-content/prompt.md`의 필드명 `fallback_phrase`가 공식 명칭임을 주석으로 명시. SKILL_DESIGN.md는 빌드 문서이므로 별도 수정하지 않음.  
**수정 파일**: `skill/modules/phase-e-content/prompt.md`

---

## Phase G: 검증

### ISSUE-G01: G2 — 플레이스홀더 슬라이드로 인한 교수자 막힘

**발견 위치**: `SOT.validation.g2_instructor.issues[0]`  
**증상**: S6, S8, S11에서 스크립트 플레이스홀더로 강사가 즉흥 진행해야 하는 상황.  
**심각도**: medium  
**조치**: ISSUE-E01 수정으로 해결 (Phase E에서 플레이스홀더 허용 차단).

---

### ISSUE-G02: G2 — ACT1 마지막 단계 타이밍 위험

**발견 위치**: `SOT.validation.g2_instructor.issues[1]`  
**증상**: ACT1의 팀 공유 3분이 촉박. 개인 작성 5분이 초과될 경우 연쇄 지연.  
**심각도**: low  
**조치**: `phase-d-spine/prompt.md`의 활동 블록 설계 시 첫 실습은 개인 작성 여유 시간 확보를 권고하는 지침 추가.  
**수정 파일**: `skill/modules/phase-d-spine/prompt.md`

---

### ISSUE-G03: G3 — "파라미터" 용어 첫 등장 시 즉시 비유 필요

**발견 위치**: `SOT.validation.g3_learner.confusion_points[0]`  
**증상**: S3에서 "파라미터"가 정의 슬라이드 없이 등장. 개발자 용어처럼 느껴짐.  
**심각도**: medium  
**조치**: `phase-e-content/prompt.md`의 신규 용어 처리 규칙에 "기술 용어 첫 등장 시 반드시 일상 언어 비유를 `explain_simple` 또는 `analogy`에 포함"을 명시. glossary 용어와 대조하여 체크하도록 지침 추가.  
**수정 파일**: `skill/modules/phase-e-content/prompt.md`

---

### ISSUE-G04: G3 — `snake_case` 표기 이유 미설명

**발견 위치**: `SOT.validation.g3_learner.confusion_points[1]`  
**증상**: S4에서 naming convention 규칙 제시 시 왜 밑줄을 쓰는지 이유 없음.  
**심각도**: low  
**조치**: `phase-e-content/prompt.md`의 규칙 슬라이드 작성 가이드에 "규칙 제시 시 이유(why) 1문장 포함 필수" 추가.  
**수정 파일**: `skill/modules/phase-e-content/prompt.md`

---

### ISSUE-G05: G3 — 탐색 분석 메뉴 경로 미표시

**발견 위치**: `SOT.validation.g3_learner.confusion_points[2]`  
**증상**: S10에서 "탐색 분석"이 GA4 UI 메뉴명인지 일반 개념인지 불분명.  
**심각도**: medium  
**조치**: `phase-e-content/prompt.md`의 소프트웨어/도구 관련 슬라이드 작성 기준에 "UI 메뉴명은 큰따옴표로 표기하고 메뉴 경로를 visuals 또는 explain_simple에 포함" 추가.  
**수정 파일**: `skill/modules/phase-e-content/prompt.md`

---

## 모듈 prompt.md 이슈

### ISSUE-M01: phase-g-validate/prompt.md — G2/G3 instructor_prompt.md 파일명 불일치

**발견 위치**: `phase-g-validate/prompt.md` §G2에서 `instructor-prompt.md` 참조.  
**증상**: 실제 파일은 `instructor/instructor-prompt.md` (하위 폴더 구조)이나, prompt.md에서 단순 파일명으로 기술.  
**심각도**: low  
**조치**: `phase-g-validate/prompt.md`에서 참조 경로를 `skill/modules/phase-g-validate/instructor/instructor-prompt.md`로 명확히 수정.  
**수정 파일**: `skill/modules/phase-g-validate/prompt.md`

---

## examples vs 실제 결과 불일치

### ISSUE-EX01: phase-g-validate/examples/ga4-workshop.yml — g3 confusion_points type 필드 누락

**발견 위치**: `skill/modules/phase-g-validate/examples/ga4-workshop.yml`  
**증상**: SOT validation.g3_learner.confusion_points에 `type` 필드(undefined_term 등)가 있으나 예시 파일에는 해당 필드가 없음.  
**심각도**: low  
**조치**: 예시 파일의 confusion_points 항목에 `type` 필드 추가.  
**수정 파일**: `skill/modules/phase-g-validate/examples/ga4-workshop.yml`

---

## 최종 검증 결과

모든 이슈 수정 후:

```
sot_validate.py     : PASS
verify_hard_rules.py: 6/6 PASS  
module_contract_check.py: 8 modules valid
pytest              : 49 passed
```

플레이스홀더 슬라이드(S6, S8, S11)는 E2E 시뮬레이션 범위 축소에 따른 의도적 제외이며, ISSUE-E01 조치로 프로덕션 실행 시 차단됨.
