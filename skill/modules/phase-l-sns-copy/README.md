---
module_id: phase-l-sns-copy
prerequisite_status: phase_k_complete
reads_sot: [meta, intake, design, promo]
writes_sot: [promo]
invokes_agents: []
parallel_execution: false
hooks: ["Hook 5 — 사용자 홍보 문구 확인"]
on_complete: phase_l_blocked
on_error: phase_l_error
on_blocked: phase_l_blocked
---

# Phase L — 채널별 SNS 홍보 문구 (갈래 β, opt-in)

완성·전달된 강의를 알리기 위해 **페이스북·인스타그램·블로그** 채널별 홍보 문구를 생성한다.
이 모듈은 **선택적 확장**이며 `intake.extensions.sns.*` 중 **선택된 채널만** 실행한다.

> **대화형 스킬 호출 금지(F6).** 페이스북·블로그 문구는 `writing-workflow` 의
> 참조파일(`writing-principles`·`hongstyle`·`tone-guide`)만 로드해 채널·톤·길이
> 파라미터로 **1패스** 생성한다. 대화형 5단계 스킬은 autopilot 과 충돌하므로 호출하지 않는다.
> 로드 규칙은 `refs/loader.md` 참조. 참조파일 부재 시 내장 폴백 템플릿(P-3)을 쓴다.

## 선행조건

- `SOT.meta.status == phase_k_complete` — Phase K(카드뉴스) 다음 단계(순차).
  인스타그램 캡션이 K 카드뉴스 이미지에 의존하므로 K 완료 후 실행한다.
- `SOT.intake.extensions.sns` 의 **하위 채널 중 하나 이상이 true**.
  세 채널 모두 false/미설정이면 갈래 β 의 L 단계를 스킵한다
  (`SOT.meta.branch_status.promo` 는 `k_complete` 유지, L 산출 없음).
- 인스타그램 **미선택**이고 페이스북/블로그만 선택된 경우에도 정상 동작한다
  (선택된 채널만 생성). 인스타그램 선택 시에는 `SOT.promo.cardnews` 가 있어야 한다.

## 입력 (reads_sot)

| 섹션 | 읽는 필드 | 용도 |
|------|----------|------|
| meta | title, event.date, event.place, event.apply_url | 일시·장소·신청처 (HR-F3 정합 기준) |
| intake | extensions.sns.{facebook,instagram,blog}, audience | 채널 게이트, 해시태그·타깃 문구 |
| design | outcomes[].statement | 강의 가치/베네핏 문구의 원천 |
| promo | cardnews.png_paths, cardnews.slides | 인스타 캡션이 참조할 카드뉴스 이미지·문구 |

## 출력 (writes_sot: promo)

```yaml
promo:
  copy:
    facebook: "..."     # 스토리텔링형 홍보 포스트 (선택 시)
    instagram: "..."    # 카드뉴스 이미지 + 캡션(300자 이내) + 해시태그 (선택 시)
    blog: "..."         # 장문 홍보 글 (소개+가치+신청) (선택 시)
  status: "l_blocked"
```

추가로 `SOT.meta.branch_status.promo` 를 `k_complete` → `l_running` → `l_blocked` 로 전이한다.
(`branch_status` 가 분기 상태의 단일 권위 소스이며, `promo.status` 는 요약/표시용이다.)
사용자 검토(Hook 5) 승인 후에만 `l_complete`(= `phase_l_complete`)로 전이한다.

## 채널별 산출

| 채널 | 출처·방식 | 산출 | 기록 필드 |
|------|----------|------|-----------|
| 페이스북 | `writing-workflow` 참조파일 로드 → **스토리텔링형** 홍보 포스트 1패스 | 문제 공감 → 강의 가치 → 신청 유도 | `promo.copy.facebook` |
| 인스타그램 | K 카드뉴스 이미지(`promo.cardnews.png_paths`) 참조 + **캡션 300자 이내** + 해시태그 | 이미지 동반 캡션 | `promo.copy.instagram` |
| 블로그 | `writing-workflow` 참조파일 로드 → **장문** 홍보 글 1패스 | 소개 + 가치(outcomes) + 신청 안내 | `promo.copy.blog` |

- **페이스북/블로그**: 톤=`hongstyle`(설명 중심·판단 드러내기), 길이 파라미터만 다르다
  (페북=스토리텔링 중간 길이, 블로그=장문). `writing-principles` 의 금지어 규칙을 적용한다.
- **인스타그램**: K 카드뉴스 이미지가 본문이고 캡션은 보조. 캡션은 **300자 이내**,
  해시태그는 강의 주제·타깃 기반 5~10개. 카드뉴스 핵심 메시지를 반복하지 않고 보강한다.

