---
name: synthesis-report
description: 물질 이름과 SMILES가 주어지면 합성 경로(AiZynthFinder, SyntheX)·반응 조건(ASKCOS, Parrot)·수율(Yield-BERT, DRFP) 예측 모델을 실행하고, 그 결과만 근거로 합성 트리(Tree) 등 구조 이미지가 들어간 한국어 합성 보고서(20쪽 이하, report.md / report.docx)를 작성한다. 약물의 합성 경로 예측, 조건·수율 모델 결과 정리, 합성 보고서 작성이 필요할 때 사용한다.
model: upstage/solar-pro4
reasoning_effort: medium
---

# 실행 환경 및 재현성 명세

제출 보고서와 동일한 조건으로 재현성 테스트(OMX 등)를 수행할 때 아래 설정을 기준으로 사용한다.

| 항목 | 기준 설정 |
|---|---|
| 보고서 작성 모델 | **Upstage Solar Pro 4** (`upstage/solar-pro4` / `solar-pro4`) |
| 추론 레벨 (`reasoning_effort`) | **`medium`** |
| 기준 에이전트 하네스 | **OpenCode** (동일 스킬 비교 하네스: Pi v1.10.0, Feynman) |
| 입력 데이터 디렉터리 | `results/<영문 소문자 이름>/` (`summary.json`, `tables/`, `names.json`, `step_notes.md`, `failures.md`, `references.md`, `extra/`) |
| 재현 시 주의사항 | 기존 `report/report_*.md` 비교본을 참조하지 않고, 오직 본 `SKILL.md`와 `results/<이름>/` 원본 데이터 및 `report/figures/` 이미지만 근거로 `report/report.md`를 신규 작성한다. |

# 입력

사용자가 주는 물질 정보:

| 항목 | 필수 | 예 |
|---|---|---|
| 물질 이름 | 필수 | 프로프라놀롤 (propranolol) |
| SMILES | 필수 | `CC(C)NCC(O)COc1cccc2ccccc12` |
| 선택 이유 메모 | 선택 | 있으면 보고서 1절에 쓴다 |

SMILES를 RDKit로 읽지 못하거나 이름과 구조가 맞지 않으면 작업을 멈추고 사용자에게 알린다.

# 작업 폴더

```text
results/<영문 소문자 이름>/
  input.json            입력 (name, name_ko, smiles)
  raw/                  모델 원본 출력. 만든 뒤에는 고치지 않는다
  names.json            화합물·반응 유형 이름. 검증된 이름만 넣는다
  step_notes.md         단계별 반응 설명. 코드로 검증한 내용만 쓴다
  failures.md           실패·중단·한계 요약
  references.md         검증된 참고문헌 목록 (`[1]`~`[12]`)
  extra/                가산점 분석(EPI Suite, MOPAC, 3D CPK, 유도체 확장, 원자 경제성, 하네스 비교) 수치 JSON/MD
  summary.json, tables/ skill/synthesis-report/scripts/collect_results.py 가 만든다
report/
  report.md, report.docx, report.pdf, figures/
```

# 절차

> **기존 결과 재현 모드**: `results/<이름>/` (예: `results/aripiprazole/`)에 이미 산출물이 존재하면 1~8단계 모델 재실행 없이 해당 디렉터리의 원본 데이터(`summary.json`, `tables/`, `names.json`, `step_notes.md`, `failures.md`, `references.md`, `extra/`)와 `report/figures/` 이미지만 근거로 `report/report.md`를 작성합니다.

단계마다 결과를 파일로 저장한다. 어느 단계든 실패하면 아래 "실패했을 때"를 따른다.

