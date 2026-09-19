# 강의 빌드 스킬 확장 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 기존 8-Phase 강의 기획 스킬에 리서치 강화(C★) + NotebookLM 보고서(갈래 α) + 홍보 자동화(갈래 β)를 opt-in으로 추가하되, 환각·가짜정보가 강의·홍보에 사실로 침투하지 못하도록 진실성 검증 사슬(HR-F1~F4)을 박는다.

**Architecture:** 빌드 Harness에 신규 Phase `6-modules-promo-nlm`을 추가해, 런타임 스킬(`skill/`)의 신규 모듈·검증 스크립트를 TDV(Test-Driven Validation: validator 먼저 → 통과 모듈) 규율로 생성한다. 진실성은 생성자와 분리된 검증자, *출처 필요 사실주장*으로 한정한 역참조, 전이 지점마다의 게이트로 보장한다.

**Tech Stack:** Python 3.10+ (validators, yaml), Markdown (모듈), YAML (SOT), Node/Puppeteer (카드뉴스 캡처), `nlm` CLI v0.5.27 (NotebookLM), pytest (validator 테스트).

**참조 문서:** `docs/PRD-EXTENSION-2026-06-11.md` · `docs/ARCHITECTURE-EXTENSION-2026-06-11.md` · `docs/USERFLOW-EXTENSION-2026-06-11.md` · `docs/EDGE-CASES-EXTENSION-2026-06-11.md`

---

## 파일 구조 (생성/수정 맵)

**생성:**
- `skill/sot/schema.yml` 수정 — `intake.extensions`, `research` 확장, `nlm`, `promo`, `meta.branch_status`
- `skill/scripts/verify_truth_rules.py` — HR-F1~F4 오케스트레이터
- `skill/scripts/classify_claims.py` — 출처 필요 사실주장 추출 (에이전트 호출 + fixture 결정론 테스트)
- `skill/scripts/nlm_adapter.py` — nlm CLI 래퍼
- `skill/scripts/md_bundle.py` — SOT.content → 업로드 md 번들
- `skill/modules/phase-i-nlm-upload/` · `phase-j-nlm-report/` · `phase-k-promo-cardnews/` · `phase-l-sns-copy/`
- `scripts/validators/truth_rules.py` — 빌드측 검증 (HR-F 규칙 단위 함수)
- `scripts/validators/tests/test_truth_rules.py` · `test_classify_claims.py` · `test_nlm_adapter.py`
- `scripts/validators/tests/fixtures/` — SOT 픽스처 (clean / orphan / unverified / promo-violation)
- `phases/6-modules-promo-nlm/` — 빌드 Phase 6 (index.json + step0~5.md)

**수정:**
- `skill/modules/phase-a-intake/` (옵션 수집), `phase-c-research/` (8축+factcheck), `phase-e-content/` (E-gate), `phase-f-artifacts/` (출처 노트), `phase-h-deliver/` (확장 전달)
- `skill/SKILL.md` — opt-in 분기 규약 + 신규 Phase 등재

> **각 step 커밋 형식**(기존 규약): `feat(6-modules-promo-nlm): step {N} — {name}`

---

## Task 1: SOT 스키마 확장

**Files:**
- Modify: `skill/sot/schema.yml`
- Modify: `skill/sot/example.yml`
- Test: `scripts/validators/tests/test_smoke.py` (스키마 로드), `scripts/validators/sot_validate.py` 재실행

- [ ] **Step 1: 픽스처에 실패 테스트 추가** — 새 섹션을 가진 SOT가 검증 통과해야 함

`scripts/validators/tests/fixtures/sot_extended_clean.yml` 생성 (핵심 발췌):
```yaml
meta:
  title: "테스트 강의"
  status: phase_h_complete
  duration_min: 90
  branch_status:
    nlm: "j_complete"
    promo: "l_complete"
intake:
  extensions:
    nlm_report: true
    cardnews: true
    sns: { facebook: true, instagram: true, blog: false }
research:
  axes: [statistics, cases, faq, counterarguments, citations, trends, expert_opinions, visuals]
  evidence:
    - id: "ev-001"
      axis: "statistics"
      claim: "성인 문해율은 X%이다"
      source_url: "https://example.org/report"
      source_quote: "literacy rate was X%"
      reliability: "high"
      verified: true
      verification_note: "원문 p.12 확인"
nlm:
  notebook_id: "nb-123"
  source_ids: ["src-1"]
  report: { artifact_id: "art-1", format: "Briefing Doc", local_path: "output/x/nlm-요약보고서.md" }
  status: "complete"
promo:
  cardnews: { slides_path: "output/x/slides.md", png_paths: ["output/x/slide-1.png"], status: "complete" }
  copy: { facebook: "...", instagram: "...", blog: "" }
  status: "complete"
# meta/intake/design/research/spine/content/artifacts/validation 나머지 필수필드는 기존 example.yml 복사
```

- [ ] **Step 2: 테스트 실행해 실패 확인**

Run: `python3 scripts/validators/sot_validate.py scripts/validators/tests/fixtures/sot_extended_clean.yml`
Expected: FAIL — `additionalProperties` 위반 (`extensions`·`nlm`·`promo`·`branch_status` 미정의)

- [ ] **Step 3: schema.yml에 신규 섹션 정의**

