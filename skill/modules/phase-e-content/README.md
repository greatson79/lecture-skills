---
module_id: phase-e-content
prerequisite_status: phase_d_complete
reads_sot: [meta, intake, design, research, spine]
writes_sot: [content]
invokes_agents: []
parallel_execution: false
hooks: []
on_complete: phase_e_complete
on_error: phase_e_error
on_blocked: phase_e_blocked
---

# Phase E: 콘텐츠 저작

확정된 시간 척추(spine)의 각 슬롯을 완전 스크립트 수준으로 채운다. 비전문가 강사가 교안을 처음부터 끝까지 읽으면서 진행할 때 청중이 해당 도메인 전문가로 인식할 수 있는 수준이어야 한다.

## 입력

| SOT 섹션 | 사용 필드 |
|----------|---------|
| meta | title, duration_min |
| intake | audience.level, audience.role, format |
| design | outcomes, assessments |
| research | evidence_pack (evidence ID → script 근거) |
| spine | total_min, blocks (slide_slots, activity_ref, type) |

## 출력 (SOT.content)

```yaml
content:
  glossary:
    - term: "핵심 용어"
      definition: "정의 문장"
  slides:
    - id: S1
      block_ref: B1
      outcome_refs: [O1]
      title: "슬라이드 제목"
      body:
        - "불릿 1 (최대 7개)"
      visuals: ["권장 시각 자료 설명"]
      script:
        explain_simple: "읽으면 바로 전달되는 완성 문장"
        analogy: "이해 실패 시 꺼낼 비유"
        fallback_phrase: "모르는 질문 받았을 때 graceful하게 넘기는 문장"
        transition: "다음 슬라이드로 자연스럽게 이어지는 연결 문장"
  activities:
    - id: ACT1
      block_ref: B4
      goal: "활동 목표"
      duration_min: 25
      raw_min: 20
      materials: ["준비물"]
      steps: ["단계별 지시사항"]
      contingency: "시간 부족 시 대응"
  factual_claims:
    - id: FC1
      text: "강의 스크립트에 등장한 '출처 필요 사실주장' 문장 그대로"
      evidence_id: ev-1   # research.evidence의 verified 항목 id. 미참조면 null (= orphan)
```

### content.factual_claims (E-gate 산출 필드)

E-gate(아래)가 채우는 하위필드. `writes_sot`의 top-level `content`로 커버되므로
프론트매터에 별도 선언하지 않는다.

| 필드 | 타입 | 설명 |
|------|------|------|
| id | string | 주장 식별자 (예: FC1) |
| text | string | 슬라이드/스크립트에 등장한 **출처 필요 사실주장** 문장 |
| evidence_id | string \| null | `research.evidence`의 **verified 통과** 항목(ev-ID) 역참조. null이면 orphan → 재작업 |

**대상 한정 (과차단 방지)**: `factual_claims`에는 **출처가 필요한 사실주장**만 담는다.
통계·고유수치·날짜·인용·검증 가능한 사실 단언이 그 대상이다.
**다음은 제외(화이트리스트)**: 일반상식, 비유·예시("마치 ~처럼"), 교육적 서술,
강사 추론·의견, 용어 정의. 모든 문장을 넣는 것이 아니다.

## 실행 절차 요약

상세 절차는 `prompt.md` 참조.

1. SOT 전체(meta~spine) 읽기
2. 첫 슬라이드에서 glossary 확정 → 이후 동일 표기 유지
3. spine.blocks를 B1부터 **순서대로** 처리 (병렬화 금지)
4. 각 슬라이드: title/body(≤7)/visuals/script(4개 필드 모두) 작성
5. 각 activity: 5요소 + duration_min ≥ raw_min × 1.2 확인
6. 인라인 Hard Rule 검증 (규칙 3·4·6)
7. **E-gate 실행** (아래) — 사실주장 추출 → evidence 역참조 → HR-F2 검사
8. SOT.content 작성 → status: phase_e_complete

## E-gate (Phase E 종료 검증 — 사실 무오류)