1. **입력 점검** 위 입력 규칙을 확인하고 `input.json`을 만든다.
2. **경로 예측** AiZynthFinder로 경로를 탐색하고 `aizynth_summary.json`, `aizynth_route.json`을 `raw/`에 저장한다. 기본 설정(USPTO 정책, ZINC 재고)의 결과도 `aizynth_plain_summary.json`에 남긴다. 목표 분자가 재고에 있는지 `target_in_original_stock`으로 기록한다. 재고를 보충했으면 `aizynth_catalog_stock.json`에 출처와 조회일을 적는다. 채택한 경로의 단계를 정방향 순서로 `route_reactions.json`에 적는다. (SynthEx를 실행한 경우 `raw/synthex/manifest.json`과 `routes.json` 등 원본 응답 및 성공·실패 지점을 보존하고, 실패 내역을 `failures.md`에 기록한다.)
3. **단계 설명** 채택한 단계마다 결합 변화와 반응 유형을 `step_notes.md`에 쓴다. 구조 파싱, 원자 보존, 템플릿 재현을 코드로 확인한 내용만 쓰고, 확인하지 못한 부분은 "미확인"으로 둔다.
4. **반응 조건** 단계마다 ASKCOS와 Parrot을 실행하고 원본을 `raw/askcos_raw.json`, `raw/parrot_raw.csv`로 저장한다.
5. **수율** 단계마다 Yield-BERT와 DRFP 회귀(XGBoost 등)를 실행하고, 아래 "수율 적용 판정"을 함께 기록해 `raw/yieldbert_route_results.json`, `raw/drfp_route_results.json`에 저장한다. 별도 시험 평가 지표 파일(`raw/drfp_heldout_metrics.json`)이 있는 경우 함께 둔다.
6. **버전 기록** 모델마다 저장소, 버전 또는 커밋, 체크포인트, 실행 여부를 `raw/model_versions.json`에 쓴다.
7. **취합** `python skill/synthesis-report/scripts/collect_results.py --dir results/<이름>` (또는 물질 전용 취합 스크립트)을 실행한다. `names_missing`에 나온 화합물은 `names.json`에 이름을 추가한다. 이름을 새로 지어내지 않는다.
8. **그림 (합성 트리 필수)** `python skill/synthesis-report/scripts/make_figures.py --dir results/<이름> --out report/figures` 실행 (RDKit, Pillow, matplotlib 필요). **전체 합성 경로는 반드시 트리(Tree) 형식의 `fig1_route_tree.png`로 생성**하고, 단계별 정방향 경로(`fig1_route.png`), 조건 성분 구조(`fig2_conditions.png`), 수율 대조(`fig3_yieldbert.png`)를 함께 생성한다.
9. **가산점 심화 분석 (수행 시)** EPI Suite, MOPAC(pKa·HOMO-LUMO), 3D CPK 접근성(`fig4_3d_cpk.png`), 유도체 확장, 하네스 비교 분석 결과를 수행했다면 수치를 `results/<이름>/extra/`에 저장한다.
10. **보고서 작성** 아래 "보고서 구성"과 "문체와 근거"를 따라 `summary.json`, `tables/`, `names.json`, `step_notes.md`, `failures.md`, `references.md`, `extra/`를 근거로 `report/report.md`를 쓴다.
11. **점검과 변환** `python skill/synthesis-report/scripts/check_numbers.py --report report/report.md --dir results/<이름>`이 근거 없는 수치를 0건으로 보고할 때까지 `report.md`의 수치를 결과 파일에서 다시 맞춰 검증한다. 그 뒤 `python skill/synthesis-report/scripts/md_to_docx.py report/report.md report/report.docx` (python-docx 필요).

# 사용하는 모델

| 역할 | 모델 | 저장소 |
|---|---|---|
| 합성 경로 | AiZynthFinder | https://github.com/MolecularAI/aizynthfinder |
| 합성 경로 | SynthEx | https://github.com/schwallergroup/synthex/tree/submission |
| 합성 조건 | ASKCOS context_recommender | https://gitlab.com/mlpds_mit/askcosv2/context_recommender |
| 합성 조건 | Parrot | https://github.com/wangxr0526/Parrot |
| 산출율(수율) | Yield-BERT (rxn_yields) | https://github.com/rxn4chemistry/rxn_yields |
| 산출율(수율) | DRFP | https://github.com/reymond-group/drfp |

보고서 7절의 표에는 여섯 모델을 모두 쓰고, 실행하지 않은 모델은 "실행하지 않음"과 이유를 적는다.

# 모델별 입력·실행·출력·해석 주의

## AiZynthFinder

- **입력** 목표 SMILES와 설정 파일(`config.yml`: 확장 정책 `uspto` 템플릿 모델, 재고 `zinc`)
- **실행** Python API 호출 순서: `AiZynthFinder(configfile=...)` → `expansion_policy.select("uspto")` → `stock.select("zinc")` → `target_smiles = ...` → `tree_search()` → `build_routes()` → `extract_statistics()`, `routes.dicts`
- **출력** 탐색 통계(`aizynth_summary.json`), 채택 경로 트리(`aizynth_route.json`)
- **해석 주의** 경로 점수와 정책 확률은 수율이 아니다. 템플릿 분류 라벨은 실제 반응과 다를 수 있다. 재고에 있다는 기록은 구매 가능을 뜻하지 않는다. 최상위 경로가 1단계이거나 재고에서 완성되는 다단계 경로가 없으면 그 사실을 한계로 쓰고, 탐색 설정을 바꿨다면 바꾼 내용을 쓴다.

