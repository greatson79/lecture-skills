# Step 2: phase-c-research

## 읽어야 할 파일

- `/CLAUDE.md`
- `/docs/PRD.md` 섹션 4 (Phase C)
- `/docs/ARCHITECTURE.md` 섹션 4 (에이전트 격리 원칙, Phase C 5병렬)
- `/docs/ADR.md` ADR-006 (서브에이전트 3군데만), ADR-013 (Phase C 병렬 5축)
- `skill/sot/schema.yml` (research 섹션 구조)
- `skill/sot/example.yml` (research 섹션 참조)
- `skill/modules/_module-contract.md`
- `skill/modules/phase-b-design/README.md` (선행 모듈)

## 작업

`skill/modules/phase-c-research/` 폴더를 생성하고 도메인 리서치 모듈을 완성한다.

**핵심 설계 원칙**: Phase C는 메인 컨텍스트 오염을 막기 위해 서브에이전트 5개를 병렬 실행한다. 각 에이전트는 독립된 검색 축을 담당하고 결과를 `SOT.research.evidence_pack`에 저장한다.

### 생성할 파일

#### 1. `skill/modules/phase-c-research/README.md`

frontmatter:
```yaml
module_id: phase-c-research
prerequisite_status: phase_b_complete
reads_sot: [meta, intake, design]
writes_sot: [research]
invokes_agents: [researcher-stat, researcher-case, researcher-faq, researcher-counter, researcher-citation]
parallel_execution: true
hooks: []
on_complete: phase_c_complete
on_error: phase_c_error
on_blocked: phase_c_blocked
```

본문 필수 섹션 포함. 특히 **에이전트 격리 원칙** 명시:
- 각 에이전트는 SOT 원본이 아닌 "주제·대상·학습목표" 요약만 수신
- 에이전트는 raw 검색 결과가 아닌 정제된 evidence_pack 형식으로 반환

#### 2. `skill/modules/phase-c-research/agent-prompt.md`

**서브에이전트 브리핑 템플릿** — 메인 Claude가 5개 에이전트 각각에게 보내는 프롬프트.

구조:
```
# 리서치 에이전트 브리핑 — {축 이름}

## 역할
당신은 강의 설계를 위한 도메인 리서치 에이전트입니다.
맡은 축: {stat | case | faq | counter | citation}

## 받은 정보
- 강의 주제: {meta.title}
- 대상: {intake.audience.role} ({intake.audience.level})
- 학습목표: {design.outcomes[*].statement}

## 작업
WebSearch를 2~3회 실행해 "{축}"에 해당하는 증거를 수집하라.

## 출력 형식 (반드시 준수)
evidence_pack 배열 형식으로만 반환. raw 검색 결과 금지.
각 항목: {id, type, content, source, year, relevance}

## 금지사항
- SOT 파일 직접 접근 금지
- raw 검색 결과 그대로 반환 금지
- 출처 없는 수치·사실 생성 금지
```

5개 축별 특화 지침 포함:
- **stat**: 통계·수치 데이터 (연도 명시, Gartner/McKinsey 등 1차 출처 우선)
- **case**: 실제 기업/조직 사례 (성공·실패 모두)
- **faq**: 이 주제에서 자주 묻는 질문 10개 (Q&A 대응집 재료)
- **counter**: 반론·한계·주의사항 (강사 신뢰도 제고용)
- **citation**: 권위 있는 인용구·정의 (슬라이드 오프닝용)

#### 3. `skill/modules/phase-c-research/prompt.md`

메인 Claude가 Phase C를 실행하는 절차:

1. SOT.meta, SOT.intake, SOT.design 읽기
2. 에이전트 브리핑 준비 (agent-prompt.md의 템플릿에 실제 값 채우기)
3. 5개 서브에이전트 병렬 소환
4. 각 에이전트 결과 수신 후 SOT.research.evidence_pack에 병합
5. 실패 처리:
   - 에이전트 타임아웃 → 1회 재시도 → 실패 시 해당 축 빈 배열로 기록 + 경고
   - 네트워크 오류 3회 연속 → blocked + "인터넷 연결 확인 필요"
   - 에이전트가 raw 결과 반환 → 재요청
6. SOT.research 작성 후 `status: phase_c_complete`

#### 4. `skill/modules/phase-c-research/examples/ga4-workshop.yml`

example.yml에서 `meta`, `intake`, `design`, `research` 섹션 포함.
`meta.status: phase_c_complete`.
evidence_pack에 5개 축 각 2~3개 항목 포함된 완성 상태.

## Acceptance Criteria

```bash
python3 scripts/validators/module_contract_check.py phase-c-research
python3 scripts/validators/md_lint.py skill/modules/phase-c-research/
python3 -c "
import yaml
from pathlib import Path
data = yaml.safe_load(Path('skill/modules/phase-c-research/examples/ga4-workshop.yml').read_text())
assert 'research' in data, 'research 섹션 없음'
ep = data['research']['evidence_pack']
types = {e['type'] for e in ep}
assert types >= {'stat','case','faq'}, f'필수 축 누락: {types}'
for e in ep:
    assert e.get('source'), f'출처 없는 항목: {e}'
print('OK')
"
python3 -m pytest scripts/validators/tests/ -q
```

## 검증 절차

1. AC 모두 exit 0
2. agent-prompt.md가 5개 축별 특화 지침을 모두 포함하는지 확인
3. prompt.md가 에이전트 격리 원칙 (SOT 직접 접근 금지)을 명확히 명시하는지 확인
4. `phases/1-modules-core/index.json` 업데이트:
   - 성공 → `"status": "completed"`, `"summary": "phase-c-research 모듈 완성: 5축 병렬 에이전트 브리핑+prompt+examples"`
   - 3회 실패 → `"status": "error"` + error_message

## 금지사항

- **메인 Claude가 WebSearch를 직접 실행하는 절차를 쓰지 마라.** 반드시 서브에이전트에 위임. 이유: 컨텍스트 오염 방지 (ADR-006).
- **evidence_pack 외의 형식으로 에이전트가 반환하도록 허용하지 마라.** raw 검색 결과가 SOT에 들어가면 이후 Phase E에서 통계 날조 위험.
- **기존 테스트를 깨뜨리지 마라.**