Phase E가 생성한 content에 **리서치에 없던 새 사실주장(통계·인용 창작)**이 침투하는 것을 막는 게이트다.
H(최종 백스톱)에 앞선 1차 게이트로, 생성 직후 해당 슬롯에서 즉시 교정한다.

> **분리 원칙 (자가검증 맹점 회피)**: 분류와 검증은 **콘텐츠 생성자와 분리된** 주체가 수행한다.
> 추출은 분리된 **분류 에이전트**(`classify_claims` 계약)가, 검사는 `verify_truth_rules.py`가 담당한다.
> 생성자가 자기 글을 스스로 통과시키지 않는다.

1. 생성된 content를 **분리된 분류 에이전트**(`classify_claims` 계약)로 **'출처 필요 사실주장'**만 추출
   → `content.factual_claims`에 기록.
   - 포함: 통계·고유수치·날짜·인용·검증 가능한 사실 단언.
   - **제외(화이트리스트)**: 일반상식·비유·교육적 서술·강사 추론. **모든 문장이 아니다 — 과차단 금지.**
2. 각 주장에 `evidence_id` 역참조 부여 — `research.evidence`의 **`verified: true`** 항목(ev-ID)과 매칭.
   매칭되는 검증 evidence가 없으면 `evidence_id: null`로 둔다(= orphan).
3. `python3 skill/scripts/verify_truth_rules.py <sot 경로>` 실행 → **HR-F2(orphan)** 검사.
4. orphan(미참조 또는 미검증 evidence 참조) 발견 시 **해당 슬롯 재작업**.
   재작업 **3회 실패** 시 그 주장을 **제거**하거나 **"미확인" 프레이밍**으로만 남기고(하중 주장 금지),
   그 사실에 결론을 기대지 않도록 보고한다.
5. `verify_truth_rules.py` **exit 0**(orphan 0)이어야 Step 8(완료)로 진행한다.

## 검증

```bash
python3 scripts/validators/module_contract_check.py phase-e-content
python3 scripts/validators/md_lint.py skill/modules/phase-e-content/
python3 -c "
import yaml
from pathlib import Path
data = yaml.safe_load(Path('skill/modules/phase-e-content/examples/ga4-workshop.yml').read_text())
slides = data['content']['slides']
for s in slides:
    assert len(s['body']) <= 7, f'불릿 초과: {s[\"id\"]}'
    sc = s.get('script', {})
    for f in ['explain_simple','analogy','fallback_phrase','transition']:
        assert sc.get(f), f'{s[\"id\"]} script.{f} 누락'
activities = data['content']['activities']
for a in activities:
    for f in ['goal','duration_min','raw_min','materials','steps','contingency']:
        assert a.get(f), f'{a[\"id\"]} {f} 누락'
    assert a['duration_min'] >= a['raw_min'] * 1.2, f'{a[\"id\"]} 버퍼 부족'
print('OK')
"
```

## 금지사항

- **spine 수정** — Phase D에서 락됨. slide_slots 변경, block 추가/삭제 일체 금지
- **병렬 슬라이드 생성** — 반드시 B1부터 순서대로 처리
- **script 4개 필드를 선택사항으로 취급** — explain_simple/analogy/fallback_phrase/transition 모두 필수
- **research 없이 통계·수치 생성** — evidence_pack에 없는 숫자는 플레이스홀더 처리
- **출처 필요 사실주장을 evidence 역참조 없이 통과** — E-gate(HR-F2) 위반
- **모든 문장을 factual_claims에 등록** — 일반상식·비유·정의는 제외(과차단 금지)
- **생성자 자가검증** — 분류·검증은 분리된 주체가 수행
- **SOT 외 파일 직접 수정**

## 예시

- `examples/ga4-workshop.yml` — GA4 마케팅팀 90분 워크숍, 슬라이드 3개 + 활동 1개 완전 작성 예시
- `examples/content-with-claims.md` — E-gate 시연: content에 `factual_claims` 2개(검증 evidence 역참조)와 일반상식 문장을 **제외**한 분류 기준 예시