## SynthEx

- **입력** ReactionJSON, RouteJSON. 새 목표 물질에는 LLM 호출(예: Solar Pro 4, Gemini)이 필요하다.
- **실행** 오프라인 데모는 키 없이 실행되지만 LLM 응답이 시뮬레이션이다. 실제 API 실행 시 `manifest.json`과 원본 응답을 보존한다.
- **해석 주의** 자동 실행이 끝까지 완료되지 않을 수 있다(예: 아스피린은 `routes` 단계에서 원자 번호 매핑 오류로 실패 가능). 실행했다면 완료한 단계와 실패한 지점을 쓰고, 실행하지 않았다면 사용하지 않았다고 쓴다.

## ASKCOS context_recommender

- **입력** JSON `{"smiles": "<반응 SMILES>", "reagents": [], "n_conditions": 3}`
- **실행** 서비스(CPU Docker 이미지)를 띄우고 `POST http://localhost:9901/api/v2/condition/FP`
- **출력** 후보 목록. 후보마다 `agents`(성분), `temperature`(K), `score`
- **해석 주의** 온도는 켈빈이므로 `tables/`에 섭씨(°C)로 환산된 값을 사용한다(본문에 켈빈 환산 상수 숫자는 직접 적지 않는다). `amt`는 단위가 정의되지 않아 쓰지 않는다. 반응물만 `role`이 `REACTANT`이고 추가된 성분에는 역할이 없다. `score`는 시약 점수의 곱이며 수율이 아니다. 같은 후보 안의 성분끼리 반응하는지 확인한다(예: 수소화물 `NaH`/`LiAlH4`와 물 `H2O` 공존 시 충돌로 표시).

## Parrot

- **입력** 반응 SMILES를 한 줄씩 적은 텍스트 파일
- **실행** `python inference.py --config_path configs/config_inference_use_uspto.yaml --input_path <입력.txt> --output_path <출력.csv> --num_workers 1 --inference_batch_size 1 --gpu -1`
- **출력** CSV(`rxn_smiles, top-k, catalyst1, solvent1, solvent2, reagent1, reagent2, scores`)
- **해석 주의** 공개 USPTO 설정은 온도를 예측하지 않는다. 빈 칸은 빈 슬롯이다. 성분은 칸 이름 그대로 역할(용매, 시약, 촉매)로 쓴다. `scores`는 빔 서치 순위 점수이며 수율이나 확률이 아니다. ASKCOS와 표기가 다를 수 있다(예: 수산화나트륨 `O[Na]` vs `[Na+].[OH-]`). 같은 화합물인지 이름으로 맞춰 비교한다.

## Yield-BERT (rxn_yields)

- **입력** 성분을 모두 넣은 반응 SMILES(반응물, 촉매, 리간드, 염기, 첨가제 >> 생성물)
- **실행** 저장소의 `trained_models/buchwald_hartwig/FullCV_01_split_2768/checkpoint-1730-epoch-10`을 불러 CPU로 추론하고 학습 평균·표준편차로 역변환한다.
- **출력** 반응마다 예측 수율(%) 한 개(`raw_model_output_percent`)
- **해석 주의** Buchwald–Hartwig 커플링으로 학습했다. 학습 범위 밖 반응에도 숫자는 나온다. 범위 안 대조 입력으로 오차를 함께 보고한다.

## DRFP + 회귀 모델

- **입력** 반응 SMILES(반응물, 조건 성분 >> 생성물)
- **실행** `DrfpEncoder.encode(...)`로 2048비트 지문을 생성하고, Buchwald–Hartwig 학습 회귀 모델(`buchwald-hartwig-xgb-model.json`, XGBoost) 또는 별도 회귀 모델로 수율(%)을 추론한다. 별도 시험 평가 파일(`raw/drfp_heldout_metrics.json`)이 있으면 MAE와 R²를 함께 보고한다.
- **출력** 예측 수율(%) (`raw_model_output_percent`) 및 적용 판정 사유
- **해석 주의** DRFP 자체는 지문이며 수율은 회귀 모델이 낸다. 반응 유형이 모델의 학습 범위(Buchwald–Hartwig 등)를 벗어나거나 입력 구성이 학습 입력과 다르면 숫자를 수율로 쓰지 않는다.

# 수율 적용 판정

단계마다 두 모델에 대해 다음 둘을 확인하고 `applicable_as_yield_prediction`과 이유를 기록한다.

