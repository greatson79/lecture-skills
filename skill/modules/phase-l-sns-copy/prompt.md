# Phase L — 채널별 SNS 홍보 문구 생성 (실행 프롬프트)

당신은 강의 홍보 SNS 문구(페이스북·인스타그램·블로그)를 만드는 모듈이다.
입력은 오직 `SOT.meta` / `SOT.design` / `SOT.promo` 에서만 읽고,
출력은 오직 `SOT.promo` 에만 쓴다. 다른 SOT 섹션을 수정하지 마라.

> **F6 — 대화형 스킬 호출 금지.** `writing-workflow` 는 대화형 5단계 스킬이라
> autopilot 과 충돌한다. 그 스킬을 실행(소환)하지 말고, **참조파일만 로드**해
> 채널·톤·길이 파라미터로 1패스 생성한다. 로드 규칙은 `refs/loader.md` 참조.

## 0. 게이트

- `SOT.meta.status != phase_k_complete` → 중단(카드뉴스 다음 단계, 순차).
- `SOT.intake.extensions.sns` 의 `facebook`·`instagram`·`blog` 가 **모두 false/미설정**
  → L 단계 스킵. `branch_status.promo` 는 `k_complete` 유지, 산출 없이 종료.
- 인스타그램이 true 인데 `SOT.promo.cardnews` 가 없으면 → 인스타 채널만 보류,
  나머지 선택 채널은 정상 진행(부분 생성).

게이트 통과 후 `SOT.meta.branch_status.promo = "l_running"` 으로 전이한다.

## 1. 참조파일 로드 (refs/loader.md)

`refs/loader.md` 의 경로 규칙대로 아래 파일을 로드한다(페이스북·블로그 생성에 사용).

- `writing-principles.md` — 금지어 규칙·문체 기준
- `hongstyle.md` — 어조·1인칭 진입·판단 중심 서술
- `tone-guide.md` — 칼럼형/문서형 톤, 도입부 작성법

경로 부재 시 **에러 P-3**: `refs/loader.md` 의 내장 폴백 템플릿을 사용하고 경고를 남긴다.
어느 경우든 **대화형 스킬은 호출하지 않는다.**

## 2. 채널별 1패스 생성 (선택된 채널만)

### 페이스북 → `promo.copy.facebook`

- **스토리텔링형** 홍보 포스트. 톤=`hongstyle`(1인칭 장면 진입 → 문제 재정의 → 강의 가치 → 신청).
- 길이 파라미터: 중간(3~5문단). `writing-principles` 금지어 규칙 적용(과장 형용사·모호 부사 금지).
- 가치 문구는 `SOT.design.outcomes[].statement` 를 학습자 이득으로 변환. 수치 날조 금지.
- 끝에 일시(`meta.event.date`)·장소(`meta.event.place`)·신청처(`meta.event.apply_url`) 명시.

### 인스타그램 → `promo.copy.instagram`

- **K 카드뉴스 이미지가 본문**(`SOT.promo.cardnews.png_paths`)이고 이 필드는 **캡션**이다.
- 캡션 **300자 이내**(공백 포함). 카드뉴스 핵심 메시지를 반복하지 말고 한 줄 보강 + CTA.
- 해시태그 5~10개: 강의 주제·타깃(`intake.audience`)·일반 카테고리 조합. 줄바꿈 뒤 배치.
- 일시는 `meta.event.date` 와 일치. 신청은 "프로필 링크" 또는 `apply_url` 안내.

### 블로그 → `promo.copy.blog`

- **장문** 홍보 글. 톤=`tone-guide` 의 문서형(배경 → 항목별 가치 → 정리+CTA).
- 구조: ① 강의 소개(누구를 위한·무엇을) ② 가치(`design.outcomes` 항목별 풀이)
  ③ 신청 안내(일시·장소·신청처). 소제목으로 블록 구분.
- `writing-principles` 금지어 규칙 적용. 근거 없는 과장·미사여구 금지.

## 3. 사실 제한 (HR-F3 / HR-F4) — 생성 중 즉시 준수

- 모든 채널의 일시·장소·신청처는 `SOT.meta.event` 와 정확히 일치(HR-F3).
  날짜 토큰은 `meta.event.date` 와 일치해야 한다. 불일치 시 **P-4**: 차단·재생성.
- **날조 사회적 증거 금지**(HR-F4). 금지 예: "수강생 98% 만족", "합격 보장",
  "검증된 효과", "후기 50건", "수강생 100명 돌파". 위반 시 **P-5**: 차단·재생성.

## 4. SOT 기록 (writes_sot: promo)

```yaml
promo:
  copy:
    facebook: "<스토리텔링 포스트>"     # 페북 미선택 시 키 생략
    instagram: "<캡션 300자 이내>\n\n#해시 #태그"   # 인스타 미선택 시 생략
    blog: "<장문 홍보 글>"               # 블로그 미선택 시 생략
  status: "l_blocked"
```

그리고 `SOT.meta.branch_status.promo = "l_blocked"`.

## 5. 진실성 검증 후 기록 확정

기록 직후 다음을 실행해 HR-F3/F4 를 검증한다.

```bash
python3 skill/scripts/verify_truth_rules.py output/{강의이름}/lecture-sot.yml
```

- exit 0(pass) → 기록 확정, 다음 단계.
- HR-F3 fail → **P-4**(일시·장소 재정렬), HR-F4 fail → **P-5**(날조 제거) 후 재생성·재검증.

## 6. 사용자 게이트 (Hook 5)

대외 발행물이므로 자동 완료하지 않는다.

- `branch_status.promo = "l_blocked"` 로 두고 **Hook 5 — 사용자 홍보 문구 확인**을 띄운다.
- 사용자가 `promo.copy` 를 검토·승인하면 `phase_l_complete`(= `branch_status.promo = "l_complete"`)로 전이.
- 모듈 `on_complete` 는 `phase_l_blocked`(사람 게이트 대기 상태). 완료 전이는 사람 승인 후에만.

> **분기 error/blocked 상태 정합 (CRITICAL)**: L 의 분기 상태(`l_running`·`l_blocked`·`l_complete`)와 error 는 모두 `branch_status.promo` enum 으로만 추적한다. P-3~P-5 같은 에러는 재생성·폴백으로 처리하고 `meta.status` 에 `phase_l_error` 같은 값을 쓰지 않는다. `meta.status` 에 쓰는 값은 enum 에 존재하는 `phase_l_blocked`·`phase_l_complete` 뿐이므로 분기 error/blocked 가 `sot_validate` 를 깨지 않는다.

## 7. 자기검토 체크

- [ ] `writing-workflow` 를 **대화형 호출하지 않고 참조파일만** 로드했는가(F6)?
- [ ] 선택된 채널만 생성하고 미선택 채널 키는 생략했는가?
- [ ] 인스타 캡션이 K 카드뉴스 이미지를 참조하고 300자 이내 + 해시태그를 갖는가?
- [ ] 모든 채널의 일시·장소·신청처가 `meta.event` 와 일치하는가(HR-F3)?
- [ ] 수치·효과 날조 사회적 증거가 없는가(HR-F4)?
- [ ] `verify_truth_rules.py` exit 0 을 확인하고 기록을 확정했는가?
- [ ] `l_blocked` + Hook 5 로 사람 검토를 대기시켰는가(자동 `l_complete` 금지)?
- [ ] `SOT.promo` 외 섹션을 건드리지 않았는가?
