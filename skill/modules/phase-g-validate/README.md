---
module_id: phase-g-validate
prerequisite_status: phase_f_complete
reads_sot: [meta, intake, design, spine, content, artifacts, validation]
writes_sot: [validation]
invokes_agents: [instructor-walkthrough, learner-walkthrough]
parallel_execution: false
hooks: [hook_4_validation_confirm]
on_complete: phase_g_complete
on_error: phase_g_error
on_blocked: phase_g_blocked
---

# phase-g-validate — 3중 검증 오케스트레이션

7종 산출물을 기계 검증(G1) → 교수자 워크스루(G2) → 학습자 워크스루(G3) 순서로 검증하고 결과를 SOT.validation에 저장한다.

## 입력 (reads_sot)

| 섹션 | 읽는 필드 |
|------|----------|
| meta | status, title, duration_min |
| intake | audience, duration |
| design | outcomes, assessments |
| spine | total_min, blocks |
| content | slides, activities, glossary |
| artifacts | instructor_docx, cuesheet_docx, slides_pptx, handout_docx, worksheet_docx |
| validation | (기존 결과 확인용) |

## 출력 (writes_sot: validation)

```yaml
validation:
  hard_rules:
    - rule_id: 1
      name: time_sum
      status: pass        # pass | fail | skip
      detail: "90 min (target 90 ± 5)"
  g2_instructor:
    issues:
      - location: "교안 p.8"
        type: stumbling_point
        description: "전환 문장 없음"
        severity: medium  # low | medium | high
  g3_learner:
    persona: "마케팅 3년차, GA4 미경험"
    confusion_points:
      - location: "슬라이드 12"
        description: "'dimension' 정의 없이 등장"
        severity: high
```

## 실행 절차

G1 → (G2 || G3) 순서. G1 실패 시 인라인 수정 후 재검증, 최대 3회.

상세는 `prompt.md` 참조. Hard Rule 상세는 `hard-rules.md` 참조.

## 검증

- `scripts/validators/module_contract_check.py phase-g-validate`
- `scripts/validators/verify_hard_rules.py <sot_path>` — 런타임 검증 도구

## 금지사항

- G2/G3 에이전트에게 SOT 파일 또는 설계 노트 전달 금지 (저자 시점 탈피 원칙)
- G1 실패 무시 후 G2/G3 진행 금지
- Hard Rule 실패를 3회 재시도 없이 error 처리 금지

## 예시

`examples/ga4-workshop.yml` — validation 섹션 완성 예시