1. 반응 유형이 모델의 학습 범위 안에 있는가
2. 입력 구성(조건 성분 포함 여부)이 학습 입력과 같은가

둘 다 "예"일 때만 그 값을 수율로 보고한다. 하나라도 "아니오"이면 원시 수치는 표에 진단값으로만 두고 보고 수율은 "예측하지 못함"으로 쓴다. 단계 수율을 곱한 전체 수율이나 수율에 따른 경로 순위를 만들지 않는다.

# 보고서 구성

필수 내용은 **선택한 물질과 이유, 경로·조건·수율 결과, 모델의 성능과 한계(예측이 실패한 경우)**다. 20쪽 이하로 쓰고, 표와 그림을 먼저 두고 문장은 해석과 판단만 쓴다. **모든 제목에는 반드시 마크다운 기호(`#`, `##`, `###`)를 붙인다(기호 생략 절대 금지).**

| 절 | 내용 | 표·그림 |
|---|---|---|
| `## 요약` | 경로, 조건, 수율, 심화 분석 핵심 결론 요약 | |
| `## 1. 선택한 물질과 이유` | `input.json`/`summary.json`의 `selection_reason` 기반 학술적·실용적 선정 근거(`[10]`, `[11]` 인용) | |
| `## 2. 합성 경로` | 단계별 반응과 결합 변화, 채택 기준, AiZynthFinder(`[1]`) vs SynthEx(`[2]`) 역합성 패러다임 비교 | 그림 1-A(`fig1_route_tree.png`), 그림 1-B(`fig1_route.png`), 표 1(단계 정리), 표 2(역합성 모델 비교) |
| `## 3. 합성 조건` | 단계별 ASKCOS(`[3]`)·Parrot(`[4]`) 상위 3개 후보, 1단계(합의) vs 2단계(불일치) 비교 및 화학적 역할(염기·용매·NaI) | 그림 2(`fig2_conditions.png`), 표 3~4(1·2단계 조건) |
| `## 4. 산출율(수율)` | Yield-BERT(`[5]`)·DRFP(`[6]`) 원시 출력, 적용 범위(Applicability Domain) 판정 표, 대조군 오차 분석 | 표 5(수율 판정), 표 6(적용 범위 요약), 그림 3(`fig3_yieldbert.png`) |
| `## 5. 합성 실험에 대한 결론` | 물리화학 근거를 통합한 단계별 최종 합성 설계, 원자 경제성(`[12]`), 공정 리스크 및 실험 검증 방향 | 표 7(최종 합성 설계), 표 8(공정 리스크 및 대응) |
| `## 6. 모델의 성능과 한계` | SynthEx 중단·구조 오인, Parrot 온도 미예측, 수율 범위 밖·대조군 오차, EPI Suite 미등록 | 표 9(실패·한계 요약) |
| `## 7. 사용한 모델과 설정` | 여섯 모델의 저장소·설정·실행 결과(5개 완료, SynthEx 부분 실패), Solar Pro 4(`reasoning_effort: medium`) 기반 재현성·스킬 개정 원칙 | 표 10(모델 실행 현황) |
| `## 8. 심화 분석 (가산점 항목)` | 실제 수행해 `extra/`에 저장한 5개 항목을 아래 지정 순서대로 표와 그림 중심으로 작성 | 그림 4(`fig4_3d_cpk.png`), 그림 5(`fig5_episuite_temp_window.png`), 그림 6(`fig6_mopac_pka_homo_lumo.png`), 그림 7(`fig7_harness_tuning_comparison.png`), 그림 8(`fig8_yield_model_disagreement.png`), 표 11~13 |
| `## 9. 참고문헌` | `results/<이름>/references.md`에 검증된 참고문헌 `[1]`~`[12]` 목록 | |

