# Step 1: phase-g-instructor-walkthrough

## 읽어야 할 파일

- `/CLAUDE.md`
- `/docs/ARCHITECTURE.md` 섹션 4 (에이전트 격리 원칙)
- `/docs/ADR.md` ADR-006 (서브에이전트 격리), ADR-008 (페르소나 동적 결정)
- `skill/modules/phase-g-validate/README.md` (Step 0 산출물)
- `skill/modules/_module-contract.md`

## 작업

`skill/modules/phase-g-validate/instructor/` 폴더를 생성하고 교수자 워크스루 에이전트 모듈을 완성한다.

### 생성할 파일

#### 1. `skill/modules/phase-g-validate/instructor/README.md`

G2 교수자 워크스루 서브모듈 설명. 별도 frontmatter 불필요 (phase-g-validate의 하위 모듈).

포함 내용:
- 목적: 강의자 시점에서 교안+큐시트만 보고 문제 지점 탐지
- 에이전트 수신 자료: 교안.docx + 큐시트.docx 경로만
- 에이전트 출력: `{location, type, description, severity}` 배열
- severity 기준: high(강의 전달 불가) / medium(어색함) / low(개선 권장)

#### 2. `skill/modules/phase-g-validate/instructor/instructor-prompt.md`

G2 에이전트 브리핑 완성 프롬프트 (메인 Claude가 Agent 도구 호출 시 그대로 사용):

```
# 교수자 워크스루 에이전트 브리핑

## 역할
당신은 이 강의를 30분 후에 처음으로 진행할 강사입니다.
아래 두 파일만 받았습니다. 다른 자료는 없습니다.

## 받은 자료
- 교안: {artifacts.instructor_docx}
- 큐시트: {artifacts.cuesheet_docx}

## 작업
강사 입장에서 이 두 파일을 처음부터 끝까지 읽으면서:
1. 막히는 지점 (설명이 불충분해 즉흥으로 말해야 하는 부분)
2. 전환이 어색한 지점 (이전 슬라이드와 연결이 끊기는 부분)
3. 시간 초과 위험 지점 (큐시트 시간이 타이트한 구간)
4. Q&A 대응 취약 지점 (질문 받으면 답하기 어려울 내용)

## 출력 형식 (반드시 준수)
issues 배열만 반환:
[
  {"location": "교안 p.X / 큐시트 N분", "type": "stumbling|transition|timing|qa_risk", "description": "구체적 설명", "severity": "high|medium|low"}
]

## 금지사항
- 이 두 파일 외의 자료를 요청하거나 참조하지 마라
- 칭찬이나 요약 없이 이슈만 반환
- 없는 이슈를 만들어내지 마라
```

#### 3. `skill/modules/phase-g-validate/instructor/examples/issues-sample.yml`

G2 에이전트 출력 예시:
```yaml
g2_instructor:
  issues:
    - location: "교안 p.8, 15분 지점"
      type: stumbling_point
      description: "GA4 이벤트 스키마 설명에서 'dimension'이 정의 없이 등장. 비전문가 강사가 즉흥 설명해야 함."
      severity: high
    - location: "큐시트 35분~40분"
      type: timing
      description: "팀 구성(3인 1조) + 워크시트 배분 + 활동 시작 5분이 빡빡함. 실제 7~8분 필요."
      severity: medium
```

## Acceptance Criteria

```bash
python3 scripts/validators/md_lint.py skill/modules/phase-g-validate/instructor/
python3 -c "
import yaml
from pathlib import Path
data = yaml.safe_load(Path('skill/modules/phase-g-validate/instructor/examples/issues-sample.yml').read_text())
issues = data['g2_instructor']['issues']
assert len(issues) >= 2
for i in issues:
    assert i['severity'] in ['low','medium','high']
    assert i['type']
print('OK')
"
python3 -m pytest scripts/validators/tests/ -q
```

## 검증 절차

1. AC 모두 exit 0
2. instructor-prompt.md가 "받은 자료 외 참조 금지"를 명확히 명시하는지 확인
3. `phases/3-modules-validation/index.json` 업데이트:
   - 성공 → `"status": "completed"`, `"summary": "G2 교수자 워크스루 에이전트 브리핑+examples 완성"`
   - 3회 실패 → `"status": "error"` + error_message

## 금지사항

- **instructor-prompt.md에 SOT 참조를 허용하지 마라.** 에이전트는 교안+큐시트만 본다.
- **기존 테스트를 깨뜨리지 마라.**
