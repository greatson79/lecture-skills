# Phase 2: modules-content

## 지금 하는 작업
Phase E(콘텐츠 저작)·F(7종 산출물 생성) 모듈을 `skill/modules/`에 생성한다.

## 핵심 원칙
- Phase E는 단일 스레드 직렬 저작 (ADR-007) — 병렬화 절대 금지
- Phase F는 SOT → docx × 6 → pptx 순서로 직렬 체이닝
- 교안 스크립트는 낭독 가능 수준 (explain_simple + analogy + fallback_phrase + transition 필수)

## 접근 가능한 SOT 섹션
- reads: meta, spine, research, content, artifacts
- writes: content(E), artifacts(F)

## 금지
- spine 수정 (Phase D에서 확정, 락됨)
- 병렬 콘텐츠 생성
- SOT schema.yml 변경
