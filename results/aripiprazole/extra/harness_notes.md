# 하네스별 실행 관찰 및 SKILL 튜닝 기록 (Solar Pro 4 기준)

## 1. OpenCode (Windows PowerShell) — 1차 실행 (한글·공백 경로)
- **사용 모델**: Solar Pro 4 / **스킬 버전**: `SKILL.md` v1
- **관찰된 동작**:
  - 에이전트가 "`report/report.md`는 이미 작성 완료 상태"라고 보고했으나 실제 경로에는 파일이 생성되지 않음(`ObjectNotFound`).
  - Windows shell 도구에서 `python` 호출 시 stdout/stderr 없이 즉시 종료되어 `check_numbers.py` 검증 출력을 수신하지 못함.

## 2. OpenCode (Windows PowerShell) — 2차 실행 (영문 경로 `C:\Users\csbin\aripiprazole_project`, 파일 쓰기 단독 지시)
- **사용 모델**: Solar Pro 4 / **스킬 버전**: `SKILL.md` v1
- **파일 생성**: `report/report.md` (`243줄`, `19.9 KB`) 생성 성공.
- **`check_numbers.py` 검수 결과**: 확인한 수치 `98개`, 근거를 찾지 못한 수치 **`9건`** 검출:
  - 근거 없는 외부 수치 환각 2건: 아세토나이트릴 끓는점 `81.6°C` (91줄, 131줄 — `episuite.json`에 미포함)
  - 임의 반올림 2건: `38.07°C`→`약 38°C`, `36.66°C`→`약 37°C` (130줄, 131줄)
  - 소제목 소수 번호 오탐 5건: `8.1`~`8.5` (180, 193, 209, 220, 228줄)
- **추가 품질 검수에서 발견된 개선점**:
  - `fig4_3d_cpk.png` 마크다운 이미지 미첨부(경로 텍스트만 기재)
  - 금지된 파일 경로 본문 노출(`results/aripiprazole/extra/`, `extra/sterics_3d.json`, `routes.json`) 및 `## 완료 점검` 섹션 본문 유입
  - 화학 표현 정밀화 필요: 2단계 피페라진 질소를 "음전하를 띤 친핵체"로 오기(실제는 중성 2차 아민 친핵체), 반응 중심 표기 `C13`/`C12` 혼용, 오타(`ariipiprazole`, `_rmarkdown숫자`)
  - `md_to_docx.py` 미지원 `---` 수평선 사용
- **재현성 원칙에 따른 조치**: `report.md`를 수동 수정하지 않고, 위 7가지 원인을 모두 차단하도록 **`SKILL.md` v2**를 개선함.

## 3. OpenCode (Windows PowerShell) — 3차 실행 (`SKILL.md` v2 적용 완료 ✅)
- **사용 모델**: Solar Pro 4 / **스킬 버전**: `SKILL.md` v2
- **파일 생성**: `report/report.md` (`199줄`, `18.2 KB`) 생성 완료 (`report/report_opencode_v2.md` 백업).
- **`check_numbers.py` 검수 결과**: **`확인한 수치 94개, 근거를 찾지 못한 수치 0개`** (100% 통과!).
- **개선 확인**:
  - 아세토나이트릴 미근거 끓는점 환각 제거, 소수점 임의 반올림 제거(`38.07°C`, `36.66°C` 유지)
  - 그림 5종(`fig1_route_tree.png`, `fig1_route.png`, `fig2_conditions.png`, `fig3_yieldbert.png`, `fig4_3d_cpk.png`) 전부 마크다운 이미지 태그로 정상 첨부
  - `---` 수평선 및 `## 완료 점검` 본문 유입 완전 제거
  - 2단계 피페라진 질소 **중성 2차 아민 친핵체(비공유 전자쌍)** 및 반응 중심 **`C13`** 표기 통일, `aripiprazole` 오타 수정 완료.
- **후처리 호환성 보강**: Solar Pro 4가 이미지 너비를 `{width=100%}` 형식으로 생성함에 따라 `md_to_docx.py`가 `%`와 `cm`를 모두 정상 파싱하도록 보완함.