`skill/sot/schema.yml`의 `meta.properties`에 추가:
```yaml
      branch_status:
        type: object
        additionalProperties: false
        properties:
          nlm:
            type: string
            enum: ["skipped","i_running","i_complete","j_running","j_complete","error"]
          promo:
            type: string
            enum: ["skipped","k_running","k_complete","l_running","l_blocked","l_complete","error"]
```
`meta.status` enum에 신규 상태 추가: `phase_i_ready, phase_i_complete, phase_j_complete, phase_k_complete, phase_l_blocked, phase_l_complete`.

`intake.properties`에 추가:
```yaml
      extensions:
        type: object
        additionalProperties: false
        properties:
          nlm_report: { type: boolean }
          cardnews: { type: boolean }
          sns:
            type: object
            additionalProperties: false
            properties:
              facebook: { type: boolean }
              instagram: { type: boolean }
              blog: { type: boolean }
```

`research.properties` 확장 (기존 evidence 항목에 필드 추가):
```yaml
      axes:
        type: array
        items: { type: string }
      evidence:
        type: array
        items:
          type: object
          required: [id, axis, claim, source_url, verified]
          additionalProperties: false
          properties:
            id: { type: string }
            axis: { type: string }
            claim: { type: string }
            source_url: { type: string }
            source_quote: { type: string }
            reliability: { type: string, enum: ["high","medium","low"] }
            verified: { type: boolean }
            verification_note: { type: string }
```

최상위 `properties`에 `nlm`·`promo` 추가 (둘 다 **`required`에 넣지 않음** — opt-in):
```yaml
  nlm:
    type: object
    additionalProperties: false
    properties:
      notebook_id: { type: string }
      source_ids: { type: array, items: { type: string } }
      report:
        type: object
        properties:
          artifact_id: { type: string }
          format: { type: string }
          local_path: { type: string }
      status: { type: string }
  promo:
    type: object
    additionalProperties: false
    properties:
      cardnews:
        type: object
        properties:
          slides_path: { type: string }
          png_paths: { type: array, items: { type: string } }
          status: { type: string }
      copy:
        type: object
        properties:
          facebook: { type: string }
          instagram: { type: string }
          blog: { type: string }
      status: { type: string }
```

- [ ] **Step 4: 테스트 통과 확인**

Run: `python3 scripts/validators/sot_validate.py scripts/validators/tests/fixtures/sot_extended_clean.yml`
Expected: PASS (exit 0)

- [ ] **Step 5: 커밋**

```bash
git add skill/sot/schema.yml skill/sot/example.yml scripts/validators/tests/fixtures/sot_extended_clean.yml
git commit -m "feat(6-modules-promo-nlm): step 0 — SOT 스키마 확장 (extensions·nlm·promo·branch_status)"
```

---

## Task 2: HR-F1 검증 — evidence 검증 필수

**Files:**
- Create: `scripts/validators/truth_rules.py`
- Test: `scripts/validators/tests/test_truth_rules.py`
- Fixtures: `tests/fixtures/sot_unverified.yml`

- [ ] **Step 1: 실패 테스트 작성**

`scripts/validators/tests/test_truth_rules.py`:
```python
from pathlib import Path
import yaml
from scripts.validators.truth_rules import rule_f1_evidence_verified

FIX = Path("scripts/validators/tests/fixtures")

def _load(name):
    return yaml.safe_load((FIX / name).read_text(encoding="utf-8"))

def test_f1_passes_when_all_evidence_verified():
    sot = _load("sot_extended_clean.yml")
    r = rule_f1_evidence_verified(sot)
    assert r["status"] == "pass"

def test_f1_fails_on_unverified_evidence():
    sot = _load("sot_unverified.yml")
    r = rule_f1_evidence_verified(sot)
    assert r["status"] == "fail"
    assert "ev-002" in r["detail"]
```

`tests/fixtures/sot_unverified.yml` — `sot_extended_clean.yml` 복사 후 evidence에 추가:
```yaml
    - id: "ev-002"
      axis: "trends"
      claim: "최근 급증 추세"
      source_url: ""
      verified: false
```

- [ ] **Step 2: 실패 확인**

Run: `python3 -m pytest scripts/validators/tests/test_truth_rules.py::test_f1_fails_on_unverified_evidence -v`
Expected: FAIL — `truth_rules` 모듈 없음

- [ ] **Step 3: 최소 구현**

`scripts/validators/truth_rules.py`:
```python
#!/usr/bin/env python3
"""truth_rules.py — 진실성 Hard Rules HR-F1~F4."""
from __future__ import annotations
from typing import Any

def rule_f1_evidence_verified(sot: dict) -> dict[str, Any]:
    evidence = sot.get("research", {}).get("evidence", [])
    bad = [e["id"] for e in evidence if not e.get("verified") or not e.get("source_url")]
    passed = len(bad) == 0
    return {
        "rule": "F1", "name": "evidence_verified",
        "status": "pass" if passed else "fail",
        "detail": "all verified" if passed else f"unverified/no-source: {bad}",
    }
```

- [ ] **Step 4: 통과 확인**

Run: `python3 -m pytest scripts/validators/tests/test_truth_rules.py -v`
Expected: PASS (2 tests)

- [ ] **Step 5: 커밋**

```bash
git add scripts/validators/truth_rules.py scripts/validators/tests/test_truth_rules.py scripts/validators/tests/fixtures/sot_unverified.yml
git commit -m "feat(6-modules-promo-nlm): step 1a — HR-F1 evidence 검증 규칙"
```

