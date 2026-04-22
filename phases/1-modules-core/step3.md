# Step 3: phase-d-spine

## 읽어야 할 파일

- `/CLAUDE.md`
- `/docs/PRD.md` 섹션 4 (Phase D)
- `/docs/ADR.md` ADR-001 (시간 척추 우선 설계)
- `skill/sot/schema.yml` (spine 섹션 구조)
- `skill/sot/example.yml` (spine 섹션 참조)
- `skill/modules/_module-contract.md`
- `skill/modules/phase-c-research/README.md` (선행 모듈)

## 작업

`skill/modules/phase-d-spine/` 폴더를 생성하고 시간 척추 모듈을 완성한다.

**핵심 설계 원칙**: 콘텐츠를 쓰기 전에 분 단위 빈 큐시트를 확정한다. 이 시점에는 슬라이드 내용이 없고, 빈 슬롯만 존재한다. Phase E는 이 골격을 채운다.

### 생성할 파일

#### 1. `skill/modules/phase-d-spine/README.md`

frontmatter:
```yaml
module_id: phase-d-spine
prerequisite_status: phase_c_complete
reads_sot: [meta, intake, design, research]
writes_sot: [spine]
invokes_agents: []
parallel_execution: false
hooks: [hook_3_spine_confirm]
on_complete: phase_d_complete
on_error: phase_d_error
on_blocked: phase_d_blocked
```

#### 2. `skill/modules/phase-d-spine/time-budgeting.md`

시간 분배 패턴 참조표. 총 시간별 블록 구성 권장안:

| 총 시간 | 도입 | 본론 | 활동 | 휴식 | 마무리 | 버퍼 |
|--------|------|------|------|------|--------|------|
| 30분 | 3분 | 17분 | 7분 | 0분 | 3분 | 0분 |
| 60분 | 5분 | 30분 | 15분 | 0분 | 8분 | 2분 |
| 90분 | 5분 | 35분 | 30분 | 10분 | 8분 | 2분 |
| 120분 | 5분 | 45분 | 45분 | 15분 | 8분 | 2분 |
| 240분 | 10분 | 80분 | 90분 | 30분 | 20분 | 10분 |
| 480분 | 15분 | 140분 | 200분 | 60분 | 45분 | 20분 |

규칙:
- 활동 비율 ≥ 20% (성인 실무자 ≥ 30% 권장)
- 45~60분 이상 연속 강의 시 휴식 1회 필수
- 전환 시간(자료 배포, 팀 구성) 각 2분 이상 확보
- 첫 15분 내 학습자 행동 1회 이상

#### 3. `skill/modules/phase-d-spine/prompt.md`

Phase D 실행 절차:

1. SOT 전체 (meta~research) 읽기
2. time-budgeting.md의 `meta.duration_min`에 맞는 패턴 적용
3. 블록 구성:
   - 각 블록에 `id`, `start_min`, `duration_min`, `type`, `slide_slots`(빈 배열), `activity_ref`(null), `checkpoint` 배정
   - `type`: opening/body/activity/break/close
   - slide_slots: 숫자만 예약 (콘텐츠 없음 — Phase E에서 채움)
4. **Hard Rule 1 인라인 검증**: `sum(duration_min) == meta.duration_min ± 5`
   - 실패 시 버퍼 블록 자동 조정 → 재검증
   - 3회 조정 실패 → `error`
5. 에러 처리:
   - 활동 블록 없는 설계 → 경고 (강제 삽입 아님, 사용자 선택)
   - 45분 이상 휴식 없음 → 경고 + 자동 삽입 제안
   - 전환 시간 누락 → 자동 추가 (블록 duration_min에 포함)
6. SOT.spine 작성 후 `status: phase_d_complete`
7. `blocked` + Hook 3

#### 4. `skill/modules/phase-d-spine/examples/ga4-workshop.yml`

example.yml에서 `meta`, `intake`, `design`, `research`, `spine` 섹션 포함.
`meta.status: phase_d_complete`.
90분 기준 5~7개 블록, `sum(duration_min) == 90` 정확히 맞춤.
**블록의 slide_slots는 숫자 예약만, 실제 content 없음.**

## Acceptance Criteria

```bash
python3 scripts/validators/module_contract_check.py phase-d-spine
python3 scripts/validators/md_lint.py skill/modules/phase-d-spine/
python3 -c "
import yaml
from pathlib import Path
data = yaml.safe_load(Path('skill/modules/phase-d-spine/examples/ga4-workshop.yml').read_text())
spine = data['spine']
total = sum(b['duration_min'] for b in spine['blocks'])
target = data['meta']['duration_min']
assert abs(total - target) <= 5, f'시간 오차 초과: {total} vs {target}'
# slide_slots는 숫자만 있어야 함 (콘텐츠 없음)
for b in spine['blocks']:
    for s in b.get('slide_slots', []):
        assert isinstance(s, int), f'slide_slot이 숫자가 아님: {s}'
print(f'OK — 시간 합계 {total}분 (목표 {target}분)')
"
# Hard Rule 1 검증
python3 scripts/validators/verify_hard_rules.py skill/modules/phase-d-spine/examples/ga4-workshop.yml
python3 -m pytest scripts/validators/tests/ -q
```

## 검증 절차

1. AC 모두 exit 0
2. time-budgeting.md가 5가지 이상 총 시간 패턴을 포함하는지 확인
3. examples의 spine 블록이 "콘텐츠 없는 빈 골격" 상태인지 확인 (slide_slots는 숫자만)
4. Hard Rule 1이 examples에서 통과하는지 확인
5. `phases/1-modules-core/index.json` 업데이트:
   - 성공 → `"status": "completed"`, `"summary": "phase-d-spine 모듈 완성: 시간분배패턴+prompt+examples. Phase 1 전체 종료."`
   - 3회 실패 → `"status": "error"` + error_message

## 금지사항

- **spine 블록에 실제 슬라이드 콘텐츠를 쓰지 마라.** 이 단계는 빈 골격 확정이다. 콘텐츠는 Phase E 담당.
- **Hard Rule 1 실패를 무시하고 진행하지 마라.** 시간 합계 오차는 자동 재조정 후 통과해야만 Phase E 진입 가능.
- **활동 블록을 강제 삽입하지 마라.** 경고만 하고 사용자 결정에 맡긴다.
- **기존 테스트를 깨뜨리지 마라.**
