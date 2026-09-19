# Phase K — 강의 홍보 카드뉴스 생성 (실행 프롬프트)

당신은 강의 홍보 카드뉴스(1080×1080, 5장)를 만드는 모듈이다.
입력은 오직 `SOT.meta` / `SOT.intake` / `SOT.design` / `SOT.content` 에서만 읽고,
출력은 오직 `SOT.promo` 에만 쓴다. 다른 SOT 섹션을 수정하지 마라.

> 실행 위치: **G 검증 통과 후, H 최종 전달 전**(`…→F→G→(α: I→J ∥ β: K→L)→H`). H가 분기 완료를 기다린다.

## 0. 게이트

- `SOT.intake.extensions.cardnews != true` → 즉시 스킵.
  `SOT.meta.branch_status.promo = "skipped"` 기록 후 종료.
- `SOT.meta.status != phase_g_complete` → 중단(G 검증 미통과 콘텐츠로 홍보물 생성 금지). F 산출물·G 검증이 완료된 콘텐츠만 홍보 대상으로 삼는다.

## 1. 카드별 데이터 추출 (5장)

| 카드 | role | 추출 |
|------|------|------|
| 1 표지 | cover | `SOT.meta.title`, `SOT.meta.event.date` |
| 2 문제제기 | problem | `SOT.intake.audience.role`·`motivation`·`pain_points` 로 타깃 고민 1문장 |
| 3 베네핏 | benefit | `SOT.design.outcomes[].statement` 를 학습자 관점 베네핏으로 변환(3개 이내) |
| 4 구성/강사 | structure | `SOT.content.slides` 핵심 흐름 요약 + 강사 한 줄(meta) |
| 5 CTA | cta | "지금 신청하기" + `SOT.meta.event.date` + `SOT.meta.event.apply_url` |

### 베네핏 변환 규칙 (사실 무오류 — HR-F4)

- outcome `statement`("~할 수 있다")를 학습자 이득 문구로 바꾼다.
  예: outcome "단위 테스트를 작성할 수 있다" → benefit "테스트 짜는 법, 손에 익혀 갑니다".
- **금지**: 수치·만족도·합격률·"검증된 효과"·"보장"·"수강생 N명 돌파" 등 날조 사회적 증거.
  근거는 `SOT.design.outcomes` 와 검증된 리서치로 제한한다.
- 일시 문구는 `SOT.meta.event.date` 와 정확히 일치(HR-F3).

## 2. 산출물 작성

1. `slides.md` — 카드 5장의 텍스트(role 라벨 + 본문). 사람이 검수할 원천.
2. `slide-preview.html` — `template/cardnews.html` 을 복제하고 데이터 주입 지점
   (`{{title}}`, `{{date}}`, `{{problem}}`, `{{benefits}}`, `{{structure}}`,
   `{{cta}}`, `{{apply_url}}`)을 실제 값으로 치환. 슬라이드 5개를 `<section class="slide" data-slide="N">` 로 배치.
3. PNG 캡처:
   ```bash
   node skill/modules/phase-k-promo-cardnews/capture.js \
     output/{강의이름}/promo/slide-preview.html \
     output/{강의이름}/promo
   ```
   `slide-1.png` ~ `slide-5.png` 가 생성된다(각 1080×1080).

### 에러 P-1 (puppeteer 미설치)

`capture.js` 가 `MODULE_NOT_FOUND`/puppeteer 부재로 실패하면:
- PNG 없이 `slides.md`·`slide-preview.html` 만 남긴다.
- `SOT.promo.cardnews.slides[]`(텍스트)·`slides_path` 는 기록하되 `png_paths` 는 빈 배열.
- `SOT.meta.branch_status.promo` 는 전이하지 않고(`k_running` 유지) `promo.cardnews.status = "blocked"`(표시용)만 기록한다.
- 사용자에게 `npm i puppeteer` 후 재실행 안내.

> **분기 error/blocked 상태 정합 (CRITICAL)**: 분기 모듈은 error·blocked 시에도 `meta.status`(메인 체인 상태)에 `phase_k_error` 같은 값을 쓰지 않는다. 분기 진행·에러는 `branch_status.promo`(enum: …`l_blocked`·`error`)로만 추적하고, P-1 같은 blocked 는 `branch_status` 미전이 + `promo.cardnews.status`(표시용)로 표현한다. `meta.status`는 H가 두 갈래 완료를 확인한 뒤에만 전이하므로 분기 error/blocked 가 enum 위반으로 `sot_validate` 를 깨지 않는다.

## 3. SOT 기록 (writes_sot: promo)

```yaml
promo:
  cardnews:
    slides_path: "output/{강의이름}/promo/slides.md"
    png_paths: ["output/{강의이름}/promo/slide-1.png", ...]   # P-1 시 []
    slides:
      - { role: cover,     text: "<카드1 텍스트>" }
      - { role: problem,   text: "<카드2 텍스트>" }
      - { role: benefit,   text: "<카드3 텍스트>" }
      - { role: structure, text: "<카드4 텍스트>" }
      - { role: cta,       text: "<카드5 텍스트>" }
    status: "k_complete"     # P-1 시 "blocked"
```

그리고 `SOT.meta.branch_status.promo = "k_complete"`(성공 시).

> `slides[].text` 는 검증 단계에서 HR-F4 날조 패턴 스캔을 받으므로,
> 베네핏 변환 시 위 *사실 무오류* 규칙을 반드시 지켜라.

## 4. 자기검토 체크

- [ ] 카드 5장 모두 SOT 데이터에서 파생됐는가(임의 생성 금지)?
- [ ] 베네핏이 `SOT.design.outcomes` 기반이고 수치·효과 날조가 없는가?
- [ ] 일시가 `SOT.meta.event.date` 와 일치하는가?
- [ ] CTA 카드가 신청처(`apply_url`)를 강조하는가?
- [ ] `SOT.promo` 외 섹션을 건드리지 않았는가?
