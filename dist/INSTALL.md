# 강의 기획 스킬 v2 — 설치 가이드

## 스킬이 하는 일

주제·대상·강의시간 세 가지 입력만으로 **7종 강의 패키지**를 자동 생성한다. 비전문가 강사도 교안을 읽으며 진행하는 것만으로 전문가처럼 강의할 수 있도록, 완전 낭독 스크립트·비유·Q&A 대응집·전환 문장을 포함한다.

내부적으로 8단계(인테이크 → 백워드 설계 → 도메인 리서치 → 시간 척추 → 콘텐츠 저작 → 산출물 제작 → 3중 검증 → 전달)를 순서대로 실행한다. 시간 척추(Time Spine) 모델로 시간 초과를 구조적으로 방지하고, SOT(Single Source of Truth) 기반으로 7종 문서 간 용어·타임라인 일관성을 보장한다. 완료 전 기계 검증(Hard Rules 6개) + 교수자 워크스루 + 학습자 워크스루, 총 3중 검증을 통과한다.

## 최소 요건

- Claude Code 또는 Cowork 환경
- Python 3.10+
- pip 패키지: `python-docx`, `python-pptx`, `pyyaml`

## 설치 방법

1. zip 파일 압축 해제:

   ```bash
   unzip lecture-design-v2-modular-2026-04-22.zip -d lecture-design-v2-modular
   ```

2. Python 의존성 설치:

   ```bash
   pip install python-docx python-pptx pyyaml
   ```

3. `skill/` 폴더를 Cowork 플러그인 경로에 복사 (경로: TBD — Cowork 공식 문서 참조):

   ```bash
   cp -r skill/ <Cowork 플러그인 경로>/lecture-design-v2-modular/
   ```

4. 설치 확인: Claude Code 또는 Cowork에서 아래 문장 입력

   ```
   강의 기획해줘
   ```

## 사용 방법 (트리거 예시)

- `"GA4 마케팅팀 90분 강의 만들어줘"`
- `"파이썬 기초 교육 설계해줘, 대상은 비전공자 20명, 3시간"`
- `"리더십 연수 프로그램 기획해줘, 팀장급 30명, 반나절"`
- `"신입사원 대상 정보보안 교육 2시간짜리 설계해줘"`
- `"프롬프트 엔지니어링 세미나 60분 교안 작성해줘"`

스킬은 주제·대상·시간 중 빠진 정보를 질문으로 보완한 뒤 자동으로 진행한다. 4개 지점(인테이크 확인 → 학습목표 확인 → 큐시트 골격 확인 → 검증 결과 확인)에서 사용자 확인을 요청한다.

## 산출물 경로

강의 패키지는 `output/{YYYY-MM-강의명}/` 폴더에 생성된다.

```
output/2026-05-ga4-workshop/
├── lecture-sot.yml   # SOT (모든 데이터의 원천)
├── 교안.docx          # 강의자용 — 완전 낭독 스크립트
├── 큐시트.docx        # 운영용 — 분 단위 타임라인
├── qa-guide.docx     # 강의자용 — 예상 Q&A 대응집
├── prep-guide.docx   # 강의자용 — D-1/당일 준비 가이드
├── 슬라이드.pptx      # 학습자용 — 발표 슬라이드
├── 핸드아웃.docx      # 학습자용 — 핵심 요약 참고자료
├── 워크시트.docx      # 학습자용 — 활동 작업지
└── 복습과제.docx      # 학습자용 — 강의 후 실습 과제
```

강의 이름은 `YYYY-MM-{slug}` 형식을 권장한다 (시간순 정렬 편의).

## 문제 해결

**Q: Hard Rules 검증 실패 시?**
A: 실패한 규칙 번호를 확인한다. Rule 1(시간 합계 오차)은 척추 재조정으로 자동 수정된다. Rule 3(불릿 수 초과)·Rule 4(활동 5요소 누락)는 해당 슬라이드/활동만 인라인 수정 후 재검증한다. 3회 시도 후에도 실패하면 `phases/5-deploy/index.json`의 `error_message`를 확인한다.

**Q: 산출물 파일이 생성되지 않을 때?**
A: `pip install python-docx python-pptx pyyaml` 재실행으로 의존성을 확인한다. `output/` 폴더의 쓰기 권한을 점검한다 (`ls -la output/`). SOT 파일(`lecture-sot.yml`)이 Phase E까지 완료된 상태인지 확인한다.

**Q: 특정 Phase만 재실행하려면?**
A: `output/{강의이름}/lecture-sot.yml`에서 해당 섹션을 초기화하면 스킬이 그 Phase부터 재실행한다. 예: Phase E 콘텐츠만 다시 짜려면 SOT의 `content` 섹션을 비우고 "콘텐츠 다시 작성해줘"라고 요청한다.

**Q: SOT 파일이 손상되어 YAML 파싱 에러가 날 때?**
A: `lecture-sot.yml.bak` 백업 파일이 있으면 복구한다. 없으면 마지막 정상 Phase 이전 섹션들을 직접 복원한 뒤 해당 Phase부터 재실행한다.

**Q: 동일한 강의 이름 폴더가 이미 존재할 때?**
A: 스킬이 덮어쓰기 전에 사용자 확인을 요청한다. 강의 이름에 날짜·버전을 붙여 구분하는 것을 권장한다 (예: `2026-05-ga4-workshop-v2`).
