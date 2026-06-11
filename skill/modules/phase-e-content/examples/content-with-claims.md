# 예시: Phase E E-gate — content.factual_claims 시연

이 예시는 Phase E 종료 시 **E-gate**가 어떻게 작동하는지 보여준다.
초점은 `content.factual_claims`이며, **출처 필요 사실주장만** 추출하고
각 주장을 `research.evidence`의 **검증된(verified) 항목**에 역참조하는 흐름을 시연한다.

> 슬라이드/활동 전체 작성 예시는 `ga4-workshop.yml`을 참조. 여기서는 E-gate 부분만 다룬다.

---

## 1. 전제: research.evidence (팩트체크 감사 추적)

`research.evidence`는 `research.evidence_pack`(콘텐츠 소스, E-ID)과 **다른 섹션**이다.
HR-F1/F2가 이 섹션의 `verified`·`source_url`을 검사하며, factual_claims는 여기로 역참조한다.

```yaml
research:
  evidence:
    - id: ev-1
      axis: statistics
      claim: "B2B 마케팅팀의 63%가 GA4 이벤트 naming convention 문제를 보고했다"
      source_url: "https://www.gartner.com/en/marketing/research/ga4-adoption-2025"
      source_quote: "63% of B2B marketing teams reported naming convention issues..."
      reliability: high
      verified: true            # ← 검증 통과
    - id: ev-2
      axis: citations
      claim: "이벤트 기반 분석은 사용자 여정의 미시적 행동을 포착한다 (Kaushik 2024)"
      source_url: "https://www.kaushik.net/avinash/event-driven-analytics/"
      reliability: high
      verified: true            # ← 검증 통과
    - id: ev-3
      axis: statistics
      claim: "맞춤 이벤트 도입 후 전환 추적 정확도 40% 향상"
      source_url: "https://blog.google/products/marketingplatform/analytics/"
      reliability: medium
      verified: false           # ← 미검증 (이 evidence를 가리키는 claim은 orphan)
```

---

## 2. content (스크립트 발췌)

E-gate가 분석할 슬라이드 스크립트 발췌. **굵게** 표시한 문장이 분류 대상 후보다.

- 슬라이드 S5 `explain_simple`:
  > 이벤트 이름은 snake_case 방식으로 짓습니다. **Gartner 2025 조사에서 B2B 마케팅팀의 63%가
  > naming convention 문제로 데이터 품질 저하를 경험했습니다.** 처음부터 규칙을 잡으면 비용을 피할 수 있습니다.
- 슬라이드 S9 `explain_simple`:
  > **Kaushik(2024)이 강조하듯, 이벤트 기반 분석의 강점은 사용자 여정의 미시적 행동을 포착하는 것입니다.**
  > 이벤트를 설계했으면 그 데이터가 어디서 나타나는지 알아야 합니다.

---

## 3. 분류 (분리된 분류 에이전트 — classify_claims 계약)

분류기는 **출처 필요 사실주장만** 골라낸다. 아래 표가 분류 결과다.

| 문장 | 분류 | 이유 |
|------|------|------|
| "B2B 마케팅팀의 63%가 naming convention 문제를 경험했습니다" | **포함 → FC1** | 통계·고유수치 (검증 필요) |
| "Kaushik(2024)이 강조하듯 … 미시적 행동을 포착한다" | **포함 → FC2** | 명시적 인용 (검증 필요) |
| "이벤트 이름은 snake_case 방식으로 짓습니다" | 제외 | 교육적 서술/규칙 (출처 불요) |
| "처음 10분 투자가 나중 10시간을 아낍니다" | 제외 | 비유·강사 수사 (사실 단언 아님) |
| "택배에 비유하면 이벤트는 상자 자체입니다" | 제외 | 비유 (화이트리스트) |
| "이벤트는 사용자 행동의 기본 단위입니다" | 제외 | 용어 정의 (일반상식·정의) |

> **과차단 방지**: 일상 상식·비유·정의·강사 추론은 `factual_claims`에 넣지 않는다.
> 모든 문장이 아니라 **검증 가능한 사실 단언만** 대상이다.

분류 결과 형식은 `validate_classification`으로 검증한다 (각 항목 `{id, text, requires_source}` 필수).

---

## 4. content.factual_claims (E-gate 산출 + evidence_id 역참조)

```yaml
content:
  # ... glossary / slides / activities 는 ga4-workshop.yml 참조 ...
  factual_claims:
    - id: FC1
      text: "B2B 마케팅팀의 63%가 GA4 이벤트 naming convention 문제로 데이터 품질 저하를 경험했다"
      evidence_id: ev-1        # ← verified:true evidence 역참조 (PASS)
    - id: FC2
      text: "이벤트 기반 분석의 강점은 사용자 여정의 미시적 행동을 포착하는 것이다 (Kaushik 2024)"
      evidence_id: ev-2        # ← verified:true evidence 역참조 (PASS)
```

두 주장 모두 `verified: true` evidence(ev-1, ev-2)에 역참조되므로 orphan이 아니다.

### orphan이 되는 경우 (대조 — 재작업 트리거)

만약 "전환 추적 정확도 40% 향상" 같은 주장을 넣고 `evidence_id: ev-3`을 부여했다면,
ev-3은 `verified: false`이므로 **orphan**으로 잡힌다 (미검증 evidence 참조).
`evidence_id: null`로 둔 주장도 orphan이다. 이 경우 해당 슬롯을 재작업하고,
3회 실패 시 그 주장을 제거하거나 "미확인" 프레이밍으로만 남긴다(하중 주장 금지).

---

## 5. HR-F2 검사

```bash
python3 skill/scripts/verify_truth_rules.py output/{강의이름}/lecture-sot.yml
```

기대 출력:

```text
=== Truth Rules Verification (HR-F1~F4) ===
[PASS] HR-F2 orphan_claims: no orphans
...
RESULT: N passed, 0 failed, M skipped
```

exit 0 → Step 7(완료)로 진행. orphan 발견(exit 1) 시 4의 재작업 절차를 반복한다.
