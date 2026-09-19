# 예시 — fact-checker 검증 결과 (verified-evidence)

GA4 마케팅팀 워크숍 리서치에서 수집된 claim들을 **분리된 fact-checker 서브에이전트**가 원문 실독으로 검증한 결과 예시다.

- `verified: true` 항목(아래 ev-101, ev-102)만 `SOT.research.evidence`에 기록된다.
- `verified: false` (UNVERIFIED) 항목(ev-103)은 SOT에 기록하지 않고 경고 로그로만 남긴다.
- 모든 `axis` 값은 8개 enum(`statistics, cases, faq, counterarguments, citations, trends, expert_opinions, visuals`) 중 하나다.

## SOT에 기록되는 evidence (verified=true)

```yaml
research:
  evidence:
    # 1) 통계 — 원문 수치 정확 일치 + 고신뢰 도메인
    - id: "ev-101"
      axis: "statistics"
      claim: "2025년 기준 GA4로 완전 전환한 기업이 전체의 91%에 달한다"
      source_url: "https://www.example-analytics-report.org/2025/ga4-adoption"
      source_quote: "As of Q1 2025, 91% of surveyed enterprises had fully migrated to GA4."
      reliability: "high"
      verified: true
      verification_note: "WebFetch로 원문 확인. 본문 표 2에 '91%' 명시, 기준 시점 'Q1 2025' 일치. 정부·표준기관 수준 리서치펌 → high."

    # 2) 전문가 의견 — 실명·소속·날짜 확인됨
    - id: "ev-102"
      axis: "expert_opinions"
      claim: "GA4의 이벤트 기반 모델은 세션 중심 사고에서 벗어나야 효과를 본다 (Google Analytics 자문위원 ○○○, 2024-11)"
      source_url: "https://www.example-blog.com/posts/ga4-event-model"
      source_quote: "\"Teams that keep thinking in sessions never unlock GA4's value — the event model demands a different mental model,\" said ○○○, Google Analytics advisory board."
      reliability: "medium"
      verified: true
      verification_note: "WebFetch로 기고문 확인. 발언자 실명·소속 'advisory board' 명시, 게시일 2024-11 확인. 공식 기업 블로그 → medium."
```

## SOT에 기록되지 않는 항목 (verified=false, UNVERIFIED)

```yaml
# 경고 로그로만 남고 research.evidence에는 기록되지 않음
  - id: "ev-103"
    axis: "trends"
    claim: "2025년 들어 GA4 관련 채용 공고가 전년 대비 3배 늘었다"
    source_url: "https://www.example-jobtrends.net/ga4"
    verified: false
    verification_note: "WebFetch로 페이지 열었으나 '3배' 수치를 뒷받침하는 원문 인용을 찾지 못함. 게시 날짜도 불명확하여 시의성 위장 위험. 보수적으로 UNVERIFIED 처리. 1차 자료(채용 플랫폼 공식 리포트)로 대체 탐색 권고."
```