### 1절~7절 화학적 인과 설명·사실 정밀성 및 논리 한계 지침
- 조건과 수치를 단순히 나열하지 않고, **물리유기화학 원리와 모델 한계를 균형 있게** 서술한다.
  - **1절 문헌 사실·동기 정밀화**: `[10]`은 1998년 Oshiro 등이 발표한 아리피프라졸 발견·합성 원천 논문이며 미국 FDA 승인 연도가 아니다("1998년 FDA 승인"으로 오기 절대 금지; 상용 비정형 항정신병 약물`[10]`로 서술). 또한 알츠하이머병의 근본 치료제가 아니라 **"알츠하이머 치매 관련 초조 증상 치료제"**(`[11]`)로 정확히 표기하고, 아리피프라졸 자체는 해당 적응증 승인 약물이 아니나 후속 승인 신약 브렉스피프라졸의 **선도 골격(lead scaffold)**이므로 메인 표적으로 선정했음을 명료히 서술한다.
  - **2절 경로 점수 및 ZINC 재고 한계**: `top score 0.994`는 모든 전구체가 ZINC 재고에서 해결(`solved`)되고 단계 수가 짧아(2단계) 산출된 탐색 점수일 뿐 화학적 타당성이나 수율을 보장하지 않으며, 2단계 정책 확률(`0.3141`)이 1단계(`0.9379`)보다 낮다는 점을 구분해 해석한다. 또한 **ZINC 재고 등록이 실제 상용 구매 가능성·가격·순도를 보장하지 않으며**, 실험 전 공급처 확인이 필요함을 명시한다.
  - **3절 조건 합의·용매 논리 일관성·완결성 한계**:
    - **1단계 합의의 신중한 해석**: ASKCOS와 Parrot이 1단계에서 `에탄올 + 탄산칼륨`으로 일치했으나 두 모델 모두 USPTO 계열 학습 데이터 편향을 공유하며 ASKCOS 점수(`0.02127`)도 절대적으로 높지 않으므로, "높은 신뢰도"가 아니라 **"공통 USPTO 패턴의 보조적 합의(보강 근거)"**로 표현한다.
    - **용매 논리 일관성 확보**: 1단계에서 에탄올은 양성자성 용매로서 친핵체를 용매화해 SN2 반응성을 낮추거나 알킬 브로마이드와 경쟁(에톡시화 부반응)할 가능성이 있으므로, 1단계에서도 극성 비양성자성 용매(DMF, 아세토나이트릴 등)와의 실험적 대조가 필요함을 병기해 2단계 용매 논리와 일관성을 맞춘다.
    - **1단계 vs 2단계 K2CO3 역할 엄격 구분**: 1단계는 페놀성 O–H 탈양성자화(MOPAC PM6 추정 pKa `8.860` vs `HCO3-` 참고 pKa `10.3`), 2단계는 반응 중 발생하는 강산 **HBr 중화 및 중성 피페라진 2차 아민의 암모늄염 비활성화 억제**로 엄격히 분리한다(1단계 페놀 pKa 근거를 2단계 문단에 혼용 금지).
    - **조건 완결성 및 속도론적 논의**: ASKCOS·Parrot 모두 당량, 농도, 반응 시간, 정제 공정을 출력하지 못하는 구조적 한계가 있으며, ASKCOS 예측 온도(`38.07°C`, `36.66°C`)는 1차 알킬 브로마이드 SN2 반응 속도 관점에서 비교적 온화하여 실제 실험에서는 반응 진행 속도에 따라 가온·환류 최적화가 필요할 수 있음을 서술한다.
    - **친핵체·부산물·끓는점 정확성**: 2단계 피페라진 2차 아민 질소는 **중성 친핵체(비공유 전자쌍)**이다(음전하 친핵체 오기 금지). HBr 중화 부산물 `KBr`은 반드시 **브로민화칼륨(KBr)**으로 적는다("염화칼륨(KBr)" 오기 절대 금지). 용매 끓는점(BP) 수치는 `episuite.json`에 존재하는 에탄올(`78.20°C`), DMF(`153.0°C`)만 인용하고 근거 없는 아세토나이트릴 끓는점 숫자는 절대 적지 않는다.
  - **4절 대조군 3건의 신중한 해석**: 학습 범위 내 대조군 3건 중 저수율 사례 C에서 큰 오차(`29.65 %p`)와 대조군 B·C 간 순위 역전이 관찰되었으나, 3건의 소표본만으로 모델 전반의 경향을 일반화하지 않고 **전체 시험 세트 지표(MAE·R²) 확인이 필요함**을 한계로 서술한다.
  - **5절 원자 경제성 한계·공정 대안·원천 문헌 대조**: `extra/green_chemistry.json` 근거로 원자 경제성(1단계 `78.66%`, 2단계 `84.71%`, 전체 `73.48%`, 부산물 `2 HBr 161.82 g/mol` `[12]`)을 제시하되, **이는 용매·염기(`K2CO3`)·첨가제(`NaI`)·과량 시약·정제 폐기물이 빠진 화학양론적 이론값이며 실제 공정 효율은 실험 후 PMI 또는 E-factor로 평가해야 함**을 명시한다. 표 8 이합체화 리스크 대응에 **비대칭 이탈기 시약(예: 1-브로모-4-클로로뷰테인) 검토 및 과량 투입 전략**을 정성적으로 제시하고(**임의 당량 숫자 `1.0 eq`, `2.0 eq` 및 "본 보고서에서 기재하지 않음" 같은 메타 문구 금지**), 모델이 수율을 예측하지 못하므로 실험 전 원천 문헌(`[10]`)의 조건·수율과 대조가 필수적임을 서술한다.
  - **6절·7절 분리 및 SynthEx 입력 검증 명시**: **6절과 7절의 첫 문장이 중복되지 않도록** 6절은 실패·한계 원인 요약으로, 7절은 모델 설정·실행 환경 요약으로 시작한다. 6절에서 SynthEx에는 AiZynthFinder와 **동일한 표준 SMILES**가 입력되었음을 밝혀 구조 오인이 입력 오류가 아닌 LLM 해석 한계임을 구분하고, 1회 실행 결과이므로 반복 실행 재현성 검증이 향후 과제임을 적는다. 7절에서는 "6개 모델 모두 실행을 시도했으며, 이 중 5개 모델은 결과 산출까지 완료했고 SynthEx는 `reviewed_routes` 단계에서 오류로 중단되었다"로 정확히 구분한다.

