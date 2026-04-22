이 프로젝트의 변경 사항을 리뷰하라.

먼저 다음 문서들을 읽어라:
- `/CLAUDE.md`
- `/docs/SKILL_DESIGN.md`
- `/docs/ARCHITECTURE.md`
- `/docs/ADR.md`

그런 다음 변경된 파일들을 확인하고, 아래 체크리스트로 검증하라.

## 체크리스트

1. **SOT 스키마 준수**: skill/sot/schema.yml이 정의한 구조를 변경/파생이 따르고 있는가?
2. **모듈 계약 일치**: 모든 skill/modules/*/README.md의 reads_sot/writes_sot 선언이 실제 모듈 내용과 일치하는가?
3. **SOT 우선 원칙**: 산출물(.docx, .pptx)을 SOT 우회하여 직접 수정한 흔적이 없는가?
4. **예시 동반 원칙**: 새로 추가된 모듈에 examples/가 존재하고 비어있지 않은가?
5. **디렉토리 구조 준수**: ARCHITECTURE.md 구조를 위반한 파일 배치가 없는가?
6. **CLAUDE.md CRITICAL 규칙**: CRITICAL로 표시된 3개 규칙을 위반하지 않았는가?
7. **AC 실행 가능성**: 새 step의 AC가 실제 실행 가능한 쉘 커맨드인가?
8. **가드레일 주입 가능성**: docs/*.md가 모순되거나 누락된 부분이 없는가?

## 검증 커맨드 실행

```bash
python3 scripts/validators/sot_validate.py skill/sot/schema.yml
python3 scripts/validators/md_lint.py skill/
python3 scripts/validators/verify_hard_rules.py skill/sot/example.yml
python3 scripts/validators/module_contract_check.py
python3 -m pytest scripts/validators/tests/ -v
```

## 출력 형식

| 항목 | 결과 | 비고 |
|------|------|------|
| SOT 스키마 준수 | ✅/❌ | {상세} |
| 모듈 계약 일치 | ✅/❌ | {상세} |
| SOT 우선 원칙 | ✅/❌ | {상세} |
| 예시 동반 원칙 | ✅/❌ | {상세} |
| 디렉토리 구조 | ✅/❌ | {상세} |
| CRITICAL 규칙 | ✅/❌ | {상세} |
| AC 실행 가능성 | ✅/❌ | {상세} |
| 검증 커맨드 | ✅/❌ | {상세} |

위반 사항이 있으면 수정 방안을 구체적으로 제시하라.