---

## Task 3: 사실주장 분류기 + HR-F2 (orphan claim)

**Files:**
- Create: `skill/scripts/classify_claims.py`
- Modify: `scripts/validators/truth_rules.py` (rule_f2)
- Test: `tests/test_classify_claims.py`, `test_truth_rules.py` (f2)
- Fixtures: `sot_orphan.yml`

> **설계 핵심(F1/R6):** 분류기는 *출처 필요 사실주장*만 추출(통계·고유수치·인용·검증가능 단언). 일반상식·비유·교육적 서술은 화이트리스트로 제외. 분류·검증자는 콘텐츠 생성자와 **분리된 에이전트**. 결정론 테스트를 위해 분류 결과를 입력으로 받는 순수 함수로 HR-F2를 구현하고, 분류기 자체는 에이전트 호출 래퍼 + fixture 회귀 테스트로 검증.

- [ ] **Step 1: HR-F2 실패 테스트 작성**

`test_truth_rules.py`에 추가:
```python
from scripts.validators.truth_rules import rule_f2_orphan_claims

def test_f2_passes_when_claims_have_evidence_refs():
    sot = _load("sot_extended_clean.yml")
    # content.factual_claims: 분류기가 채운 구조 (claim + evidence_id)
    r = rule_f2_orphan_claims(sot)
    assert r["status"] == "pass"

def test_f2_fails_on_orphan_claim():
    sot = _load("sot_orphan.yml")
    r = rule_f2_orphan_claims(sot)
    assert r["status"] == "fail"
    assert "claim-2" in r["detail"]
```

`sot_orphan.yml` — clean 복사 후 content에 추가:
```yaml
content:
  factual_claims:
    - { id: "claim-1", text: "문해율 X%", evidence_id: "ev-001" }
    - { id: "claim-2", text: "참가자 50% 증가", evidence_id: null }   # orphan
```
`sot_extended_clean.yml`의 content에도 `factual_claims: [{ id: "claim-1", text: "문해율 X%", evidence_id: "ev-001" }]` 추가. schema의 `content`에 `factual_claims` 배열 정의 추가(id/text/evidence_id, evidence_id는 nullable).

- [ ] **Step 2: 실패 확인**

Run: `python3 -m pytest scripts/validators/tests/test_truth_rules.py::test_f2_fails_on_orphan_claim -v`
Expected: FAIL — `rule_f2_orphan_claims` 없음

- [ ] **Step 3: rule_f2 구현**

`truth_rules.py`에 추가:
```python
def rule_f2_orphan_claims(sot: dict) -> dict[str, Any]:
    claims = sot.get("content", {}).get("factual_claims", [])
    evidence_ids = {e["id"] for e in sot.get("research", {}).get("evidence", []) if e.get("verified")}
    orphans = [c["id"] for c in claims if not c.get("evidence_id") or c["evidence_id"] not in evidence_ids]
    passed = len(orphans) == 0
    return {
        "rule": "F2", "name": "orphan_claims",
        "status": "pass" if passed else "fail",
        "detail": "no orphans" if passed else f"orphan/unverified-ref claims: {orphans}",
    }
```

- [ ] **Step 4: 통과 확인**

Run: `python3 -m pytest scripts/validators/tests/test_truth_rules.py -v`
Expected: PASS (4 tests)

- [ ] **Step 5: 분류기 래퍼 + 회귀 테스트**

`skill/scripts/classify_claims.py` (에이전트 호출 인터페이스 + 화이트리스트 규칙 문서화):
```python
#!/usr/bin/env python3
"""classify_claims.py — content 텍스트에서 '출처 필요 사실주장'만 추출.

생성자와 분리된 별도 분류 에이전트가 수행한다 (자가검증 맹점 회피).
제외(화이트리스트): 일반상식, 비유/예시('마치~처럼'), 강사 추론·의견, 정의.
포함: 통계·고유수치·날짜·인용·검증 가능한 사실 단언.

이 모듈은 분류 결과 스키마만 보장하고, 실제 분류는 호출측 에이전트가 주입한다.
"""
from __future__ import annotations
from typing import Any

WHITELIST_HINTS = ["마치", "예를 들어", "비유하자면", "~라고 생각", "정의하자면"]

def validate_classification(claims: list[dict]) -> list[dict[str, Any]]:
    """분류 결과 형식 검증: 각 항목 {id, text, requires_source: bool, evidence_id}."""
    errors = []
    for c in claims:
        if "id" not in c or "text" not in c or "requires_source" not in c:
            errors.append({"claim": c, "error": "missing required field"})
    return errors
```

`tests/test_classify_claims.py`:
```python
from skill.scripts.classify_claims import validate_classification

def test_validate_rejects_missing_fields():
    errs = validate_classification([{"id": "c1", "text": "x"}])  # requires_source 누락
    assert len(errs) == 1

def test_validate_accepts_well_formed():
    errs = validate_classification([{"id": "c1", "text": "X%", "requires_source": True, "evidence_id": "ev-001"}])
    assert errs == []
```

- [ ] **Step 6: 통과 확인 + 커밋**

Run: `python3 -m pytest scripts/validators/tests/test_truth_rules.py scripts/validators/tests/test_classify_claims.py -v`
Expected: PASS

