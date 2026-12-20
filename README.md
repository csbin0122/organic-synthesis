# AI 유기합성 경로·조건·수율 예측 및 보고서 생성 스킬

물질 정보(화합물명, SMILES, 선택 이유 등)를 입력하면 AI 기반 역합성 경로·반응 조건·수율 예측 모델 6종을 실행하고, 트리 형식의 합성 경로 이미지(`fig1_route_tree.png`) 및 검증된 수치만을 근거로 한 보고서(`report/report.md`, `report/report.docx`, `report/report.pdf`)를 자동 작성하는 **Solar Pro 4 재현용 스킬 저장소**입니다.

## 재현성 테스트 명세 (OMX 등 자동 재현 기준)

| 항목 | 설정 값 |
| :--- | :--- |
| **보고서 작성 모델** | **Upstage Solar Pro 4** (`upstage/solar-pro4` / `solar-pro4`) |
| **추론 레벨 (`reasoning_effort`)** | **`medium`** |
| **기준 에이전트 하네스** | **OpenCode** (비교 검증 하네스: `Pi v1.10.0`, `Feynman`) |
| **스킬 파일** | `skill/synthesis-report/SKILL.md` |
| **수치 무결성 검증** | `python skill/synthesis-report/scripts/check_numbers.py --report report/report.md --dir results/aripiprazole` (`근거를 찾지 못한 수치 0개`) |

## 저장소 구조

```text
.
├── README.md
├── skill/
│   └── synthesis-report/
│       ├── SKILL.md                              # Solar Pro 4 (reasoning_effort: medium) 실행용 메인 스킬 지침서
│       └── scripts/
│           ├── run_aizynthfinder.py              # AiZynthFinder 역합성 경로 탐색 실행
│           ├── collect_aripiprazole.py           # 아리피프라졸 raw/ 출력 → summary.json, tables/*.csv
│           ├── collect_results.py                # 범용 raw/ 출력 → summary.json, tables/*.csv 취합
│           ├── make_figures.py                   # 합성 경로 트리(fig1_route_tree.png), 경로/조건/수율 그림 생성
│           ├── make_extra_figures.py             # fig1 조건·AE 주석 및 심화 Plot 4종(fig5~fig8) 생성
│           ├── draw_structures.py                # (보조) route_reactions.json 단독 트리/반응식 렌더링
│           ├── analyze_3d_sterics.py             # 다중 컨포머 3D 입체 접근성 정량 계산
│           ├── render_3d_cpk.py                  # 3D CPK 구조 렌더링 보조 스크립트
│           ├── check_numbers.py                  # report.md의 모든 수치가 results/<물질명>/에 있는지 검증
│           ├── md_to_docx.py                     # report.md → report.docx 변환
│           └── md_to_pdf.py                      # report.md → report.pdf (A4 학술 논문 스타일) 변환
├── templates/
│   └── harness_comparison_template.md            # 하네스별(OpenCode, Pi, Feynman) 실행 비교표 템플릿
├── results/
│   └── aripiprazole/                             # input.json, raw/, extra/, names.json, step_notes.md, failures.md, references.md, summary.json, tables/
└── report/                                       # 최종 제출용 보고서 (report.md, report.docx, report.pdf, figures/)
```

## 포함 모델 및 공식 저장소

| 구분 | 모델 | 저장소 |
| :--- | :--- | :--- |
| 합성 경로 | AiZynthFinder | https://github.com/MolecularAI/aizynthfinder |
| 합성 경로 | SynthEx | https://github.com/schwallergroup/synthex/tree/submission |
| 합성 조건 | ASKCOS v2 (`context_recommender`) | https://gitlab.com/mlpds_mit/askcosv2/context_recommender |
| 합성 조건 | Parrot | https://github.com/wangxr0526/Parrot |
| 수율 예측 | Yield-BERT (`rxn_yields`) | https://github.com/rxn4chemistry/rxn_yields |
| 수율 예측 | DRFP + XGBoost 회귀 | https://github.com/reymond-group/drfp |

## 재현 및 후처리 검증 명령

### 1. 후처리·그림 생성
```bash
python skill/synthesis-report/scripts/collect_aripiprazole.py
python skill/synthesis-report/scripts/make_figures.py --dir results/aripiprazole --out report/figures
python skill/synthesis-report/scripts/make_extra_figures.py --dir results/aripiprazole --out report/figures
```

### 2. Solar Pro 4 보고서 생성 (모델: `upstage/solar-pro4`, 추론 레벨: `medium`)
`opencode` 등 에이전트 하네스에서 모델을 **Solar Pro 4**(`upstage/solar-pro4`), 추론 레벨(`reasoning_effort`)을 **`medium`**으로 설정한 뒤 아래 프롬프트를 실행합니다.
> 기존 `report/report_*.md` 비교본은 읽지 말고, 오직 `skill/synthesis-report/SKILL.md`의 규칙과 `results/aripiprazole/`에 저장된 모든 데이터(`summary.json`, `tables/`, `names.json`, `step_notes.md`, `failures.md`, `references.md`, `extra/` 전체) 및 `report/figures/` 이미지를 근거로 `report/report.md`를 새로 작성해 줘.

### 3. 수치 무결성 검증 및 DOCX/PDF 변환
```bash
python skill/synthesis-report/scripts/check_numbers.py --report report/report.md --dir results/aripiprazole
python skill/synthesis-report/scripts/md_to_docx.py report/report.md report/report.docx
python skill/synthesis-report/scripts/md_to_pdf.py report/report.md report/report.pdf
```
