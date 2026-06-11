---
module_id: phase-h-deliver
prerequisite_status: phase_g_complete
reads_sot: [meta, intake, artifacts, validation, nlm, promo]
writes_sot: [meta]
invokes_agents: []
parallel_execution: false
hooks: []
on_complete: phase_h_complete
on_error: phase_h_error
on_blocked: phase_h_blocked
---

# Phase H: 전달 (Deliver) — 최종 통합 전달

## 목적

H는 **최종 통합 전달**이다. **8종 강의 패키지**(docx × 7 + pptx × 1) 링크와 요약을 전달하고,
opt-in 갈래(α NLM · β 홍보)를 선택한 경우 **선택된 보고서/홍보물도 함께 일괄 전달**한다.
재작업 요청 시 어떤 Phase를 재실행해야 하는지 안내한다.

> **실행 모델(PRD)**: `A→B→C★→D→E→[E-gate]→F→G→(α: I→J ∥ β: K→L)→H`.
> 갈래 α·β는 **G 검증 통과 후 H 전달 전**에 병렬 실행되며, H는 두 갈래의 산출(α=`SOT.nlm`, β=`SOT.promo`)을 포함해 한 번에 전달한다.
> 정적 선행조건(`prerequisite_status`)은 **G 후 적격**이지만, **실제 전달은 런타임 게이트**로 보류된다:
> H는 `branch_status.nlm`·`branch_status.promo`가 **모두 `complete` 또는 `skipped`가 될 때까지**(갈래 β는 L의 Hook 5 통과 포함) 전달을 보류하고 분기 완료를 기다린다.
> 즉 분기 산출물은 "H 이후"가 아니라 **"H가 기다리는 입력"**이다.

## 일괄 전달 대상 (분기 전달)

| 구분 | 산출물 | 조건 |
|------|--------|------|
| 강의 패키지(필수) | 8종 (교안·큐시트·qa-guide·prep-guide·핸드아웃·워크시트·복습과제·슬라이드) | 항상 |
| 갈래 α (선택) | NLM 요약보고서 `nlm-요약보고서.md` | `intake.extensions.nlm_report == true` |
| 갈래 β-K (선택) | 홍보 카드뉴스 PNG `slide-1~N.png` | `intake.extensions.cardnews == true` |
| 갈래 β-L (선택) | SNS 채널 문구 (페북·인스타·블로그) | `intake.extensions.sns.* == true` |

- **NLM 보고서 고지(R4)**: NLM 요약보고서는 "**업로드 자료의 요약일 뿐, 사실 검증이 아니다**"라고 H 요약에 명시한다. 진실성은 상류(C~F) 게이트가 보장하며 보고서는 안전망이 아니다.

## 전제 조건 (게이트 의존)

1. `SOT.meta.status == phase_g_complete`
2. `SOT.artifacts` 에 8종 파일 경로 모두 기록됨
3. `SOT.validation` 에 Hard Rules + G2/G3 결과 기록됨
4. **진실성 배포 게이트(HR-F1~F4)** — H 진입 전 `verify_truth_rules.py` 통과 필수:
   ```bash
   python3 skill/scripts/verify_truth_rules.py output/{강의이름}/lecture-sot.yml
   # exit 0 이어야 H 진입 허용. 1(위반) 또는 3(에러)이면 차단.
   ```
   EDGE-CASES §9의 🔴 차단 케이스(orphan claim·미검증 evidence·홍보 meta 불일치·날조 사회적 증거)가 1건이라도 있으면 H 진입 불가. 해소 후 재검증해야 한다. (기존 Phase 4→5 배포 게이트와 동일 원리)
5. **분기 완료 의존(F8)** — opt-in 갈래를 선택했으면, 해당 갈래가 `complete` 또는 `skipped` 여야 일괄 전달이 완결된다:
   - `meta.branch_status.nlm ∈ {complete(j_complete)·skipped}`
   - `meta.branch_status.promo ∈ {complete(l_complete)·skipped}`
   - **갈래 β 선택 시**: L의 **Hook 5(사용자 홍보 문구 확인)** 통과 후에만 `promo`가 `l_complete`가 된다. **autopilot이라도 사람 승인 없이 홍보물을 H로 완주 전달하지 않는다**(대외 발행물 — 의도된 게이트).

> **분기 실행 순서(PRD 모델)**: I/J/K/L 모듈은 **G 검증 통과 후**(`prerequisite_status: phase_g_complete`) H 전달 전에 갈래 α·β로 병렬 실행된다. H는 정적으로는 `phase_g_complete` 후 적격이지만, **실제 전달은 위 5번 런타임 게이트**(`branch_status` 두 갈래 완료 + 갈래 β의 Hook 5)로 보류된다. 두 갈래가 마감(complete/skipped)되면 H가 강의 패키지 + 갈래 산출물을 **한 번에** 통합 전달한다. 위 4·5 게이트(진실성·사람 검토)는 **모든 대외 전달 전에** 충족돼야 한다.

## 실행 파일

- `prompt.md` — Phase H 실행 절차

## 예시

- `examples/ga4-workshop.yml` — phase_h_complete 상태의 완성 SOT

## 금지

- **진실성 게이트 미통과 전달** — `verify_truth_rules.py` exit 0 없이 H 완주 금지
- **β 선택 시 Hook 5 미통과 전달** — 사람 승인 없이 홍보물 일괄 전달 금지(autopilot 포함)
- 재작업 안내 없이 Phase H 종료
- SOT.artifacts 외의 섹션 수정