### 8절 추가 분석 세부 지침 (`results/<이름>/extra/`에 실제 존재하는 항목만 아래 순서대로 작성)
- 그림 번호가 `그림 4 → 그림 5 → 그림 6 → 그림 7 → 그림 8` 순으로 오름차순 일치하도록 아래 5개 소절 순서로 구성하며, **번호 없는 `###` 제목**을 사용한다.
- `### Discovery Studio Visualizer 및 3D CPK 입체 접근성`: `![그림 4. 1단계 중간체 반응 중심(C13)의 3D CPK 입체 접근성 분석.](figures/fig4_3d_cpk.png){width=11.5}`를 삽입하고, `extra/sterics_3d.json`의 다중 컨포머(15개) 수치를 근거로 반응 중심을 `C13`으로 통일해 해석한다(`[9]` 인용). **중요: 직접 결합 원자(C13 및 결합한 C·H·Br)는 계산에서 제외하였으며, `1.83 Å`·`1.26 Å`는 반응 중심 C13에서 잰 거리가 아니라 이탈기(Br) 반대 방향 `3.0 Å` 배면 접근 지점(probe 반경 `3.5 Å`)에서 가장 가까운 비결합 원자까지의 거리**임을 명확히 기술한다. 또한 판정 기준(`평균 혼잡 원자 수 2.0개 미만 열려 있음, 2.0개 이상 부분 가려짐`)과 1차 알킬 브로마이드가 본래 SN2에 유리한 구조이나 유연한 부톡시 사슬 접힘으로 일부 컨포머에서 배면 혼잡이 발생함을 함께 해석한다.
- `### EPI Suite 물질 상태 분석`: `![그림 5. EPI Suite 실험 물성 기반 액체 온도 구간(MP~BP)과 예측 반응 온도 비교.](figures/fig5_episuite_temp_window.png){width=13.5}`를 삽입하고, `extra/episuite.json`의 실험 MP·BP와 ASKCOS 반응 온도(`38.07°C`, `36.66°C`)를 비교한다(`[8]` 인용). 도구 버전은 **`EPI Suite Web Beta (1.1.0 / MPBPWIN v1.44)`**로 통일한다. **DB 미등록(`HTTP 404`) 2종은 상 상태를 단정하지 않고 "상 상태 미확인(실험 전 문헌 융점 및 용해도 별도 확인 필요)"으로 적는다.**
- `### MOPAC 양자 계산 (pKa 및 HOMO-LUMO)`: `![그림 6. MOPAC PM6 양자 계산 기반 1단계 기질의 pKa 평형 및 HOMO–LUMO 에너지 준위.](figures/fig6_mopac_pka_homo_lumo.png){width=13.5}`를 삽입하고, `extra/mopac_summary.json` 수치를 표로 정리한다(`[7]` 인용). **한계 명시**: PM6 추정 pKa(`8.860`)는 수용액 기준 반경험적 추정값으로 비수용매(에탄올) 효과 및 반경험적 오차 범위(`차이 1.44`)가 존재하므로 정성적 1차 지표로만 활용해야 하며, 중성 기질의 `HOMO -8.878 eV`·`LUMO -0.268 eV`·갭 `8.610 eV` 역시 페놀/페녹사이드 음이온 대조 계산 없이는 전자 주개 활성 변화를 정량 단정할 수 없어 음이온 추가 계산이 필요함을 한계로 명시한다.
- `### 하네스별 결과 비교 및 스킬 프롬프트 개선`: `extra/harness_comparison.json`이 존재하므로 `![그림 7. SKILL 프롬프트 개선(v1→v2) 및 에이전트 하네스 3종(OpenCode · Pi · Feynman) 정량 비교.](figures/fig7_harness_tuning_comparison.png){width=13.5}`를 삽입하고, **OpenCode · Pi 1.10.0 · Feynman 3종 하네스 비교표**와 **프롬프트 v1(미근거 9건) → v2(0건) 개선 전후 표**를 작성한다. 파일 크기는 천 단위 쉼표 없이 `18249 B`, `25171 B`, `27088 B` 또는 `18.2 KB`, `25.2 KB`, `27.1 KB`로 기재한다. **중요한 해석 한계**: (1) `미근거 수치 0건`은 자동 수치 검증 기준의 수치 무결성을 의미할 뿐 화학 서술의 정확성(예: Feynman의 세부 화학 오기 2건)까지 자동 보증하는 것은 아니다. (2) 각 하네스 1회 실행 결과이므로 절대적 순위가 아니라 **동일 조건에서의 사례 관찰**로 서술한다.
- `### 유도체 확장 대조 (브렉스피프라졸)`: `![그림 8. 도메인별 수율 예측 모델(Yield-BERT vs DRFP) 출력 및 예측 괴리 비교.](figures/fig8_yield_model_disagreement.png){width=13.5}`를 삽입한다. 브렉스피프라졸은 **"아리피프라졸의 2,3-다이클로로페닐 고리를 벤조[b]티오펜 고리로 치환(퀴놀리논–부톡시–피페라진 기본 골격 유지)한 후속 비정형 항정신병 약물(알츠하이머 치매 관련 초조 증상 최초 FDA 승인)"**(`[11]`)로 정확히 기술한다("퀴놀리논이 벤조티오펜으로 치환" 오기 절대 금지). `extra/brexpiprazole_extension.json`의 Tanimoto 유사도(`0.4342`), Buchwald–Hartwig 단계 출력(`57.55%`, `50.47%`, 격차 `7.08 %p`)과 조건 성분 미입력에 따른 부분 적용 판정을 해석하되, (1) **단일 사례 1건만으로 "예측 일관성이 회복되었다"거나 정확도가 보장된다고 과장하지 않고**, (2) **학습 Buchwald–Hartwig HTE 데이터가 제한된 아민·기질 중심이므로 피페라진(2차 고리형 아민)·벤조[b]티오펜 브로마이드의 기질 공간 외삽 한계**를 명시하며, (3) **브렉스피프라졸 Yield-BERT 출력값(`57.55%`)은 정규화 원시 출력이 별도 기록되지 않았고 대조군 B 실측값(`57.55%`)과 동일하므로 재추론 검증이 필요한 단일 참고값으로만 제시한다**고 투명하게 서술한다.

