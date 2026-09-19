# Step 2: phase-g-learner-walkthrough

## 읽어야 할 파일

- `/CLAUDE.md`
- `/docs/ADR.md` ADR-008 (페르소나 동적 결정)
- `skill/modules/phase-g-validate/README.md`
- `skill/modules/phase-g-validate/instructor/instructor-prompt.md` (Step 1 — 브리핑 형식 참조)
- `skill/modules/_module-contract.md`

## 작업

`skill/modules/phase-g-validate/learner/` 폴더를 생성하고 학습자 워크스루 에이전트 모듈을 완성한다.

### 생성할 파일

#### 1. `skill/modules/phase-g-validate/learner/README.md`

G3 학습자 워크스루 서브모듈 설명:
- 목적: 학습자 시점에서 슬라이드+핸드아웃+워크시트만 보고 혼란 지점 탐지
- 페르소나는 SOT.intake에서 동적 결정 (persona-design.md 참조)
- 에이전트 수신 자료: 슬라이드.pptx + 핸드아웃.docx + 워크시트.docx 경로만

#### 2. `skill/modules/phase-g-validate/learner/persona-design.md`

SOT.intake에서 페르소나를 동적으로 결정하는 절차:

```
1. intake.audience.level 확인:
   - beginner → 페르소나: "이 분야 처음 접하는 [role]"
   - intermediate → 페르소나: "실무 경험 1~3년차 [role]"
   - advanced → 페르소나: "15년+ 시니어 [role], 비판적 시각"
   - mixed → 페르소나 2개: beginner + intermediate 각각

2. intake.audience.motivation 확인:
   - 업무 필요 → 실용주의 페르소나 ("이게 실무에 어떻게 쓰이나요?")
   - 관심/흥미 → 호기심 페르소나 ("왜 그렇게 되나요?")
   - 의무 참석 → 회의적 페르소나 ("이거 꼭 배워야 해요?")

3. 폴백: beginner 정보 없을 시 기본 3종
   - "사전 지식 없는 초보자"
   - "중급 실무자"
   - "회의적 참가자"
```

#### 3. `skill/modules/phase-g-validate/learner/learner-prompt.md`

G3 에이전트 브리핑 완성 프롬프트:

```
# 학습자 워크스루 에이전트 브리핑

## 역할
당신은 [{페르소나 설명}] 학습자입니다.
아래 세 파일만 받았습니다.

## 받은 자료
- 슬라이드: {artifacts.slides_pptx}
- 핸드아웃: {artifacts.handout_docx}
- 워크시트: {artifacts.worksheet_docx}

## 작업
이 학습자 입장에서 자료를 처음부터 끝까지 보면서:
1. 이해가 안 되는 지점 (용어 미정의, 설명 비약)
2. 워크시트 작성 중 막히는 지점 (지시가 불분명)
3. "이게 왜 중요한지" 모르는 지점 (동기 연결 끊김)
4. 핸드아웃에서 찾을 수 없는 내용 (슬라이드와 불일치)

## 출력 형식 (반드시 준수)
```yaml
g3_learner:
  persona: "{페르소나 한 줄 설명}"
  confusion_points:
    - location: "슬라이드 N / 핸드아웃 p.X"
      description: "구체적 설명"
      severity: "high|medium|low"
```

## 금지사항
- 이 세 파일 외의 자료를 참조하지 마라
- 칭찬 없이 혼란 지점만 반환
- 없는 혼란을 만들어내지 마라
```

#### 4. `skill/modules/phase-g-validate/learner/examples/confusion-sample.yml`

G3 출력 예시:
```yaml
g3_learner:
  persona: "마케팅 실무 1년차, GA4 미경험"
  confusion_points:
    - location: "슬라이드 12"
      description: "'dimension'이 처음 등장. 핸드아웃 용어집에도 없음."
      severity: high
    - location: "워크시트 활동 2"
      description: "이벤트 3개 선정 지시가 있는데 어떤 기준으로 선정하는지 안 나옴."
      severity: medium
```

## Acceptance Criteria

```bash
python3 scripts/validators/md_lint.py skill/modules/phase-g-validate/learner/
python3 -c "
import yaml
from pathlib import Path
data = yaml.safe_load(Path('skill/modules/phase-g-validate/learner/examples/confusion-sample.yml').read_text())
g3 = data['g3_learner']
assert g3.get('persona')
assert len(g3['confusion_points']) >= 2
print('OK')
"
python3 -m pytest scripts/validators/tests/ -q
```

## 검증 절차

1. AC 모두 exit 0
2. persona-design.md가 level + motivation 두 축으로 페르소나를 결정하는지 확인
3. learner-prompt.md가 "세 파일 외 참조 금지"를 명확히 명시하는지 확인
4. `phases/3-modules-validation/index.json` 업데이트:
   - 성공 → `"status": "completed"`, `"summary": "G3 학습자 워크스루 에이전트 브리핑+persona-design+examples 완성"`
   - 3회 실패 → `"status": "error"` + error_message

## 금지사항

- **learner-prompt.md에 SOT, 교안, 큐시트를 포함하지 마라.** 학습자는 이 세 파일만 본다.
- **페르소나를 고정값으로 만들지 마라.** persona-design.md의 동적 결정 절차를 따른다.
- **기존 테스트를 깨뜨리지 마라.**
