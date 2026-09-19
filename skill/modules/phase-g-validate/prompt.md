# Phase G 실행 절차

## 전제 조건

`SOT.meta.status == phase_f_complete` 확인. 불일치 시 중단.

---

## G1: Hard Rules 기계 검증

```bash
python3 skill/scripts/verify_hard_rules.py <output/{강의이름}/lecture-sot.yml>
```

출력 결과를 파싱하여 `SOT.validation.hard_rules` 배열에 저장:

```yaml
hard_rules:
  - rule_id: 1
    name: time_sum
    status: pass
    detail: "90 min (target 90 ± 5)"
```

### 실패 Rule 처리

1. `hard-rules.md`의 해당 Rule 조치 절차 실행
2. SOT 업데이트
3. `verify_hard_rules.py` 재실행
4. 동일 Rule 3회 연속 실패 → `phase_g_error` + `error_message` 기록 후 중단

모든 Rule pass 또는 skip 상태여야 G2/G3 진행 가능.

---

## G2: 교수자 워크스루 (서브에이전트)

### 전달 자료 (이것만 전달, 반드시 준수)

docx/pptx는 바이너리 파일이므로 직접 전달 불가. **SOT에서 해당 섹션을 텍스트로 구성하여 전달**:

- `SOT.content.slides` 전체 (title, body, script 포함)
- `SOT.spine.blocks` (타임라인 흐름 확인용)
- `SOT.content.activities` (활동 세부사항)

전달 시 다음 형식으로 정리하여 에이전트에게 제공:
```
[교안 내용]
슬라이드 S1 — {title}
스크립트: {script.explain_simple}
...

[큐시트 타임라인]
B1 (0~5분, opening): {checkpoint}
...
```

### 절대 전달 금지

- SOT 파일 원본 또는 YAML 전체
- `docs/` 하위 문서
- Phase A~F의 설계 노트, 리서치 결과 (design, research 섹션)
- 이 대화(Orchestrator)의 컨텍스트

### 에이전트 브리핑

`skill/modules/phase-g-validate/instructor/instructor-prompt.md` 참조.

### 결과 수신

```yaml
g2_instructor:
  issues:
    - location: "교안 p.N, 슬라이드 N번, 큐시트 N분 지점 중 택"
      type: stumbling_point | unclear_transition | missing_fallback | time_mismatch | other
      description: "구체적 문제 설명"
      severity: low | medium | high
```

이슈 없으면 `issues: []`.

---

## G3: 학습자 워크스루 (서브에이전트, G2와 병렬)

### 페르소나 결정

`skill/modules/phase-g-validate/learner/persona-design.md` 절차에 따라 SOT.intake에서 동적 유도.
인테이크 정보 부족 시 기본값: "해당 도메인 비경험 실무자 (경력 3년차)"

### 전달 자료 (이것만 전달, 반드시 준수)

docx/pptx는 바이너리 파일이므로 직접 전달 불가. **SOT에서 해당 섹션을 텍스트로 구성하여 전달**:

- `SOT.content.slides` — 슬라이드 title, body만 (script 제외 — 강의자 전용)
- `SOT.content.glossary` — 용어집
- `SOT.content.activities` — 활동 목표, 단계, materials
- 결정된 페르소나 프로필 문자열

### 절대 전달 금지

- 교안 script (explain_simple, analogy, fallback_phrase, transition)
- 큐시트, Q&A 대응집, 강의자 준비 가이드
- SOT YAML 원본, design 섹션, research 섹션
- 설계 의도, 학습목표 원문, 교수 전략 노트

### 에이전트 브리핑

`skill/modules/phase-g-validate/learner/learner-prompt.md` 참조.

### 결과 수신

```yaml
g3_learner:
  persona: "마케팅 3년차, GA4 미경험 실무자"
  confusion_points:
    - location: "슬라이드 N번 | 핸드아웃 p.N | 워크시트 활동 N"
      type: undefined_term | unclear_instruction | missing_context | overloaded_slide | other
      description: "구체적 혼란 지점 설명"
      severity: low | medium | high
```

혼란 지점 없으면 `confusion_points: []`.

---

## G2 / G3 병렬 실행 방법

두 에이전트를 동시에 소환한다. 먼저 완료된 에이전트 결과를 SOT.validation에 저장하고, 나머지 에이전트 완료를 대기한다.

타임아웃(2분): 1회 재소환. 재소환 후 타임아웃 시 해당 필드 빈 결과로 기록 후 계속 진행.

---

## G2/G3 결과 통합

두 결과 모두 수신 후 `SOT.validation`에 저장:

```yaml
validation:
  hard_rules: [...]        # G1 결과
  g2_instructor:
    issues: [...]
  g3_learner:
    persona: "..."
    confusion_points: [...]
```

---

## 완료 처리

1. `SOT.meta.status = phase_g_complete`
2. `SOT.meta.status = phase_g_blocked` (Hook 4 트리거)
3. `blocked_reason`: "검증 결과 사용자 확인 필요. SOT.validation 검토 후 phase_h_ready로 변경하면 Phase H 진행."
4. 사용자에게 요약 보고:
   - Hard Rules: N/6 통과
   - G2 이슈: N개 (high: N, medium: N, low: N)
   - G3 혼란 지점: N개 (high: N, medium: N, low: N)
   - 주요 이슈 top 3 나열
