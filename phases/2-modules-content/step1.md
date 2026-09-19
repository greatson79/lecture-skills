# Step 1: phase-f-artifacts

## 읽어야 할 파일

- `/CLAUDE.md`
- `/docs/PRD.md` 섹션 4-2 (산출물 7종 정의)
- `/docs/ADR.md` ADR-010 (7종 산출물 분리), ADR-002 (SOT 우선)
- `skill/sot/schema.yml` (artifacts 섹션 — 9개 파일 경로)
- `skill/sot/example.yml` (artifacts 섹션 참조)
- `skill/modules/_module-contract.md`
- `skill/modules/phase-e-content/README.md` (선행 모듈)

## 작업

`skill/modules/phase-f-artifacts/` 폴더를 생성하고 7종 산출물 생성 모듈을 완성한다.

**핵심**: SOT.content를 읽어 7종 파일을 직렬로 생성한다. 각 파일은 SOT에서만 파생되며 직접 수정 금지.

### 생성할 파일

#### 1. `skill/modules/phase-f-artifacts/README.md`

frontmatter:
```yaml
module_id: phase-f-artifacts
prerequisite_status: phase_e_complete
reads_sot: [meta, intake, design, research, spine, content]
writes_sot: [artifacts]
invokes_agents: []
parallel_execution: false
hooks: []
on_complete: phase_f_complete
on_error: phase_f_error
on_blocked: phase_f_blocked
```

#### 2. `skill/modules/phase-f-artifacts/prompt.md`

Phase F 실행 절차 (직렬 — 순서 중요):

**사전 검증:**
- SOT.content 완전성 확인 (script 4개 필드 모두 있는지)
- python-docx, python-pptx 설치 확인 → 없으면 blocked
- `output/{강의이름}/` 폴더 존재 시 덮어쓰기 전 확인

**생성 순서 (순서 변경 금지):**
1. `교안.docx` — `sot-to-instructor.md` 절차 따름
2. `큐시트.docx` — `sot-to-cuesheet.md` 절차 따름
3. `qa-guide.docx` — `sot-to-qa-guide.md` 절차 따름
4. `prep-guide.docx` — `sot-to-prep-guide.md` 절차 따름
5. `핸드아웃.docx` — `sot-to-handout.md` 절차 따름
6. `워크시트.docx` — `sot-to-worksheet.md` 절차 따름
7. `복습과제.docx` — `sot-to-assignment.md` 절차 따름
8. `슬라이드.pptx` — `sot-to-slides.md` 절차 따름 (마지막)

**각 파일 생성 후:**
- SOT.artifacts에 경로 기록
- 파일 생성 실패 시 해당 파일만 재시도 (최대 3회)
- 3회 실패 시 blocked + 구체적 에러

**완료 후:** `status: phase_f_complete`

#### 3. `skill/modules/phase-f-artifacts/sot-to-instructor.md`

교안 생성 상세 절차:
- 표지: 강의명, 강사명(플레이스홀더), 날짜
- 슬라이드별 섹션: 제목 → explain_simple → analogy → 예상Q&A → transition
- 부록: fallback_phrase 전체 목록
- 폰트: Pretendard → 나눔고딕 → 맑은 고딕 순

#### 4. `skill/modules/phase-f-artifacts/sot-to-cuesheet.md`

큐시트 생성 절차:
- 표: 시작시각 | 경과분 | 블록명 | 슬라이드번호 | 할 일 | 체크포인트
- 시작 시각은 "00:00" 기준 (실제 시각은 강사가 채움)
- 전환 신호(⏰), 활동 시작(▶), 휴식(☕) 아이콘 포함

#### 5. `skill/modules/phase-f-artifacts/sot-to-qa-guide.md`

Q&A 대응집 생성 절차:
- research.evidence_pack의 faq 축 항목 우선 사용
- 최소 15개 질문 (faq 부족 시 design.outcomes 기반으로 생성)
- 각 항목: 질문 | 전문가 답변 | fallback_phrase
- 마지막 섹션: "모르는 질문 대처 5원칙"

