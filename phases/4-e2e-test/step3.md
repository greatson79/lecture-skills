# Step 3: issue-log-and-refinement

## 읽어야 할 파일

- `output/2026-05-ga4-workshop/lecture-sot.yml`
- `skill/modules/phase-g-validate/examples/ga4-workshop.yml`
- 모든 `skill/modules/*/prompt.md`

## 작업

E2E 실행에서 발견된 이슈를 수집하고 해당 모듈을 수정한다.

### 1. 이슈 수집

`phases/4-e2e-test/issue-log.md` 작성:
- 각 Phase별 발견된 문제
- Hard Rules 위반 사례
- 모듈 prompt.md에서 불명확한 지시
- examples가 실제 실행 결과와 다른 부분

### 2. 모듈 수정 (발견된 이슈에 따라)

이슈가 있으면 해당 `skill/modules/*/prompt.md` 또는 `README.md` 수정.
수정 후 `module_contract_check.py` 재실행.

### 3. 최종 검증

```bash
python3 scripts/validators/sot_validate.py output/2026-05-ga4-workshop/lecture-sot.yml
python3 scripts/validators/verify_hard_rules.py output/2026-05-ga4-workshop/lecture-sot.yml
python3 scripts/validators/module_contract_check.py
python3 -m pytest scripts/validators/tests/ -q
```

## Acceptance Criteria

```bash
# 이슈 로그 존재
test -f phases/4-e2e-test/issue-log.md

# 전체 검증 통과
python3 scripts/validators/sot_validate.py output/2026-05-ga4-workshop/lecture-sot.yml
python3 scripts/validators/verify_hard_rules.py output/2026-05-ga4-workshop/lecture-sot.yml
python3 scripts/validators/module_contract_check.py
python3 -m pytest scripts/validators/tests/ -q
```

## 검증 절차

1. AC 모두 exit 0
2. issue-log.md가 최소 3개 관찰 사항을 포함하는지 확인
3. `phases/4-e2e-test/index.json` 업데이트:
   - 성공 → `"status": "completed"`, `"summary": "E2E 완료. 이슈 N개 발견·수정. 전체 검증 통과. Phase 4 종료."`
   - 3회 실패 → `"status": "error"` + error_message
