# Step 1: install-guide

## 읽어야 할 파일

- `skill/README.md`
- `skill/SKILL.md`

## 작업

`dist/INSTALL.md`를 작성한다.

### 내용 구조

```markdown
# 강의 기획 스킬 v2 — 설치 가이드

## 스킬이 하는 일
(2문단 요약)

## 최소 요건
- Claude Code 또는 Cowork 환경
- Python 3.10+ (산출물 생성 시)
- pip 패키지: python-docx, python-pptx, pyyaml

## 설치 방법
1. zip 파일 압축 해제
2. `skill/` 폴더를 Cowork 플러그인 경로에 복사 (경로: TBD)
3. 설치 확인: "강의 기획해줘" 입력

## 사용 방법 (트리거 예시 3개)
- "GA4 마케팅팀 90분 강의 만들어줘"
- "파이썬 기초 교육 설계해줘, 대상은 비전공자 20명, 3시간"
- "리더십 연수 프로그램 기획해줘"

## 산출물 경로
강의 패키지는 `output/{YYYY-MM-강의명}/` 폴더에 생성됩니다.

## 문제 해결
Q: Hard Rules 검증 실패 시?
A: ...
Q: 산출물 파일이 생성되지 않을 때?
A: ...
Q: 특정 Phase만 재실행하려면?
A: ...
```

## Acceptance Criteria

```bash
test -f dist/INSTALL.md
python3 scripts/validators/md_lint.py dist/INSTALL.md
python3 -c "
from pathlib import Path
text = Path('dist/INSTALL.md').read_text()
assert '## 설치 방법' in text
assert '## 사용 방법' in text
assert '## 문제 해결' in text
assert len(text) > 500
print('OK')
"
```

## 검증 절차

1. AC exit 0
2. 트리거 예시가 3개 이상인지 확인
3. 문제 해결 Q&A가 3개 이상인지 확인
4. `phases/5-deploy/index.json` 업데이트:
   - 성공 → `"status": "completed"`, `"summary": "INSTALL.md 작성 완료. Phase 5 종료. 스킬 빌드 완료."`
   - 3회 실패 → `"status": "error"` + error_message
