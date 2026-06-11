# 확장 옵션 수집 예시 — `intake.extensions`

Phase A 3.5단계(확장 옵션 수집)에서 `AskUserQuestion` 복수선택 결과를 `SOT.intake.extensions`에 기록하는 3가지 대표 경우.

핵심 안전 규칙:

- 선택된 항목만 `true`, **선택되지 않은 항목은 반드시 `false`**.
- 전부 미선택이면 5개 필드 모두 `false`.
- AI가 임의로 `true`를 설정하지 않는다(사용자 명시 선택만 반영).

---

## 경우 1 — 옵션 전부 ON

사용자가 NLM 요약보고서·홍보 카드뉴스·SNS 3채널(페이스북·인스타그램·블로그)을 모두 선택한 경우.

```yaml
intake:
  # ... audience / duration / format / constraints / deliverables 생략 ...
  extensions:
    nlm_report: true
    cardnews: true
    sns:
      facebook: true
      instagram: true
      blog: true
```

---

## 경우 2 — 일부 ON (인스타↔카드뉴스 의존 규칙 적용)

사용자가 **인스타그램만** 선택하고 카드뉴스를 선택하지 않은 상태.
인스타 캡션은 카드뉴스 이미지에 의존하므로 "카드뉴스도 함께 만들까요?"를 안내했고, 사용자가 **동의**하여 `cardnews: true`로 함께 설정한 결과.

```yaml
intake:
  # ... audience / duration / format / constraints / deliverables 생략 ...
  extensions:
    nlm_report: false
    cardnews: true        # 인스타 의존 안내에 사용자가 동의하여 자동 포함
    sns:
      facebook: false
      instagram: true
      blog: false
```

> 만약 사용자가 카드뉴스 포함을 **거부**했다면 `cardnews: false`를 유지하고, 인스타그램은 이미지 없는 텍스트 캡션만 작성한다(Phase L에서 이 상태를 그대로 따름).

---

## 경우 3 — 전부 OFF (아무것도 선택 안 함)

사용자가 확장 옵션을 아무것도 선택하지 않은 경우. 5개 필드 모두 `false`로 안전 기본값 기록.

```yaml
intake:
  # ... audience / duration / format / constraints / deliverables 생략 ...
  extensions:
    nlm_report: false
    cardnews: false
    sns:
      facebook: false
      instagram: false
      blog: false
```
