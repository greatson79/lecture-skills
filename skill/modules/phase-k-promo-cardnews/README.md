---
module_id: phase-k-promo-cardnews
prerequisite_status: phase_g_complete
reads_sot: [meta, intake, design, content]
writes_sot: [promo]
invokes_agents: []
parallel_execution: false
hooks: []
on_complete: phase_k_complete
on_error: phase_k_error
on_blocked: phase_k_blocked
---

# Phase K — 강의 홍보 카드뉴스 (갈래 β, opt-in)

G 검증을 통과한 강의 콘텐츠를 홍보하기 위한 **1080×1080 카드뉴스 5장**을 생성한다.
이 모듈은 **선택적 확장**이며 `intake.extensions.cardnews == true` 일 때만 실행된다.

> **실행 위치(PRD 모델)**: 갈래 β는 **G 검증 통과 후, H 최종 전달 전**에 실행된다(`A→B→C★→D→E→[E-gate]→F→G→(α: I→J ∥ β: K→L)→H`). H는 두 갈래(α·β) 완료를 `branch_status`로 기다리는 **최종 통합 전달**이다. F 산출물·G 검증은 이미 완료된 상태이므로 홍보물은 **검증 통과 콘텐츠 기반**으로 만든다(H 전달 이후가 아니다).

> **강의 홍보 전용 디자인**으로 신규 제작한다. 교회 설교용 `sns-cardnews` 템플릿을
> 재사용하지 않으며, 복음비트 게이트도 적용하지 않는다(콘텐츠 성격이 다름).

## 선행조건

- `SOT.meta.status == phase_g_complete` (3중 검증 통과한 콘텐츠 기반 홍보물 생성. H 최종 전달 전 분기 실행)
- `SOT.intake.extensions.cardnews == true` — `false`/미설정이면 갈래 β 전체 스킵
  (`SOT.meta.branch_status.promo = "skipped"` 기록 후 종료)
- Node.js 18+ 와 `puppeteer` 설치 필요(슬라이드 PNG 캡처). 미설치 시 에러 **P-1** 안내.

## 입력 (reads_sot)

| 섹션 | 읽는 필드 | 카드 매핑 |
|------|----------|----------|
| meta | title, event.date, event.apply_url | ①표지(강의명·일시) ⑤CTA(신청처) |
| intake | audience.role, audience.motivation, audience.pain_points | ②문제제기(타깃 고민) |
| design | outcomes[].statement | ③강의가 주는 것(베네핏으로 변환) |
| content | glossary, slides (강사·구성 요약 참고) | ④구성/강사 |

## 출력 (writes_sot: promo)

```yaml
promo:
  cardnews:
    slides_path: "output/{강의이름}/promo/slides.md"
    png_paths:
      - "output/{강의이름}/promo/slide-1.png"
      - "output/{강의이름}/promo/slide-2.png"
      - "output/{강의이름}/promo/slide-3.png"
      - "output/{강의이름}/promo/slide-4.png"
      - "output/{강의이름}/promo/slide-5.png"
    slides:                       # HR-F4 날조 스캔 대상 — 각 카드 텍스트
      - { role: cover,     text: "..." }
      - { role: problem,   text: "..." }
      - { role: benefit,   text: "..." }
      - { role: structure, text: "..." }
      - { role: cta,       text: "..." }
    status: "k_complete"
```

추가로 `SOT.meta.branch_status.promo` 를 `k_running` → `k_complete` 로 전이한다.
(`branch_status` 가 분기 상태의 단일 권위 소스이며, `cardnews.status` 는 요약/표시용이다.)

## 카드 구조 (5장, 홍보 목적)

| # | 역할(role) | 내용 | 데이터 출처 |
|---|-----------|------|------------|
| 1 | cover | 강의명 + 일시 | meta.title, meta.event.date |
| 2 | problem | 타깃이 겪는 고민 | intake.audience (role·motivation·pain_points) |
| 3 | benefit | 강의가 주는 것 | design.outcomes → 베네핏 문구로 변환 |
| 4 | structure | 구성/강사 | content.slides 요약, meta |
| 5 | cta | 신청 CTA | meta.event.apply_url, meta.event.date |

## 실행 절차 요약

상세 절차는 `prompt.md` 참조.

1. 게이트 확인 (`extensions.cardnews`) → false 면 skip.
2. SOT 에서 카드별 데이터 추출, 베네핏 문구 변환(아래 *사실 제한* 준수).
3. `slides.md`(카드별 텍스트 마크다운) + `slide-preview.html`(템플릿에 데이터 주입) 생성.
4. `node capture.js <preview.html> <out_dir>` 로 slide-1~5.png 캡처(1080×1080).
   - puppeteer 미설치 시 에러 **P-1**: graceful 안내 후 PNG 없이 `slides`/`slides_path` 만 기록, `blocked`.
5. `SOT.promo.cardnews` 기록(`slides[]` 포함), `branch_status.promo = k_complete`.

## 디자인 방향 (anti-template, F7)

- **강의 홍보 전용 디자인 토큰**(색·타이포·여백)을 `template/cardnews.html` CSS 변수로 정의.
- **명확한 위계**: 강의명을 가장 큰 대비로 — `--text-title` clamp 으로 압도적 스케일.
- **신청 CTA 강조**: CTA 카드는 별도 강조색(`--color-cta`)·버튼형 pill 로 시선 집중.
- 진부한 균일 카드 그리드 회피 — 카드마다 역할별 레이아웃 변주(표지/문제/베네핏/구성/CTA).
- 컴포지터 친화 속성(transform/opacity)만 모션에 사용. 교회 `sns-cardnews` 미참조.

## 사실 제한 (HR-F4 / HR-F3)

- 베네핏 문구는 **`design.outcomes` 와 검증된 리서치 한정**. 효과 단언·수치 날조 금지.
- 금지 예: "수강생 98% 만족", "검증된 효과", "합격 보장", "수강생 100명 돌파".
- 일시 문구는 `meta.event.date` 와 정합해야 한다(HR-F3).
- 기록된 `promo.cardnews.slides[].text` 는 검증 단계에서 HR-F4 날조 패턴 스캔을 받는다.

## 검증

```bash
python3 scripts/validators/module_contract_check.py phase-k-promo-cardnews
python3 scripts/validators/md_lint.py skill/modules/phase-k-promo-cardnews/
node -c skill/modules/phase-k-promo-cardnews/capture.js   # 문법 확인
```

산출물 확인:

```bash
python3 -c "
import yaml
from pathlib import Path
data = yaml.safe_load(Path('skill/modules/phase-k-promo-cardnews/examples/success.yml').read_text())
cn = data['promo']['cardnews']
assert len(cn['slides']) == 5, '카드 5장 아님'
assert data['meta']['branch_status']['promo'] == 'k_complete'
print('OK')
"
```

## 금지사항

- `intake.extensions.cardnews != true` 인데 실행
- 교회 `sns-cardnews` 템플릿 참조·복음비트 게이트 적용
- 효과 단언·수치 날조 베네핏(HR-F4 위반)
- `meta.event.date` 와 불일치하는 일시(HR-F3 위반)
- `promo` 섹션 외 SOT 섹션 쓰기

## 에러

| 코드 | 상황 | 처리 |
|------|------|------|
| P-1 | puppeteer 미설치 — PNG 캡처 불가 | graceful 안내, PNG 없이 텍스트만 기록 후 `blocked` |

## 예시

- `examples/success.yml` — 카드 5장 `slides[]` + `png_paths` 기록된 `k_complete` 상태 SOT 예시