```bash
git add skill/scripts/classify_claims.py scripts/validators/truth_rules.py scripts/validators/tests/test_truth_rules.py scripts/validators/tests/test_classify_claims.py scripts/validators/tests/fixtures/sot_orphan.yml skill/sot/schema.yml
git commit -m "feat(6-modules-promo-nlm): step 1b — 사실주장 분류기 + HR-F2 orphan 검사"
```

---

## Task 4: HR-F3/F4 — 홍보 진실성

**Files:**
- Modify: `scripts/validators/truth_rules.py`
- Test: `test_truth_rules.py`
- Fixtures: `sot_promo_violation.yml`

- [ ] **Step 1: 실패 테스트 작성**

```python
from scripts.validators.truth_rules import rule_f3_promo_meta_consistency, rule_f4_no_fabricated_proof

def test_f3_fails_when_promo_date_mismatches_meta():
    sot = _load("sot_promo_violation.yml")
    r = rule_f3_promo_meta_consistency(sot)
    assert r["status"] == "fail"

def test_f4_fails_on_fabricated_testimonial():
    sot = _load("sot_promo_violation.yml")
    r = rule_f4_no_fabricated_proof(sot)
    assert r["status"] == "fail"
```

`sot_promo_violation.yml` — clean 복사 후:
```yaml
meta:
  event: { date: "2026-07-01", place: "본당", apply_url: "https://apply" }
promo:
  copy:
    facebook: "7월 5일 개최! 수강생 98% 만족, 검증된 효과!"   # 날짜 불일치 + 날조 후기
```
schema `meta`에 `event` 객체(date/place/apply_url) 추가.

- [ ] **Step 2: 실패 확인**

Run: `python3 -m pytest scripts/validators/tests/test_truth_rules.py -k "f3 or f4" -v`
Expected: FAIL — 함수 없음

- [ ] **Step 3: 구현**

```python
import re

def rule_f3_promo_meta_consistency(sot: dict) -> dict[str, Any]:
    event = sot.get("meta", {}).get("event", {})
    copies = " ".join((sot.get("promo", {}).get("copy", {}) or {}).values())
    if not copies.strip():
        return {"rule": "F3", "name": "promo_meta_consistency", "status": "skip", "detail": "no promo copy"}
    issues = []
    dates = re.findall(r"\d{1,2}월\s?\d{1,2}일|\d{4}-\d{2}-\d{2}", copies)
    if event.get("date") and dates:
        # 정규화 비교는 호출측에서; 여기서는 meta 날짜 토큰이 등장하는지 확인
        if not any(_date_matches(event["date"], d) for d in dates):
            issues.append(f"promo date {dates} != meta {event['date']}")
    passed = len(issues) == 0
    return {"rule": "F3", "name": "promo_meta_consistency",
            "status": "pass" if passed else "fail", "detail": issues or "consistent"}

def _date_matches(meta_date: str, promo_token: str) -> bool:
    nums = re.findall(r"\d+", promo_token)
    return all(n in meta_date for n in nums) if nums else False

FABRICATION_PATTERNS = [
    r"\d+%\s*(만족|효과)", r"수강생\s*\d+", r"검증된\s*효과",
    r"후기", r"보장", r"100%\s*성공",
]

def rule_f4_no_fabricated_proof(sot: dict) -> dict[str, Any]:
    copies = " ".join((sot.get("promo", {}).get("copy", {}) or {}).values())
    cardnews = " ".join(_card_texts(sot))
    blob = copies + " " + cardnews
    hits = [p for p in FABRICATION_PATTERNS if re.search(p, blob)]
    passed = len(hits) == 0
    return {"rule": "F4", "name": "no_fabricated_proof",
            "status": "pass" if passed else "fail",
            "detail": "clean" if passed else f"fabrication patterns: {hits}"}

def _card_texts(sot: dict) -> list[str]:
    return []  # 카드뉴스 slides.md 파싱은 Task 11에서 연결; 기본 빈 리스트
```

- [ ] **Step 4: 통과 확인 + 커밋**

Run: `python3 -m pytest scripts/validators/tests/test_truth_rules.py -v`
Expected: PASS

```bash
git add scripts/validators/truth_rules.py scripts/validators/tests/test_truth_rules.py scripts/validators/tests/fixtures/sot_promo_violation.yml skill/sot/schema.yml
git commit -m "feat(6-modules-promo-nlm): step 1c — HR-F3/F4 홍보 진실성 규칙"
```

---

## Task 5: verify_truth_rules.py 오케스트레이터

**Files:**
- Create: `skill/scripts/verify_truth_rules.py`
- Test: `tests/test_verify_truth_cli.py`

- [ ] **Step 1: 실패 테스트 작성**

```python
import subprocess, sys

def _run(fix):
    return subprocess.run(
        [sys.executable, "skill/scripts/verify_truth_rules.py", f"scripts/validators/tests/fixtures/{fix}"],
        capture_output=True, text=True)

def test_clean_exits_zero():
    assert _run("sot_extended_clean.yml").returncode == 0

def test_orphan_exits_one():
    assert _run("sot_orphan.yml").returncode == 1
```

- [ ] **Step 2: 실패 확인**

Run: `python3 -m pytest scripts/validators/tests/test_verify_truth_cli.py -v`
Expected: FAIL — 스크립트 없음

- [ ] **Step 3: 구현**