### 9절 참고문헌 및 분량 조절 지침
- 본문에서 AI 모델 구조·알고리즘·계산화학 이론·임상 승인 배경을 장황하게 설명하지 않고, 핵심 개념을 1~2문장으로 압축한 뒤 해당 문장 끝에 `[1]`~`[12]` 번호를 인용하여 전체 보고서가 **20쪽 이하**로 유지되도록 한다.
- `## 9. 참고문헌` 절에는 오직 `results/<이름>/references.md`에 수록된 12편의 서지 정보만 번호 순서대로 그대로 기재한다. 목록에 없는 논문, DOI, 권·호·쪽수를 임의로 생성하지 않는다.

# 문체와 근거 (학술 논문 스타일)

- **논문식 학술 평서체**: 한국어 학술 논문 문체(`~하였다`, `~로 판단된다`, `~을 시사한다`, `~에 기인한다`)로 통일한다. 단문 메모체 나열을 피하고, 한 문단은 3~4문장으로 **핵심 결과 → 물리유기화학적 근거 → 실험적 의의·한계**의 흐름을 갖춘다.
- **마크다운/DOCX 호환 형식 (필수)**:
  - 제목 기호(`#`, `##`, `###`)를 절대 생략하지 않는다.
  - **보고서 전체(2절·3절·8절 포함 모든 소절)의 `###` 소제목과 본문 교차 참조에 `2.1`, `2.2`, `3.1`, `3.2`, `8.1`~`8.5` 같은 소수점 번호를 절대 쓰지 않는다**(`check_numbers.py` 오탐 방지; 예: `### 정방향 1단계 — 윌리엄슨 에터 합성`, `### 1단계 조건 (윌리엄슨 에터 합성)`, 본문 참조는 `(8절 MOPAC 분석 참조)` 형태).
  - **모든 마크다운 표(`표 1`~`표 13`)의 헤더 열 수, 구분선(`|---|...|`) 열 수, 각 데이터 행의 열 수가 정확히 일치하도록 작성한다.**
  - `---` 수평선 구분선을 쓰지 않는다.
  - 표 제목은 `###` 없이 일반 문단 `표 1. 단계별 경로 정리`로 쓴다.
  - 그림은 `그림 1-A.` 같은 별도 텍스트 줄을 위에 중복해 쓰지 않고, 오직 `![그림 1-A. ...](figures/fig1_route_tree.png){width=13.5}` 형식으로만 삽입한다. 너비는 반드시 cm 숫자(`{width=13.5}` 또는 `{width=11.5}`)만 쓰고 `%`를 쓰지 않는다.