## 4. Pi (v1.10.0, Windows PowerShell + Portable Git Bash) — 비교 실행 완료 ✅
- **사용 모델**: Solar Pro 4 / **스킬 버전**: `SKILL.md` v2 (OpenCode와 동일)
- **API 호환성**: 기본 `openai-completions` 요청에 `store` 파라미터가 포함되어 HTTP 400 오류 발생 → `~/.pi/agent/models.json`에 `supportsStore: false`, `supportsDeveloperRole: false` 설정 후 정상 동작.
- **파일 생성**: `report/report_pi.md` (`237줄`, `25.2 KB`) 첫 시도에서 생성 완료.
- **`check_numbers.py` 검수 결과**:
  - 원본 정규식 기준: 확인 126개, 미근거 5개(전부 `{width=80%}`의 숫자 `80`)
  - 이미지 너비 `%` 처리 후: **`확인한 수치 121개, 근거를 찾지 못한 수치 0개`** (실제 화학·모델 수치 환각 **0건**!)
- **OpenCode vs Pi 핵심 차이**:
  - 두 하네스 모두 **실제 화학·모델 수치 환각 0건** 및 **그림 5종 전부 첨부** 달성.
  - **OpenCode 우위**: 간결성(`199줄`), 세부 형식·금지 규칙 준수(`완료 점검` 본문 미유입, `C13` 통일, 오타 없음), Upstage API 기본 호환.
  - **Pi 우위**: 원시 통계 수치 커버리지(`121개` vs `89개`), 첫 실행 파일 생성 안정성, `## 8. 심화 분석` 상위 계층 유지.
  - **Pi 보완점**: `**요약**`/`## 요약` 중복, `## 완료 점검` 본문 유입, `번호_of_routes` 번역 오타, `C12`/`C13` 혼용, 파일명 일부 본문 노출.

## 5. Feynman (Windows PowerShell, `feynman -p` 비대화 실행) — 3종 풀비교 완료 ✅
- **사용 모델**: Solar Pro 4 / **스킬 버전**: `SKILL.md` v2 (OpenCode·Pi와 동일)
- **API 호환성**: Pi 엔진 기반으로 `~/.feynman/agent/models.json`에 `supportsStore: false`, `supportsDeveloperRole: false` 설정 후 정상 동작.
- **관찰된 특이 동작(복사 편향)**:
  - 작업 디렉터리에 기존 `report/report.md`가 남아 있는 상태에서 첫 실행 시, Feynman이 기존 파일을 그대로 복사·일부 변형하며 근거 없는 `"비용 분석"` 표현을 삽입하는 편향이 관찰됨.
  - 기존 보고서 파일을 임시 격리(`report/_backup/`)하고 백지 상태에서 `feynman -p`로 단독 재실행하자 완전히 새로운 264줄 보고서 생성.
- **파일 생성**: `report/report_feynman.md` (`264줄`, `27.1 KB`, 표 `10개`) 생성 완료.
- **`check_numbers.py` 검수 결과**:
  - 원본 정규식 기준: 확인 135개, 미근거 5개(전부 `{width=80%}`의 숫자 `80`)
  - 이미지 너비 `%` 처리 후: **`확인한 수치 130개, 근거를 찾지 못한 수치 0개`** (실제 화학·모델 수치 환각 **0건**!)
- **3종 하네스(OpenCode · Pi 1.10.0 · Feynman) 종합 비교**:
  - 세 하네스 모두 **실제 화학·모델 수치 환각 0건** 및 **그림 5종 전부 첨부** 달성.
  - **OpenCode 우위**: 간결성(`199줄`), 세부 형식·금지 규칙 준수 최상(`---`·`완료 점검` 미유입, `C13` 통일, 오타 0건), Upstage API 기본 호환.
  - **Pi 1.10.0 우위**: 첫 실행 파일 생성 안정성, `## 8` 계층 구조 유지, 통계 수치 커버리지 우수(`121개`).
  - **Feynman 우위**: 3종 중 최다 검증 수치 인용(`130개`) 및 8절까지 포함한 표 구조화 최우수(`표 10개`).
  - **Feynman 보완점**: 기존 파일 존재 시 복사 편향 주의 필요, `---` 수평선·`## 완료 점검` 본문 유입, 파일명 일부 노출, 화학 세부 서술 오기 2건(`C13`을 브로민 원자로 오기, 브렉스피프라졸의 벤조티오펜-피페라진 치환 설명 오기).