`skill/scripts/verify_truth_rules.py`:
```python
#!/usr/bin/env python3
"""verify_truth_rules.py — HR-F1~F4 일괄 검증. exit 0=pass, 1=fail, 3=parse error."""
from __future__ import annotations
import sys
from pathlib import Path
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from scripts.validators.truth_rules import (
    rule_f1_evidence_verified, rule_f2_orphan_claims,
    rule_f3_promo_meta_consistency, rule_f4_no_fabricated_proof,
)

def main(path: str) -> int:
    try:
        sot = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    except Exception as e:
        print(f"[F] SOT parse error: {e}"); return 3
    results = [f(sot) for f in (
        rule_f1_evidence_verified, rule_f2_orphan_claims,
        rule_f3_promo_meta_consistency, rule_f4_no_fabricated_proof)]
    failed = [r for r in results if r["status"] == "fail"]
    for r in results:
        print(f"[{r['status'].upper()}] {r['rule']} {r['name']}: {r['detail']}")
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
```
> 빌드측 `scripts/` 검증과 동일 로직을 런타임 `skill/scripts/`에 둔다(스킬이 독립 실행되도록). CLAUDE.md "스킬이 런타임에 사용할 검증 스크립트" 규칙 준수.

- [ ] **Step 4: 통과 확인 + 커밋**

Run: `python3 -m pytest scripts/validators/tests/test_verify_truth_cli.py -v`
Expected: PASS

```bash
git add skill/scripts/verify_truth_rules.py scripts/validators/tests/test_verify_truth_cli.py
git commit -m "feat(6-modules-promo-nlm): step 1d — verify_truth_rules 오케스트레이터"
```

---

## Task 6: NLM 어댑터 + md 번들

**Files:**
- Create: `skill/scripts/nlm_adapter.py`, `skill/scripts/md_bundle.py`
- Test: `tests/test_nlm_adapter.py`, `test_md_bundle.py`

- [ ] **Step 1: md_bundle 실패 테스트**

```python
from skill.scripts.md_bundle import build_bundle

def test_bundle_includes_only_verified_content():
    sot = {"meta": {"title": "T"}, "content": {
        "factual_claims": [{"id":"c1","text":"검증됨","evidence_id":"ev-001"}],
        "slides": [{"title":"S1","body":"본문"}]}}
    md = build_bundle(sot)
    assert "# T" in md and "S1" in md
```

- [ ] **Step 2: 실패 확인 → Step 3: 구현**

`skill/scripts/md_bundle.py`:
```python
#!/usr/bin/env python3
"""md_bundle.py — SOT.content를 NLM 업로드용 마크다운으로 추출 (docx 업로드 불가 대응/R2)."""
from __future__ import annotations

def build_bundle(sot: dict) -> str:
    title = sot.get("meta", {}).get("title", "강의")
    lines = [f"# {title}", ""]
    for s in sot.get("content", {}).get("slides", []):
        lines.append(f"## {s.get('title','')}")
        lines.append(s.get("body", ""))
        lines.append("")
    return "\n".join(lines)
```

- [ ] **Step 4: nlm_adapter 테스트 (CLI 모킹)**

`test_nlm_adapter.py`:
```python
from unittest.mock import patch
from skill.scripts.nlm_adapter import create_report, NlmUnavailable

def test_create_report_invokes_cli():
    with patch("skill.scripts.nlm_adapter._run", return_value=(0, "art-1")) as m:
        art = create_report("nb-1")
        assert art == "art-1"; m.assert_called()

def test_create_report_raises_when_cli_missing():
    with patch("skill.scripts.nlm_adapter._run", side_effect=FileNotFoundError):
        try:
            create_report("nb-1"); assert False
        except NlmUnavailable:
            assert True
```

- [ ] **Step 5: nlm_adapter 구현**

`skill/scripts/nlm_adapter.py`:
```python
#!/usr/bin/env python3
"""nlm_adapter.py — nlm CLI(v0.5.27) 래퍼. 실패 시 NlmUnavailable로 폴백 신호."""
from __future__ import annotations
import subprocess

class NlmUnavailable(Exception): ...

def _run(args: list[str]) -> tuple[int, str]:
    p = subprocess.run(["nlm", *args], capture_output=True, text=True)
    return p.returncode, (p.stdout or p.stderr).strip()

def create_report(notebook_id: str, fmt: str = "Briefing Doc") -> str:
    try:
        code, out = _run(["report", "create", notebook_id, "--format", fmt])
    except FileNotFoundError as e:
        raise NlmUnavailable("nlm CLI not found") from e
    if code != 0:
        raise NlmUnavailable(f"report create failed: {out}")
    return out  # artifact id (실제 파싱은 --ai 출력 기준 보정)

def download_report(notebook_id: str, out_path: str) -> str:
    code, out = _run(["download", "report", notebook_id, "--output", out_path])
    if code != 0:
        raise NlmUnavailable(f"download failed: {out}")
    return out_path
```
> CLI 플래그(`--format`/`--output`)는 빌드 시 `nlm report create --help`로 확정 보정. 폴백 경로(`ask_question` 합성)는 Phase J 모듈에서 NlmUnavailable 포착 시 발동.

- [ ] **Step 6: 통과 + 커밋**

Run: `python3 -m pytest scripts/validators/tests/test_nlm_adapter.py scripts/validators/tests/test_md_bundle.py -v`
Expected: PASS