#### 6. `skill/modules/phase-f-artifacts/sot-to-prep-guide.md`

준비 가이드 생성 절차:
- D-1 체크리스트 (자료 인쇄, 장비 확인, 장소 답사)
- D-day 1시간 전 (현장 세팅, 워크시트 배포, 슬라이드 테스트)
- D-day 5분 전 (호흡, 첫 문장 확인, 타이머 준비)
- 강의 후 (피드백 수집, 핵심 Q&A 메모, 개선사항 기록)

#### 7. `skill/modules/phase-f-artifacts/sot-to-handout.md`

핸드아웃 생성 절차 (학습자용 요약본):
- 각 학습목표별 핵심 내용 요약 (슬라이드 body 기반)
- 용어집 (design.outcomes에서 등장한 핵심 용어)
- 참고자료 (research.evidence_pack의 citation 축)
- **워크시트 내용 포함 금지** (별도 파일)

#### 8. `skill/modules/phase-f-artifacts/sot-to-worksheet.md`

워크시트 생성 절차 (강의 중 활동지):
- 각 activity별 작업 페이지
- activity.steps를 빈칸/표/작성란 형식으로 변환
- 강사용 답안 섹션 (별도 페이지, 인쇄 시 분리 가능)

#### 9. `skill/modules/phase-f-artifacts/sot-to-assignment.md`

복습과제 생성 절차:
- 각 학습목표별 실습 과제 1~2개
- 제출 형식, 기한 안내 (플레이스홀더)

#### 10. `skill/modules/phase-f-artifacts/sot-to-slides.md`

슬라이드 생성 절차:
- 슬라이드별: 제목 + body 불릿 + visuals 안내 텍스트
- 강의자 노트: script.explain_simple 삽입
- 폰트: Pretendard → 나눔고딕 → 맑은 고딕

#### 11. `skill/modules/phase-f-artifacts/examples/ga4-workshop.yml`

artifacts 섹션까지 모두 채운 완성 예시. `meta.status: phase_f_complete`.
파일 경로는 `output/2026-05-ga4-workshop/` 기준.

## Acceptance Criteria

```bash
python3 scripts/validators/module_contract_check.py phase-f-artifacts
python3 scripts/validators/md_lint.py skill/modules/phase-f-artifacts/
python3 -c "
import yaml
from pathlib import Path
data = yaml.safe_load(Path('skill/modules/phase-f-artifacts/examples/ga4-workshop.yml').read_text())
arts = data['artifacts']
required = ['slides_pptx','instructor_docx','handout_docx','worksheet_docx',
            'cuesheet_docx','assignment_docx','qa_guide_docx','prep_guide_docx','generated_at']
for k in required:
    assert k in arts, f'artifacts.{k} 누락'
print('OK — 9개 artifacts 모두 존재')
"
python3 -m pytest scripts/validators/tests/ -q
```

## 검증 절차

1. AC 모두 exit 0
2. sot-to-instructor.md에 fallback_phrase 전체 목록 부록이 포함되는지 확인
3. sot-to-qa-guide.md에 "모르는 질문 대처 5원칙"이 포함되는지 확인
4. 핸드아웃/워크시트 분리 원칙이 각 파일에 명시되는지 확인
5. `phases/2-modules-content/index.json` 업데이트:
   - 성공 → `"status": "completed"`, `"summary": "phase-f-artifacts 모듈 완성: 7종 산출물 생성 절차 8개 하위 모듈. Phase 2 종료."`
   - 3회 실패 → `"status": "error"` + error_message

## 금지사항

- **병렬로 파일을 생성하지 마라.** 순서 변경 금지. 이유: 용어 일관성 Hard Rule 5.
- **SOT 우회 직접 수정 절차를 쓰지 마라.** 모든 파일은 SOT에서만 파생.
- **핸드아웃에 워크시트 내용을 포함시키지 마라.** ADR-010 명시적 분리.
- **기존 테스트를 깨뜨리지 마라.**