## 실행 절차 요약

상세 절차는 `prompt.md`, 참조 로드 규칙은 `refs/loader.md` 참조.

1. 게이트 확인 (`meta.status == phase_k_complete`, `intake.extensions.sns.*` 중 1+ true).
2. `branch_status.promo = "l_running"` 으로 전이.
3. `refs/loader.md` 규칙대로 `writing-workflow` 참조파일 로드(부재 시 내장 폴백 P-3).
4. 선택된 채널만 1패스 생성:
   - 페이스북 → 스토리텔링 포스트
   - 인스타그램 → `promo.cardnews` 이미지 참조 캡션(300자+해시태그)
   - 블로그 → 장문 홍보 글
5. 생성 문구를 `SOT.promo.copy.{facebook,instagram,blog}` 에 기록(선택 채널만).
6. `python3 skill/scripts/verify_truth_rules.py <sot.yml>` 로 HR-F3/F4 검증 후 기록 확정.
7. 대외 발행물이므로 `branch_status.promo = "l_blocked"` + **Hook 5**(사용자 홍보 문구 확인)으로
   중단. 사용자 승인 후 `l_complete` 전이.

## 사실 제한 (HR-F3 / HR-F4)

- 문구의 **일시·장소·신청처**는 `SOT.meta.event` 와 정합해야 한다(HR-F3).
  날짜 토큰(`YYYY-MM-DD`·`N월 N일`)이 `meta.event.date` 와 불일치하면 차단·재생성.
- **날조 사회적 증거 금지**(HR-F4): 만족도·합격률·"검증된 효과"·"합격/효과 보장"·
  "수강생 N명 돌파"·"후기 N건" 등 조작 패턴 금지. 가치 문구는 `design.outcomes` 한정.
- 기록된 `promo.copy.{facebook,instagram,blog}` 는 `verify_truth_rules.py` 의
  HR-F3/F4 스캔 대상이다(F3/F4 가 `promo.copy.values()` 전체를 검사).

## 검증

```bash
python3 scripts/validators/module_contract_check.py phase-l-sns-copy
python3 scripts/validators/md_lint.py skill/modules/phase-l-sns-copy/
```

산출물 확인:

```bash
python3 -c "
import yaml
from pathlib import Path
data = yaml.safe_load(Path('skill/modules/phase-l-sns-copy/examples/success.yml').read_text())
copy = data['promo']['copy']
assert any(copy.get(k) for k in ('facebook','instagram','blog')), '채널 문구 0개'
assert len(copy.get('instagram','')) <= 300 or '#' in copy.get('instagram',''), '인스타 캡션 규칙'
assert data['meta']['branch_status']['promo'] == 'l_blocked'
print('OK')
"
```

생성 후 진실성 검증(런타임):

```bash
python3 skill/scripts/verify_truth_rules.py output/{강의이름}/lecture-sot.yml   # exit 0 이어야 기록 확정
```

## 금지사항

- `intake.extensions.sns` 의 채널이 하나도 true 가 아닌데 실행
- **`writing-workflow` 대화형 스킬 호출**(F6 위반) — 참조파일만 로드해 1패스 생성
- 인스타그램 선택 상태에서 `promo.cardnews` 미존재인데 카드뉴스 의존 캡션 생성
- 일시·장소·신청처가 `meta.event` 와 불일치(HR-F3 위반)
- 효과 단언·수치 날조 사회적 증거(HR-F4 위반)
- `promo` 섹션 외 SOT 섹션 쓰기
- Hook 5 없이 `l_complete` 자동 전이(대외 발행물은 사람 게이트 필수)

## 에러

| 코드 | 상황 | 처리 |
|------|------|------|
| P-3 | `writing-workflow` 참조파일 부재 — 톤·원칙 로드 불가 | 내장 폴백 템플릿(`refs/loader.md`) 사용, 경고 후 1패스 생성 |
| P-4 | HR-F3 위반(일시·장소 불일치) | 해당 채널 문구 차단·재생성, `meta.event` 기준 재정렬 |
| P-5 | HR-F4 위반(날조 사회적 증거 탐지) | 해당 채널 문구 차단·재생성, `design.outcomes` 한정으로 축소 |

## 예시

- `examples/success.yml` — 페북·인스타·블로그 3채널 모두 생성된 `l_blocked` 상태 SOT 예시
  (HR-F3/F4 위반 없는 양성 문구, 인스타 캡션 300자 이내 + 해시태그)
- `examples/facebook-only.yml` — 페이스북만 선택(인스타 미선택)된 부분 생성 예시