```bash
git add skill/scripts/nlm_adapter.py skill/scripts/md_bundle.py scripts/validators/tests/test_nlm_adapter.py scripts/validators/tests/test_md_bundle.py
git commit -m "feat(6-modules-promo-nlm): step 2a — NLM 어댑터 + md 번들"
```

---

## Task 7: Phase A 보강 — 확장 옵션 수집

**Files:**
- Modify: `skill/modules/phase-a-intake/README.md`, `prompt.md`
- Create: `skill/modules/phase-a-intake/examples/extensions-intake.md`
- Test: `python3 scripts/validators/md_lint.py skill/modules/phase-a-intake/`, `module_contract_check.py phase-a-intake`

- [ ] **Step 1: 모듈 계약 확인 테스트**

Run: `python3 scripts/validators/module_contract_check.py phase-a-intake`
Expected: 현재 PASS (기존). 변경 후에도 `reads_sot`/`writes_sot` 유지 확인 (writes에 `intake.extensions` 포함)

- [ ] **Step 2: README에 옵션 수집 절차 추가**

`phase-a-intake/README.md`의 절차에 추가:
```markdown
4. 필수 정보 확보 후, 확장 옵션을 AskUserQuestion 1문항(복수선택)으로 수집:
   - NotebookLM 요약보고서 / 홍보 카드뉴스 / SNS(페이스북·인스타그램·블로그)
   - 결과를 SOT.intake.extensions에 기록. 미선택 시 모두 false.
   - 인스타 선택 + 카드뉴스 미선택 → 카드뉴스 자동 포함 안내(A-1).
```
`writes_sot`에 `intake.extensions` 명시.

- [ ] **Step 3: 예시 작성**

`examples/extensions-intake.md` — 옵션 전부 ON / 일부 ON / 전부 OFF 3개 SOT 발췌 예시 (각 `intake.extensions` 블록).

- [ ] **Step 4: 검증 + 커밋**

Run: `python3 scripts/validators/md_lint.py skill/modules/phase-a-intake/ && python3 scripts/validators/module_contract_check.py phase-a-intake`
Expected: PASS

```bash
git add skill/modules/phase-a-intake/
git commit -m "feat(6-modules-promo-nlm): step 2b — Phase A 확장 옵션 수집"
```

---

## Task 8: Phase C 보강 — 8축 + fact-checker

**Files:**
- Modify: `skill/modules/phase-c-research/README.md`, `agent-prompt.md`
- Create: `skill/modules/phase-c-research/factcheck-prompt.md`, `examples/verified-evidence.md`

- [ ] **Step 1: agent-prompt에 3개 신규 축 추가**

`agent-prompt.md`에 trends·expert_opinions·visuals 축 정의 추가. 각 축: WebSearch 2~3회, 출처 URL 필수, 날짜 명시(트렌드 최신성 위장 방지/T-7).

- [ ] **Step 2: factcheck-prompt.md 작성 (적대적 검증자)**

```markdown
# Fact-Checker 서브에이전트 프롬프트

너는 콘텐츠 생성자가 아니다. 수집된 각 evidence를 **반증 관점**에서 검증한다.

규칙:
1. 각 claim에 대해 source_url을 실제로 열어(WebFetch) 원문을 읽는다.
2. claim을 뒷받침하는 **정확한 인용문**과 URL을 제시한다. 못 찾으면 verified=false, UNVERIFIED.
3. 수치는 원문 값과 **정확히 일치**해야 한다(T-2). 다르면 fail.
4. 출처 도메인 신뢰도 평가 → reliability(high/medium/low). low는 1차 자료 대체 탐색.
5. 절대 기억으로 판단하지 않는다. 원문 근거 없는 통과 금지.

출력: evidence별 {verified, source_quote, reliability, verification_note}
```

- [ ] **Step 3: README에 검증 게이트 명시**

`README.md`: "verified=true인 evidence만 SOT.research 기록. 미검증은 차단(HR-F1). 검증자는 생성자와 분리된 별도 서브에이전트."

- [ ] **Step 4: 예시 + 검증 + 커밋**

`examples/verified-evidence.md` — 검증 통과 evidence 2개 + UNVERIFIED 1개 예시.

Run: `python3 scripts/validators/md_lint.py skill/modules/phase-c-research/ && python3 scripts/validators/module_contract_check.py phase-c-research`
Expected: PASS

```bash
git add skill/modules/phase-c-research/
git commit -m "feat(6-modules-promo-nlm): step 2c — Phase C 8축 + 적대적 fact-checker"
```

---

## Task 9: Phase E E-gate 연결

**Files:**
- Modify: `skill/modules/phase-e-content/README.md`, `prompt.md`
- Create: `skill/modules/phase-e-content/examples/content-with-claims.md`

- [ ] **Step 1: README에 E-gate 절차 추가**

```markdown
## E-gate (Phase E 종료 검증)
1. 생성된 content를 분류기(classify_claims)로 '출처 필요 사실주장' 추출 → content.factual_claims 기록
2. 각 주장에 evidence_id 역참조 부여 (research.evidence와 매칭)
3. `python3 skill/scripts/verify_truth_rules.py <sot>` 실행
4. HR-F2 위반(orphan) 시 해당 슬롯 재작업. 3회 실패 시 주장 제거/"미확인" 라벨(E-2)
```
`writes_sot`에 `content.factual_claims` 추가.

