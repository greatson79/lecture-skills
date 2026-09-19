# lecture-design-v2-modular

주제·대상·강의시간 세 가지 입력으로 **8종 강의 패키지**(docx × 7 + pptx × 1)를 자동 생성하는 Cowork/Claude Code 스킬. 선택(opt-in)으로 NotebookLM 요약보고서·홍보 카드뉴스·SNS 문구도 생성한다. 시간 척추(Time Spine) 모델로 시간 초과를 구조적으로 방지하고, SOT(Single Source of Truth) 기반으로 모든 산출물 간 일관성을 보장한다.

비전문가 강사가 교안을 읽으며 진행하는 것만으로 전문가처럼 보일 수 있도록, 완전 낭독 스크립트·비유·Q&A 대응집·전환 문장을 포함한다.

## 최소 요건

- **Cowork** 또는 **Claude Code** 환경
- Python 3.10+ (`python-docx`, `python-pptx`, `pyyaml`)
- docx/pptx 생성을 위한 스킬 체이닝 지원

## 설치

1. `skill/` 폴더 전체를 Cowork 플러그인 경로에 복사:

   ```bash
   cp -r skill/ <TBD: Cowork 플러그인 경로>/lecture-design-v2-modular/
   ```

2. Python 의존성 설치:

   ```bash
   pip install python-docx python-pptx pyyaml
   ```

## 사용 방법

자연어로 트리거:

- "GA4 마케팅팀 대상 90분 워크숍 강의 만들어줘"
- "신입사원 대상 정보보안 교육 2시간짜리 설계해줘"
- "프롬프트 엔지니어링 세미나 60분 교안 작성해줘"

스킬이 8단계(인테이크 → 설계 → 리서치 → 시간 척추 → 콘텐츠 → 산출물 → 검증 → 전달)를 순서대로 실행하며, 4개 지점에서 사용자 확인을 요청한다.

## 산출물 경로

```
output/{YYYY-MM-slug}/
├── lecture-sot.yml   # SOT
├── 교안.docx
├── 큐시트.docx
├── qa-guide.docx
├── prep-guide.docx
├── 슬라이드.pptx
├── 핸드아웃.docx
├── 워크시트.docx
└── 복습과제.docx
```

## 문제 해결

| 증상 | 대응 |
|---|---|
| SOT 검증 실패 (YAML 파싱 에러) | `lecture-sot.yml`의 YAML 문법 확인. 마지막 정상 백업에서 복구 |
| Hard Rule 실패로 Phase G 통과 불가 | 실패 규칙 확인 후 해당 Phase 재실행 (SOT 자동 invalidate) |
| 산출물 파일 미생성 | `python-docx`, `python-pptx` 설치 확인. `output/` 폴더 쓰기 권한 확인 |
