# Phase 4: e2e-test

완성된 스킬을 실제 강의 1건으로 end-to-end 테스트.

**이 phase 진입 전 반드시**: `3-modules-validation` 이 `completed` 상태여야 한다.

## 테스트 케이스 (fixture)

- 주제: **"마케팅 실무자용 GA4 도입 워크숍"**
- 대상: 마케팅 실무자 중급, 12명, 사내
- 시간: 90분 단발
- 전달 형태: 오프라인

이 정보를 `phases/4-e2e-test/fixture/request.md` 에 사용자 요청 형태로 기록.

## 성공 기준 (측정)

| 지표 | 목표 | 측정 방법 |
|------|------|-----------|
| Hard Rules 통과율 | 100% (6/6) | `verify_hard_rules.py` 출력 |
| 교수자 워크스루 이슈 | ≤ 3 | G2 agent 출력 count |
| 학습자 워크스루 혼란 | ≤ 5 | G3 agent 출력 count |
| 시간 분산 | ≤ 5분 | spine.blocks 합 vs 90 |
| Hook 진행 | 4/4 정상 | blocked 로그 |
| 산출물 5종 생성 | 5/5 | `ls output/2026-05-ga4-workshop/*.docx,pptx` |

## 각 step 개요

- **step 0 fixture-setup**: 요청 fixture 생성, 스킬 설치 확인
- **step 1 dry-run-phase-a-to-d**: Phase A~D 순차 실행, 각 Hook 통과 기록
- **step 2 dry-run-phase-e-to-g**: Phase E~G 순차 실행, 산출물 생성 + 검증
- **step 3 issue-log-and-refinement**: 발견된 모든 이슈 수집 → skill/ 내 해당 모듈 수정

## 중요

이 phase 는 **실제로 output/2026-05-ga4-workshop/ 폴더에 산출물이 생성된다**.
빌드 디렉토리가 아닌 스킬 런타임 동작이므로, 생성된 파일은 실제 사람이 확인·평가할 수 있다.