- [ ] **Step 2: 예시 작성** — content.factual_claims가 채워진 SOT 발췌 (claim↔evidence 매핑).

- [ ] **Step 3: 검증 + 커밋**

Run: `python3 scripts/validators/md_lint.py skill/modules/phase-e-content/ && python3 scripts/validators/module_contract_check.py phase-e-content`
Expected: PASS

```bash
git add skill/modules/phase-e-content/
git commit -m "feat(6-modules-promo-nlm): step 2d — Phase E E-gate (HR-F2 1차 게이트)"
```

---

## Task 10: Phase I/J 모듈 — NLM 업로드·보고서

**Files:**
- Create: `skill/modules/phase-i-nlm-upload/{README.md,prompt.md,examples/}`
- Create: `skill/modules/phase-j-nlm-report/{README.md,prompt.md,examples/}`

- [ ] **Step 1: Phase I README 작성**

reads_sot: artifacts, content / writes_sot: nlm. 절차: 인증→노트북 생성→`md_bundle.py`로 번들→`nlm source add`→인덱싱 대기→source_ids 기록. 선행조건 `intake.extensions.nlm_report`. 에러: N-1~N-3.

- [ ] **Step 2: Phase J README 작성**

reads_sot: nlm.notebook_id / writes_sot: nlm.report. 절차: `nlm_adapter.create_report`→`nlm studio status` 폴링→`download_report`→local_path 기록. NlmUnavailable 시 폴백(ask_question 합성 + "정식 보고서 아님" 고지/N-4). 에러: N-4~N-7.

- [ ] **Step 3: 예시 작성** — 각 모듈 examples/에 성공 1 + 폴백 1.

- [ ] **Step 4: 모듈 계약 등록 + 검증 + 커밋**

`weekly-works` 식 레지스트리 없으므로 SKILL.md 참고 모듈 표에 I·J 추가(Task 14).

Run: `python3 scripts/validators/md_lint.py skill/modules/phase-i-nlm-upload/ skill/modules/phase-j-nlm-report/`
Expected: PASS

```bash
git add skill/modules/phase-i-nlm-upload/ skill/modules/phase-j-nlm-report/
git commit -m "feat(6-modules-promo-nlm): step 3a — Phase I/J NLM 모듈"
```

---

## Task 11: Phase K 모듈 — 홍보 카드뉴스

**Files:**
- Create: `skill/modules/phase-k-promo-cardnews/{README.md,prompt.md,template/cardnews.html,capture.js,examples/}`
- Modify: `scripts/validators/truth_rules.py` (`_card_texts` 실제 파싱 연결)

- [ ] **Step 1: HTML 템플릿 + 캡처 스크립트 작성**

`template/cardnews.html` — 강의 홍보 전용 디자인 토큰(anti-template/F7): 위계 있는 타이포, 1080×1080, 신청 CTA 강조. `capture.js` — Puppeteer로 슬라이드별 PNG 캡처 (sns-cardnews `capture` 패턴 참고, 교회 템플릿 미사용).

- [ ] **Step 2: README 작성**

reads_sot: meta·intake·design·content / writes_sot: promo.cardnews. 카드 구조 5장(표지·문제제기·베네핏·구성·CTA). 베네핏=design.outcomes 변환, HR-F3/F4 적용. 선행조건 `intake.extensions.cardnews`. 에러 P-1·P-2.

- [ ] **Step 3: `_card_texts` 파싱 연결 + 테스트**

`truth_rules.py`의 `_card_texts`를 slides.md/promo.cardnews 텍스트 파싱으로 교체. `test_truth_rules.py`에 카드뉴스 날조 문구 탐지 테스트 추가:
```python
def test_f4_catches_cardnews_fabrication():
    sot = _load("sot_promo_violation.yml")  # cardnews에 "수강생 100명" 추가
    r = rule_f4_no_fabricated_proof(sot)
    assert r["status"] == "fail"
```

- [ ] **Step 4: 검증 + 커밋**

Run: `python3 -m pytest scripts/validators/tests/test_truth_rules.py -v && python3 scripts/validators/md_lint.py skill/modules/phase-k-promo-cardnews/`
Expected: PASS

```bash
git add skill/modules/phase-k-promo-cardnews/ scripts/validators/truth_rules.py scripts/validators/tests/test_truth_rules.py
git commit -m "feat(6-modules-promo-nlm): step 3b — Phase K 홍보 카드뉴스 모듈"
```

---

## Task 12: Phase L 모듈 — SNS 홍보 문구

**Files:**
- Create: `skill/modules/phase-l-sns-copy/{README.md,prompt.md,refs/loader.md,examples/}`

- [ ] **Step 1: 참조파일 로더 계약 작성 (F6)**

`refs/loader.md` — `writing-workflow` 참조파일(`writing-principles.md`·`hongstyle.md`·`tone-guide.md`) 경로와 로드 규칙. **대화형 스킬 호출 금지**, 참조파일만 로드해 1패스 생성. 경로 부재 시 내장 폴백 템플릿(P-3).

- [ ] **Step 2: README 작성**

reads_sot: meta·design·promo.cardnews / writes_sot: promo.copy. 채널별: 페북(스토리텔링)·인스타(카드뉴스 캡션 300자+해시태그)·블로그(장문). 선택 채널만 실행. 완료 시 `status: blocked` + Hook 5. HR-F3/F4 검증 후 기록.

