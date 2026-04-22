# Phase 3: modules-validation

3중 검증(Hard Rules + 교수자 워크스루 + 학습자 워크스루) 및 전달 모듈 빌드.

**이 phase 진입 전 반드시**: `2-modules-content` 가 `completed` 상태여야 한다.

## 각 step 개요

| step | 이름 | 모듈 경로 | reads_sot | writes_sot | 서브에이전트 |
|------|------|----------|-----------|----------|--------|
| 0 | phase-g-hard-rules | `skill/modules/phase-g-validate/hard-rules/` | (전체) | validation.hard_rules | - |
| 1 | phase-g-instructor-walkthrough | `skill/modules/phase-g-validate/instructor/` | (전체) | validation.g2_instructor | ✅ |
| 2 | phase-g-learner-walkthrough | `skill/modules/phase-g-validate/learner/` | (전체) | validation.g3_learner | ✅ (페르소나 동적) |
| 3 | phase-h-deliver | `skill/modules/phase-h-deliver/` | (전체) | meta.status | - |

## 특별 지침

- **서브에이전트 프롬프트**: `instructor-walkthrough-prompt.md`, `learner-walkthrough-prompt.md` 는 완성된 프롬프트 형태로 저장. 메인 Claude 는 이 파일을 읽어 Agent 도구 호출 시 그대로 사용.
- **페르소나 동적 결정**: `persona-design.md` 에 SOT.intake 로부터 페르소나를 유도하는 결정 절차 명시.
- **Hook 4**: phase-h-deliver 직전(= phase-g 완료 시점) 에 `blocked` 상태로 멈추고 사용자 검증 결과 합의 받음.

## 에이전트 입력 격리 원칙 (CRITICAL)

- G2 (교수자 워크스루) 에게 주는 것: 큐시트.docx + 교안.docx 경로만
- G3 (학습자 워크스루) 에게 주는 것: 슬라이드.pptx + 핸드아웃.docx 경로만
- 절대 주지 않는 것: SOT, 설계 토론 노트, 리서치 raw 데이터, 본 프로젝트 docs/*
