# Phase 5: deploy

완성된 스킬을 배포 가능한 패키지로 묶고 설치 안내 문서를 작성.

**이 phase 진입 전 반드시**: `4-e2e-test` 가 `completed` 상태여야 한다.

## 각 step 개요

- **step 0 package-skill**:
  - `skill/` 폴더를 `dist/lecture-design-v2-modular-{YYYY-MM-DD}.zip` 으로 압축
  - `.gitignore`, `__pycache__`, `.DS_Store` 등 제외
  - 내부 체크섬 파일(`MANIFEST.txt`) 포함
  - AC: zip 파일이 존재하고 압축 해제 시 CLAUDE.md + SKILL.md + 8 모듈 모두 포함

- **step 1 install-guide**:
  - `dist/INSTALL.md` 작성:
    - Cowork 플러그인 경로 식별 방법
    - 복사·등록 절차
    - 트리거 테스트 방법 (간단 강의 1건 생성 시나리오)
    - 문제 해결 Q&A
  - AC: INSTALL.md 가 md_lint 통과 + 3개 핵심 단계 모두 명시

## 배포 이후

- 이 Harness 프로젝트는 버전 관리용으로 유지 (향후 스킬 v3 빌드 시 재활용)
- 사용자가 새 강의를 기획할 때는 이 프로젝트의 `output/` 에 결과가 누적됨
- 스킬 본체 수정이 필요하면 Phase 1~3 의 해당 모듈 step 을 재실행