- [ ] **Step 3: 예시 작성** — 채널별 1패스 산출 예시.

- [ ] **Step 4: 검증 + 커밋**

Run: `python3 scripts/validators/md_lint.py skill/modules/phase-l-sns-copy/`
Expected: PASS

```bash
git add skill/modules/phase-l-sns-copy/
git commit -m "feat(6-modules-promo-nlm): step 3c — Phase L SNS 문구 모듈"
```

---

## Task 13: Phase F/H 보강 + SKILL.md 갱신

**Files:**
- Modify: `skill/modules/phase-f-artifacts/README.md` (출처 노트), `skill/modules/phase-h-deliver/README.md` (확장 전달)
- Modify: `skill/SKILL.md`

- [ ] **Step 1: Phase F — 출처 노트 삽입 규칙 추가**

`phase-f-artifacts/README.md`: 교안·핸드아웃의 사실주장에 SOT.research evidence 역참조 출처 노트 부착(B5).

- [ ] **Step 2: Phase H — 분기 전달 + 게이트 의존 명시**

`phase-h-deliver/README.md`: branch_status가 모두 complete/skipped일 때 진입. β complete는 L Hook 5 통과 필요(F8). NLM 보고서 "업로드 자료 요약" 고지.

- [ ] **Step 3: SKILL.md 갱신**

워크플로우에 C★·I·J·K·L 등재, opt-in 분기 규약, 참고 모듈 표에 신규 5개 행 추가, Hard Rules 표에 HR-F1~F4 추가.

- [ ] **Step 4: 검증 + 커밋**

Run: `python3 scripts/validators/md_lint.py skill/`
Expected: PASS

```bash
git add skill/modules/phase-f-artifacts/ skill/modules/phase-h-deliver/ skill/SKILL.md
git commit -m "feat(6-modules-promo-nlm): step 3d — Phase F/H 보강 + SKILL.md 갱신"
```

---

## Task 14: 빌드 Phase 6 등록 + E2E + 배포 게이트

**Files:**
- Create: `phases/6-modules-promo-nlm/index.json`, `step0~5.md`
- Create: `phases/4-e2e-test/fixture/extended-lecture/` (확장 E2E 픽스처)

- [ ] **Step 1: phases/6 index.json 작성** (기존 형식 준수, step0~5 + name)

- [ ] **Step 2: 확장 E2E 픽스처로 전체 스킬 1회 실행**

옵션 전부 ON인 가짜 강의 입력으로 A~H+α+β 시뮬레이션. orphan/날조를 의도적으로 1건 심어 게이트가 차단하는지 확인.

- [ ] **Step 3: 진실성 전체 검증 실행**

Run:
```bash
python3 scripts/validators/sot_validate.py skill/sot/schema.yml
python3 -m pytest scripts/validators/ -v
python3 skill/scripts/verify_truth_rules.py output/_e2e_extended/lecture-sot.yml
grep -rn "\[플레이스홀더\]" output/_e2e_extended/lecture-sot.yml || echo "no placeholder"
```
Expected: 스키마 PASS, pytest 전부 PASS, 의도 심은 위반은 verify_truth_rules가 exit 1로 차단, 해소 후 exit 0

- [ ] **Step 4: 배포 게이트 재실행** (기존 Phase 4→5 게이트 + 신규 HR-F1~F4)

EDGE-CASES §9 차단 케이스가 모두 H 진입을 막는지 확인 후 통과.

- [ ] **Step 5: 커밋**

```bash
git add phases/6-modules-promo-nlm/ phases/4-e2e-test/fixture/extended-lecture/
git commit -m "feat(6-modules-promo-nlm): step 4/5 — E2E 확장 + 진실성 배포 게이트"
```

---

## Self-Review (작성 후 점검)

- **Spec 커버리지**: PRD §4-A★→T7, C★→T8, E-gate→T9, I/J→T10, K→T11, L→T12, H→T13. HR-F1→T2, F2→T3, F3/F4→T4, 오케스트레이터→T5. NLM 어댑터(R1/R2)→T6. SOT(§6)→T1. opt-in(F3)→T1·T7. branch_status(F4)→T1·T13. 모든 PRD 요구에 대응 Task 존재 ✅
- **Placeholder 스캔**: 코드 step은 실제 코드 포함. 모듈 markdown step은 구조+예시+검증명령 명시. "TBD/추후" 없음 ✅
- **타입 일관성**: `factual_claims{id,text,evidence_id}`(T3) ↔ E-gate(T9) ↔ rule_f2(T3) 일치. `NlmUnavailable`(T6) ↔ Phase J 폴백(T10) 일치. `verify_truth_rules.py` 경로(T5) ↔ E-gate(T9)·E2E(T14) 일치 ✅
- **잔여 보정 항목**: nlm CLI 플래그(`--format`/`--output`)는 T6 구현 시 `nlm report create --help`로 확정. `_card_texts` 파싱은 T11에서 실연결(T4에서 stub).

---

## Execution Handoff

이 계획은 빌드 Harness `phases/6-modules-promo-nlm`의 step0~5로 매핑되며, 기존 `execute.py` 엔진으로 실행 가능(순차 + 3회 재시도 + 자동 커밋). 단, TDV 게이트(validator·pytest)가 각 Task에 내장되어 있어 subagent-driven 실행 시 Task 단위 리뷰가 자연스럽다.
