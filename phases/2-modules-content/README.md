# Phase 2: modules-content

시간 척추에 콘텐츠를 채우고 5종 산출물을 생성하는 2개 모듈 빌드.

**이 phase 진입 전 반드시**: `1-modules-core` 가 `completed` 상태여야 한다.

## 각 step 개요

| step | 이름 | 모듈 경로 | reads_sot | writes_sot |
|------|------|----------|-----------|----------|
| 0 | phase-e-content | `skill/modules/phase-e-content/` | meta, intake, design, research, spine | content |
| 1 | phase-f-artifacts | `skill/modules/phase-f-artifacts/` | (전체 SOT) | artifacts |

## 특별 지침

- **phase-e-content**: 단일 스레드 직렬 저작 원칙 (ADR-007). 병렬화 금지.
- **phase-f-artifacts**: docx/pptx 스킬 체이닝. 각 산출물별 하위 모듈(`sot-to-slides.md`, `sot-to-instructor.md` 등) 포함.

## step 파일 작성 지침

`0-foundation/step*.md` 와 `1-modules-core/step*.md` 를 참조해서 동일 패턴으로 작성.