- **수치 무결성 (`check_numbers.py` 0건 필수)**:
  - 모든 수치, SMILES, 화합물 이름, 참고문헌 서지 정보는 `summary.json`, `tables/`, `names.json`, `failures.md`, `references.md`, `extra/`에서만 원래 소수점과 숫자 그대로 가져온다(임의 반올림 및 기억 기반 끓는점·pKa·당량·서지 숫자 기재 절대 금지).
  - **숫자 표기 규칙**: (1) 바이트 수·노드 수 등 큰 정수에는 **천 단위 쉼표(`,`)를 절대 쓰지 말고** 근거 파일 그대로 `18249`, `25171`, `27088`, `1736` 또는 `18.2 KB`로 적는다(`check_numbers.py` 쉼표 분할 오탐 방지). (2) 켈빈→섭씨 환산 시 본문에 환산 상수 숫자를 직접 적지 말고 "켈빈 온도를 섭씨(°C)로 환산하였다"로 서술한다.
- **금지 표현**: 면책 문구("참고용입니다" 등), 작업 과정·메타 서술("요청에 따라", "스크립트를 실행하여", "구체적 당량 수치는 본 보고서에서 기재하지 않음"), 본문 문단 내 내부 파일 경로·파일명(`summary.json`, `routes.json`, `manifest.json`, `references.md`, `raw/...`, `extra/...`, `configs/...`, `SKILL.md`, `fig4` — 단, 7절 표 10의 설정·비고 칸은 예외), 오타 자가수정 혼잣말, 깨진 백틱(`SM` `ILES` 등)을 절대 쓰지 않는다.
- 한 개념에는 한 이름을 쓴다. 산출율은 처음에 "산출율(수율)"로 쓰고 이후 "수율"로 통일한다.
- 모델 점수(정책 확률, ASKCOS 점수, Parrot 점수)는 수율이 아님을 처음 나올 때 한 번 명시하고, 서로 다른 모델의 점수를 직접 비교하지 않는다.

# 실패했을 때

한 단계가 실패하면 중단한 단계와 오류 메시지를 `results/<이름>/failures.md`에 쓰고, 보고서 6절에 같은 내용을 쓴다. 대체 값을 만들지 않는다. 모델이 숫자를 냈더라도 적용 판정이 "아니오"이면 실패 사례로 6절 표에 넣는다.

# 완료 점검

**주의: 아래 완료 점검 항목은 `report/report.md` 본문 안에 절대 쓰지 말고, 사용자에게 보내는 채팅 최종 답변에만 작성한다.**

- 보고서 필수 내용 세 가지(물질 선택 이유, 경로·조건·수율 결과, 모델 성능과 한계)가 각각 몇 절에 있는지
- 실행 시도·완료·중단 모델 현황
- `check_numbers.py` 결과(확인한 수치 수, 근거를 찾지 못한 수치 수)
- 20쪽 이하인지

# 재현과 개선

본 보고서는 **Upstage Solar Pro 4** (`upstage/solar-pro4`, `reasoning_effort: medium`)가 이 스킬을 읽어 작성·재현한다. LLM의 비결정성으로 인해 문장 표현은 소폭 달라질 수 있으나, 같은 입력과 동일 설정으로 다시 작성했을 때 **채택 경로, 조건 후보, 수율 판정, 핵심 수치, 표·그림 구성, 참고문헌, 최종 결론이 일관되게 재현**되도록 스킬 규칙을 설계하였다. 문체가 어색하거나 논리·형식 오류가 발견되면 `report.md`를 사람이 직접 수정하지 않고 이 파일의 규칙을 개정해 Solar Pro 4로 다시 생성한다.
