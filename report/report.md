# 아리피프라졸(Aripiprazole) 합성 경로·조건·수율 AI 예측 보고서

## 요약

아리피프라졸의 합성 경로로 AiZynthFinder가 제안한 2단계 정방향 경로(1단계 윌리엄슨 에터 합성, 2단계 아민 N-알킬화)를 채택하였다. 1단계 조건은 ASKCOS와 Parrot이 에탄올 + 탄산칼륨으로 합의하였으나, 두 모델 모두 USPTO 계열 학습 데이터 편향을 공유하므로 공통된 USPTO 패턴의 보조적 합의로 해석하였다. 2단계 조건은 ASKCOS가 아세토나이트릴 + 탄산칼륨 + 요오드화 나트륨을, Parrot이 DMF + 트라이에틸아민을 각기 상위 후보로 제시하여 용매 선택에서 불일치하였다. 수율 예측 모델(Yield-BERT, DRFP + XGBoost)은 1단계·2단계 모두 Buchwald–Hartwig 커플링 학습 범위 밖이므로 적용 범위 밖 판정을 내렸고, 보고 수율은 예측하지 못하였다. 심화 분석에서 3D CPK 입체 접근성, EPI Suite 물성, MOPAC PM6 pKa·HOMO-LUMO, 아리프iprazole→브렉스피프라졸 유도체 확장, 하네스 3종(OpenCode·Pi·Feynman) 비교를 수행하였다. 브렉스피프라졸의 Buchwald–Hartwig 단계에서는 두 수율 모델 간 격차가 7.08 %p로 아리피프라졸 2단계(29.32 %p)보다 작게 관찰되었으나, 단일 사례 1건만으로 일반화하지 않는다. 전체 원자 경제성은 73.48 %(부산물 2 HBr 161.82 g/mol)이며, 염기·용매·첨가제·과량 시약·정제 폐기물이 제외된 화학양론적 이론값이다.

---

## 1. 선택한 물질과 이유

본 보고서의 표적 물질은 아리피프라졸(aripiprazole, CAS 129722-12-9)이다. 아리피프라졸은 조현병·양극성 장애에 상용되는 비정형 항정신병 약물이며, 본 프로젝트에서는 알츠하이머병 관련 중추신경계(CNS) 약물의 합성 전략을 유기합성학적 관점에서 심층 탐구하기 위한 표적으로 선정하였다. 아리피프라졸은 알츠하이머 치매 관련 초조(agitation) 증상 치료제로 미국 FDA 승인을 받은 최초의 약물인 브렉스피프라졸(brexpiprazole)의 선도 골격(lead scaffold)이다. 브렉스피프라졸은 아리피프라졸의 2,3-다이클로로페닐 고리를 벤조[b]티오펜 고리로 치환하고 퀴놀리논–부톡시–피페라진 기본 골격을 유지하여 개발된 후속 유도체로, 해당 적응증에 대해 2023년 5월 11일 FDA 승인을 받았다. 아리피프라졸 자체는 해당 적응증 승인 약물이 아니다.

아리피프라졸의 합성 경로는 아릴 에터(C–O) 형성을 위한 윌리엄슨 에터 합성과 아민 N-알킬화(C–N)의 2단계로 구성되며, 페놀성 O–H의 산도(pKa)와 HOMO–LUMO 특성을 MOPAC PM6 양자 계산으로 검증할 수 있다는 점에서 계산화학 교차 검증의 좋은 사례가 된다. 아울러 선도 약물(SN2 기반 알킬화)에서 후속 신약(팔라듐 촉매 C–N 교차결합 포함)으로 골격이 진화할 때 AI 합성·수율 모델의 적용 범위(Applicability Domain)가 어떻게 달라지는지 실증적으로 비교할 수 있어, CNS 신약 후보물질의 합리적 합성 공정 설계를 위한 재현 가능한 워크플로의 가능성과 한계를 제시하는 데 의의가 있다.

---

## 2. 합성 경로

### 2.1 채택된 경로 개요

AiZynthFinder(USPTO expansion policy + ZINC stock)는 아리피프라졸 목표 SMILES(`O=C1CCc2ccc(OCCCCN3CCN(c4cccc(Cl)c4Cl)CC3)cc2N1`)에 대해 7.15초의 탐색 시간으로 635개 노드를 생성하고 221개 경로를 탐색하였으며, 이 중 27개 경로가 ZINC 재고에서 해결(solved)되었다. 채택된 경로는 2단계, 3개 전구체로 구성되며 최고 점수 `0.994`를 기록하였다. 이 점수는 모든 전구체가 ZINC 재고에서 해결되고 단계 수가 짧은(2단계) 경로라는 탐색 통계 특성에 기인하며, 화학적 타당성이나 수율을 직접 보장하지 않는다. 1단계 정책 확률은 `0.9379`, 2단계 정책 확률은 `0.3141`로, 2단계가 1단계보다 낮다. 또한 ZINC 재고 등록은 실제 상용 구매 가능성·가격·순도를 보장하지 않으므로 실험 전 공급처 확인이 필요하다.

목표 분자 아리피프라졸은 기본 ZINC 재고에 없으며, 말단 출발물질 3종(7-하이드록시-3,4-다이하이드로퀴놀린-2(1H)-온, 1,4-다이브로모뷰테인, 1-(2,3-다이클로로페닐)피페라진)은 모두 기본 ZINC 재고에 포함되어 있다.

![그림 1-A. 아리피프라졸 2단계 합성 경로 트리(전체 역합성 트리).](figures/fig1_route_tree.png){width=13.5}

![그림 1-B. 아리피프라졸 정방향 2단계 합성 경로.](figures/fig1_route.png){width=13.5}

표 1. 단계별 경로 정리

| 단계 | 반응 SMILES | 반응 유형 | 정책 확률 | 출발물질 재고 |
|---|---|---|---|---|
| 1 | `O=C1CCc2ccc(O)cc2N1.BrCCCCBr>>O=C1CCc2ccc(OCCCCBr)cc2N1` | 윌리엄슨 에터 합성 | 0.9379 | 7-하이드록시-3,4-다이하이드로퀴놀린-2(1H)-온(ZINC), 1,4-다이브로모뷰테인(ZINC) |
| 2 | `Clc1cccc(N2CCNCC2)c1Cl.O=C1CCc2ccc(OCCCCBr)cc2N1>>O=C1CCc2ccc(OCCCCN3CCN(c4cccc(Cl)c4Cl)CC3)cc2N1` | 아민 N-알킬화 | 0.3141 | 1-(2,3-다이클로로페닐)피페라진(ZINC), 7-(4-브로모뷰톡시)-3,4-다이하이드로퀴놀린-2(1H)-온(앞 단계 생성물) |

### 2.2 단계별 반응과 결합 변화

**1단계: 윌리엄슨 에터 합성** — 7-하이드록시-3,4-다이하이드로퀴놀린-2(1H)-온(`O=C1CCc2ccc(O)cc2N1`)과 1,4-다이브로모뷰테인(`BrCCCCBr`)이 반응하여 7-(4-브로모뷰톡시)-3,4-다이하이드로퀴놀린-2(1H)-온(`O=C1CCc2ccc(OCCCCBr)cc2N1`)을 생성한다. 염기가 페놀성 O–H에서 양성자를 떼어 페녹사이드 친핵체를 형성하고, 1,4-다이브로모뷰테인의 말단 탄소를 공격하여 C–O 결합을 형성하고 C–Br 결합을 절단하는 SN2 메커니즘이다.

**2단계: 아민 N-알킬화** — 1-(2,3-다이클로로페닐)피페라진(`Clc1cccc(N2CCNCC2)c1Cl`)과 1단계 중간체(`O=C1CCc2ccc(OCCCCBr)cc2N1`)가 반응하여 아리피프라졸을 생성한다. 피페라진의 2차 아민 질소(비공유 전자쌍을 가진 중성 친핵체)가 1단계 중간체의 말단 브로모알킬 탄소를 친핵성 치환(SN2)으로 공격하여 C–N 결합을 형성하고 브롬화 이온을 이탈시킨다.

이러한 단계별 결합 변화는 RDKit 구조 파싱, 정방향 반응 단계 연결, 말단 출발물질 ZINC 재고 확인을 통해 코드 검증을 통과한 내용이다.

표 2. 역합성 모델 비교 (AiZynthFinder vs SynthEx)

| 항목 | AiZynthFinder | SynthEx |
|---|---|---|
| 접근법 | 템플릿 기반 역합성 확장(USPTO 정책) + ZINC 재고 필터링, 점수 기반 경로 탐색 | 전략 우선(strategy-first) 합성 계획, LLM 기반 단계 검토 |
| 입력 | 목표 SMILES, config.yml(USPTO 정책, ZINC 재고) | ReactionJSON / RouteJSON (동일 표준 SMILES) |
| 실행 결과 | 탐색 완료, 2단계 solved 경로 채택, 통계·경로 JSON 보존 | strategies·routes 완료, reviewed_routes 단계에서 ValidationError로 중단 |
| 중단·실패 | 없음 | reviewed_routes 단계 ToolCall arguments dict ValidationError, 구조 오인(프로필/뷰틸 사슬, 퀴놀리논/테트라하이드로이소퀴놀리논, 2,3/2,6-다이클로로페닐) 발생 |
| 해석상 주의 | 경로 점수와 정책 확률은 수율이 아님, 템플릿 라벨은 실제 반응과 다를 수 있음, ZINC 재고 등록이 구매 가능성을 보장하지 않음 | 동일한 표준 SMILES 입력(입력 오류가 아닌 LLM 해석 한계), 1회 실행 사례이므로 반복 실행 재현성 검증 필요 |

---

## 3. 합성 조건

### 3.1 1단계 조건 (윌리엄슨 에터 합성)

ASKCOS context_recommender와 Parrot의 1단계 상위 3개 조건 후보는 표 3과 같다. ASKCOS 1순위는 에탄올 + 탄산칼륨(38.07°C, 점수 0.02127), Parrot 1순위도 에탄올 + 탄산칼륨(점수 -1.8341)으로 두 모델이 용매·염기 조합에서 일치하였다. 그러나 ASKCOS 점수 0.02127은 절대적으로 높은 값이 아니며, 두 모델 모두 USPTO 계열 학습 데이터 편향을 공유하므로 이 일치를 "높은 신뢰도"가 아니라 공통된 USPTO 패턴의 보조적 합의(보강 근거)로 해석함이 타당하다.

표 3. 1단계 합성 조건 상위 3개 후보

| 순위 | ASKCOS 성분 | ASKCOS 온도(°C) | ASKCOS 점수 | Parrot 용매 | Parrot 시약/촉매 | Parrot 점수 | 화학적 검토 |
|---|---|---|---|---|---|---|---|
| 1 | 에탄올 + 탄산칼륨 | 38.07 | 0.02127 | 에탄올 | 탄산칼륨 | -1.8341 | 충돌 없음 |
| 2 | 물 + 탄산칼륨 + DMAc | 42.27 | 0.00868 | 에탄올 | 탄산세슘 | -1.9751 | 충돌 없음 |
| 3 | DMF + 물 + 탄산칼륨 | 44.18 | 0.00839 | DMF | 탄산칼륨 | -3.2278 | 충돌 없음 |

ASKCOS 예측 온도 38.07°C는 1차 알킬 브로마이드의 SN2 반응 속도 관점에서 비교적 온화한 조건이므로, 실제 실험에서는 반응 진행 속도에 따라 가온·환류 최적화가 필요할 수 있다. 또한 에탄올은 양성자성 용매로서 친핵체(페녹사이드)를 용매화하여 SN2 반응성을 낮추거나 알킬 브로마이드와 경쟁하여 에톡시화 부반응을 유발할 가능성이 있으므로, 1단계에서도 극성 비양성자성 용매(DMF, 아세토나이트릴 등)와의 실험적 대조가 필요하다. 이는 2단계 용매 선택 논리와 일관성을 확보하기 위한 것이다.

ASKCOS와 Parrot 모두 당량, 농도, 반응 시간, 정제 공정을 출력하지 못하는 구조적 한계가 있다.

1단계에서 탄산칼륨(K₂CO₃)의 역할은 페놀성 O–H의 탈양성자화이며, MOPAC PM6 추정 pKa 8.860이 탄산칼륨 짝산 HCO₃⁻의 참고 pKa 10.3보다 1.44 낮아 정성적 1차 지표상 탈양성자화가 가능할 것으로 판단된다(8절 MOPAC 분석 참조). 이 페놀 pKa 근거는 2단계 문단에 혼용하지 않는다.

### 3.2 2단계 조건 (아민 N-알킬화)

ASKCOS와 Parrot의 2단계 상위 3개 조건 후보는 표 4와 같다. ASKCOS 1순위는 아세토나이트릴 + 탄산칼륨 + 요오드화 나트륨(36.66°C, 점수 0.02056), Parrot 1순위는 DMF + 트라이에틸아민(-2.002)으로 용매 선택에서 두 모델 간 불일치가 나타났다. ASKCOS는 아세토나이트릴 용매 + 탄산칼륨 염기 + 요오드화 나트륨(NaI) 첨가제 구성을, Parrot은 DMF 용매 + 트라이에틸아민 염기 구성을 제안하였다.

표 4. 2단계 합성 조건 상위 3개 후보

| 순위 | ASKCOS 성분 | ASKCOS 온도(°C) | ASKCOS 점수 | Parrot 용매 | Parrot 시약/촉매 | Parrot 점수 | 화학적 검토 |
|---|---|---|---|---|---|---|---|
| 1 | 아세토나이트릴 + 탄산칼륨 + 요오드화 나트륨 | 36.66 | 0.02056 | DMF | 트라이에틸아민 | -2.002 | 충돌 없음 |
| 2 | 아세토나이트릴 + 트라이에틸아민 + 요오드화 나트륨 | 41.68 | 0.00738 | DMF | 탄산수소나트륨 | -2.6997 | 충돌 없음 |
| 3 | 아세토나이트릴 + 탄산칼륨 + 클로로폼 + 요오드화 나트륨 | 38.91 | 0.00559 | DMF | 없음 | -2.9365 | 충돌 없음 |

ASKCOS 예측 온도 36.66°C 역시 비교적 온화하며, 2단계 1차 알킬 브로마이드의 SN2 반응 속도를 고려하면 실제 실험에서 가온·환류 최적화가 필요할 수 있다. 2단계에서 탄산칼륨의 역할은 1단계 페놀 탈양성자화와 달리, 반응 중 발생하는 강산 HBr을 중화하고 중성 피페라진 2차 아민이 암모늄염으로 비활성화되는 것을 억제하는 것이다. HBr 중화 부산물은 브로민화칼륨(KBr)이다. 용매 선택 불일치(에탄올/아세토나이트릴 vs DMF)는 1단계와 동일한 논리로 극성 비양성자성 용매 대조의 필요성을 뒷받침한다.

ASKCOS 예측 온도(K)는 모두 섭씨(°C)로 환산된 값을 표에 사용하였으며, 환산 상수 숫자는 본문에 직접 기재하지 않았다. Parrot 공개 USPTO 설정은 온도를 예측하지 않으므로 온도는 ASKCOS 예측값만 사용하였다. Parrot의 `score`는 빔 서치 순위 점수이며 수율이 아니다. ASKCOS 점수 역시 시약 점수의 곱이며 수율이 아니다. 두 모델의 점수는 직접 비교하지 않는다.

![그림 2. 단계별 ASKCOS·Parrot 조건 성분의 구조.](figures/fig2_conditions.png){width=13.5}

---

## 4. 산출율(수율)

### 4.1 수율 예측 모델 출력

Yield-BERT(rxn_yields)와 DRFP + XGBoost에 대해 1단계(윌리엄슨 에터 합성)와 2단계(아민 N-알킬화) 각각의 원시 출력을 수집하였다. Yield-BERT는 Buchwald–Hartwig 커플링으로 학습된 모델(checkpoint-1730-epoch-10, FullCV_01_split_2768)이며, DRFP + XGBoost는 2048비트 DRFP 지문과 buchwald-hartwig-xgb-model.json을 사용한 회귀 모델이다.

표 5. 수율 판정 결과

| 단계 | Yield-BERT 출력(%) | DRFP 출력(%) | Yield-BERT 적용 가능 | DRFP 적용 가능 | 판정 사유 |
|---|---|---|---|---|---|
| 1 | 51.1 | 61.5 | 아니오 | 아니오 | 에터 형성 (Buchwald-Hartwig 아님) |
| 2 | 32.88 | 62.2 | 아니오 | 아니오 | 아민 N-알킬화 (Buchwald-Hartwig 아님) |

각 단계의 반응 유형은 모두 Buchwald–Hartwig 커플링 학습 범위 밖이며, 입력 반응 SMILES에 촉매·리간드·염기 성분이 포함되지 않아 두 모델 모두 수율 적용 범위 밖(applicable_as_yield_prediction: false)으로 판정되었다. 따라서 원시 수치는 진단값으로만 표기하고, 보고 수율은 "예측하지 못함"으로 처리한다. 단계 수율을 곱한 전체 수율이나 수율에 따른 경로 순위는 산출하지 않는다.

### 4.2 적용 범위 판정 및 대조군 오차 분석

적용 범위 판정을 위해 각 모델에 대해 (1) 반응 유형이 모델 학습 범위 안에 있는지, (2) 입력 구성(조건 성분 포함 여부)이 학습 입력과 같은지 두 기준을 확인하였다. 두 기준 모두 "예"일 때만 해당 값을 수율로 보고한다.

표 6. 적용 범위 요약

| 모델 | 학습 반응 유형 | 1단계 적용 | 2단계 적용 | 1단계 사유 | 2단계 사유 |
|---|---|---|---|---|---|
| Yield-BERT | Buchwald–Hartwig 커플링 | 아니오 | 아니오 | 에터 형성 (Buchwald-Hartwig 아님) | 아민 N-알킬화 (Buchwald-Hartwig 아님) |
| DRFP + XGBoost | Buchwald–Hartwig 커플링 | 아니오 | 아니오 | 에터 형성 (Buchwald-Hartwig 아님) | 아민 N-알킬화 (Buchwald-Hartwig 아님) |

학습 범위 안 대조군( Buchwald–Hartwig 커플링) 3건에 대한 Yield-BERT 예측 오차는 아래와 같다.

| 대조군 | 실측 수율(%) | 예측 수율(%) | 절대 오차(%p) |
|---|---|---|---|
| A | 73.14 | 83.52 | 10.38 |
| B | 57.55 | 52.44 | 5.11 |
| C | 27.05 | 56.7 | 29.65 |

대조군 C에서 실측 27.05% 대비 예측 56.70%로 29.65 %p의 큰 과대 오차가 관찰되었고, 대조군 B(실측 57.55%, 예측 52.44%)와 C 간 순위가 뒤바뀌었다. 그러나 3건의 소표본만으로 모델 전반의 경향을 일반화하지 않으며, 전체 시험 세트 지표(MAE·R²) 확인이 필요하다.

![그림 3. Yield-BERT 예측 수율 대조.](figures/fig3_yieldbert.png){width=13.5}

---

## 5. 합성 실험에 대한 결론

### 5.1 단계별 최종 합성 설계

1단계(윌리엄슨 에터 합성)는 에탄올 + 탄산칼륨 조건은 ASKCOS·Parrot 공통 USPTO 패턴 합의로 보조적 근거를 확보하였으나, 에탄올이 양성자성 용매로서 SN2 반응성 저하 및 에톡시화 부반응 가능성이 있으므로 DMF, 아세토나이트릴 등 극성 비양성자성 용매와의 실험적 대조가 필요하다. MOPAC PM6 추정 pKa 8.860(탄산칼륨 짝산 HCO₃⁻ 참고 pKa 10.3 대비 1.44 낮음)은 정성적 1차 지표로 탈양성자화 가능성을 뒷받침하나, PM6 반경험적 오차 범위(차이 1.44)와 비수용매(에탄올) 효과를 고려한 실험적 확인이 필요하다. 1단계 예측 온도는 38.07°C로 온화하므로 반응 속도에 따라 가온·환류 최적화가 필요할 수 있다.

2단계(아민 N-알킬화)는 ASKCOS가 아세토나이트릴 + 탄산칼륨 + 요오드화 나트륨, Parrot이 DMF + 트라이에틸아민으로 용매 선택에서 불일치하였다. 탄산칼륨의 역할은 HBr 중화 및 피페라진 2차 아민의 암모늄염 비활성화 억제로, 1단계 페놀 pKa 근거와 엄격히 구분된다. 2단계 예측 온도 36.66°C 역시 온화하므로 SN2 반응 속도에 따른 최적화가 필요하다. HBr 중화 부산물은 브로민화칼륨(KBr)이며, 용매 끓는점(BP)은 EPI Suite 실험값을 근거로 에탄올 78.20°C, DMF 153.0°C만 인용할 수 있다. 아세토나이트릴의 끓는점 수치는 근거 파일에 존재하지 않으므로 임의로 기재하지 않는다.

### 5.2 원자 경제성 및 공정 리스크

표준 IUPAC 원자량 기준 화학량론적 원자 경제성은 1단계 78.66%, 2단계 84.71%, 전체 73.48%이며 부산물은 2 HBr(161.82 g/mol)이다. 이는 용매·염기(K₂CO₃)·첨가제(NaI)·과량 시약·정제 폐기물이 제외된 화학양론적 이론값으로, 실제 공정 효율은 실험 후 PMI 또는 E-factor로 평가해야 한다. 두 단계 모두 브로민화수소(HBr) 이탈만 수반하므로 원자 경제성 자체는 양호하나, 공정 측면에서는 이합체화 리스크를 고려해야 한다. 2단계 피페라진 2차 아민이 과량 존재할 경우 이합체화가 발생할 수 있으므로, 비대칭 이탈기 시약(예: 1-브로모-4-클로로뷰테인) 검토 및 과량 투입 전략 등의 정성적 대안을 고려할 수 있다. 단, 본 보고서는 임의 당량 수치를 기재하지 않으며, 모델이 수율을 예측하지 못하므로 실험 전 원천 문헌(Oshiro et al., 1998, J. Med. Chem.)의 조건·수율과 대조가 필수적이다.

표 7. 최종 합성 설계 요약

| 단계 | 반응 | 채택 용매·염기 | 첨가제 | 예측 온도(°C) | 비고 |
|---|---|---|---|---|---|
| 1 | 윌리엄슨 에터 합성 | 에탄올 + 탄산칼륨(합의), DMF·아세토나이트릴 대조 필요 | 없음 | 38.07 | 에탄올 부반응 가능성, 가온·환류 최적화 검토 |
| 2 | 아민 N-알킬화 | ASKCOS: 아세토나이트릴 + 탄산칼륨 / Parrot: DMF + 트라이에틸아민(불일치) | NaI (ASKCOS 1순위) | 36.66 | 용매 불일치, KBr 부산물, 가온·환류 최적화 검토 |

표 8. 공정 리스크 및 대응

| 리스크 | 내용 | 대응 방향 |
|---|---|---|
| 이합체화 | 2단계 피페라진 2차 아민 과량 시 분자 간 알킬화로 이합체 생성 가능 | 비대칭 이탈기 시약(1-브로모-4-클로로뷰테인 등) 검토, 단계적 투입 전략 등 정성적 대안 검토 |
| 용매 선택 불확실성 | 1·2단계 모두 모델 간 용매 합의 부재 또는 제한적 합의 | 극성 비양성자성 용매(DMF·아세토나이트릴) 실험적 대조 |
| 온도 최적화 | 예측 온도가 SN2 반응에 비교적 온화함 | 반응 진행 모니터링 후 가온·환류 조건 최적화 |
| 수율 예측 불가 | 두 수율 모델 모두 적용 범위 밖 | 실험 전 원천 문헌( Oshiro et al., 1998) 조건·수율 대조 필수 |

---

## 6. 모델의 성능과 한계

### 6.1 SynthEx 중단 및 구조 오인

SynthEx는 AiZynthFinder와 동일한 표준 SMILES를 입력하였으나, `reviewed_routes` 단계에서 ToolCall arguments dict ValidationError(`Input should be a valid dictionary [type=dict_type, input_value='{}', input_type=str]`)로 중단되었다. 완료 단계는 `strategies`(48.42초)와 `routes`(269.54초)이며, 중단 단계는 `reviewed_routes`(212.38초)이다. `routes.json`에서 구조 오인 사례로, 아리피프라졸의 4탄소 뷰틸 사슬(C10–C13)을 3탄소 프로필 사슬로, 3,4-다이하이드로퀴놀린-2(1H)-온 골격을 tetrahydroisoquinolinone으로, 2,3-다이클로로페닐 치환기를 2,6-dichlorophenyl로 오인하였다. 이는 입력 오류가 아닌 LLM 해석 한계로, 1회 실행 사례이다. 반복 실행 재현성 검증이 향후 과제이다.

### 6.2 Parrot 온도 미예측

Parrot 공개 USPTO 설정(configs/config_inference_use_uspto.yaml)은 반응 온도를 예측하지 않는다. 이에 따라 온도는 ASKCOS 예측값(K → °C 환산)으로만 사용하고, Parrot 출력은 용매·시약·촉매 비교에 한정한다.

### 6.3 수율 범위 밖 및 대조군 오차

Yield-BERT(1단계 51.1%, 2단계 32.88%)와 DRFP + XGBoost(1단계 61.5%, 2단계 62.2%) 모두 Buchwald–Hartwig 커플링 학습 범위 밖이며, 조건 성분이 입력되지 않아 적용 범위 밖이다. 원시 수치는 진단값으로만 사용되며 수율로 보고하지 않는다. 학습 범위 안 대조군 C에서 29.65 %p의 큰 과대 오차 및 B/C 순위 역전이 관찰되었으나, 소표본 한계로 전체 경향을 일반화하지 않는다.

### 6.4 EPI Suite 미등록

1단계 출발물질 7-하이드록시-3,4-다이하이드로퀴놀린-2(1H)-온(CAS 22246-18-0)과 2단계 출발물질 1-(2,3-다이클로로페닐)피페라진(CAS 41202-77-1)은 EPI Suite 실험값 DB에서 미등록(HTTP 404)으로 반환되었다. 추정값이나 임의 수치를 생성하지 않고 미조회로 기록하며, 상 상태를 단정하지 않는다. 실험 전 문헌 융점 및 용해도 별도 확인이 필요하다.

표 9. 실패·한계 요약

| 모델 | 실패·한계 내용 | 세부 |
|---|---|---|
| SynthEx | reviewed_routes 단계 ValueError 중단, 구조 오인 | ToolCall arguments dict ValidationError, 뷰틸→프로필·퀴놀리논→테트라하이드로이소퀴놀리논·2,3→2,6-다이클로로페닐 오인, 동일 SMILES 입력(LLM 해석 한계), 1회 실행 |
| Parrot | 온도 미예측 | 공개 USPTO 설정, 온도는 ASKCOS 값만 사용 |
| Yield-BERT | 적용 범위 밖, 대조군 C 과대 오차 | 1단계 51.1%, 2단계 32.88% 진단값, 대조군 C 29.65 %p 오차, B/C 순위 역전 |
| DRFP + XGBoost | 적용 범위 밖 | 1단계 61.5%, 2단계 62.2% 진단값, Buchwald–Hartwig 아님 |
| EPI Suite | 출발물질 2종 DB 미등록 | 7-하이드록시-3,4-다이하이드로퀴놀린-2(1H)-온, 1-(2,3-다이클로로페닐)피페라진, 미조회·상 상태 미확인 |

---

## 7. 사용한 모델과 설정

6개 모델에 대해 모두 실행을 시도하였으며, 이 중 5개 모델은 결과 산출까지 완료하였고 SynthEx는 `reviewed_routes` 단계에서 오류로 중단되었다. 모델별 저장소, 설정, 실행 여부는 표 10과 같다.

표 10. 모델 실행 현황

| 모델 | 역할 | 실행 여부 | 저장소 | 설정·비고 |
|---|---|---|---|---|
| AiZynthFinder | 합성 경로 | 실행 완료 | https://github.com/MolecularAI/aizynthfinder | USPTO expansion/filter policy + ZINC stock, 2단계 solved 경로 채택 |
| SynthEx | 합성 경로 | 실행 완료 (부분 실패) | https://github.com/schwallergroup/synthex/tree/submission | strategies·routes 완료, reviewed_routes 단계에서 ToolCall arguments dict ValidationError로 실패(manifest.json 보존) |
| ASKCOS context_recommender | 합성 조건 | 실행 완료 | https://gitlab.com/mlpds_mit/askcosv2/context_recommender | step1, step2 각각 top-3 수집 완료, Docker localhost:9901/api/v2/condition/FP |
| Parrot | 합성 조건 | 실행 완료 | https://github.com/wangxr0526/Parrot | configs/config_inference_use_uspto.yaml, 온도 미예측 |
| Yield-BERT (rxn_yields) | 산출율(수율) | 실행 완료 | https://github.com/rxn4chemistry/rxn_yields | FullCV_01_split_2768/checkpoint-1730-epoch-10, 두 단계 모두 적용 범위 밖 |
| DRFP + XGBoost | 산출율(수율) | 실행 완료 | https://github.com/reymond-group/drfp | 2048-bit DRFP + buchwald-hartwig-xgb-model.json, 두 단계 모두 적용 범위 밖 |

본 보고서의 재현성 기준 설정은 다음과 같다. 보고서 작성 모델은 Upstage Solar Pro 4(`upstage/solar-pro4`, `reasoning_effort: medium`)이며, 기준 에이전트 하네스는 OpenCode이다. 입력 데이터 디렉터리는 `results/aripiprazole/`이며, 기존 `report/report_*.md` 비교본을 참조하지 않고 오직 본 SKILL.md와 `results/aripiprazole/` 원본 데이터 및 `report/figures/` 이미지만 근거로 `report/report.md`를 신규 작성하였다. LLM의 비결정성으로 인해 문장 표현은 소폭 달라질 수 있으나, 같은 입력과 동일 설정으로 다시 작성했을 때 채택 경로, 조건 후보, 수율 판정, 핵심 수치, 표·그림 구성, 참고문헌, 최종 결론이 일관되게 재현되도록 설계되었다.

---

## 8. 심화 분석 (가산점 항목)

### Discovery Studio Visualizer 및 3D CPK 입체 접근성

![그림 4. 1단계 중간체 반응 중심(C13)의 3D CPK 입체 접근성 분석.](figures/fig4_3d_cpk.png){width=11.5}

1단계 중간체 7-(4-브로모뷰톡시)-3,4-다이하이드로퀴놀린-2(1H)-온(`O=C1CCc2ccc(OCCCCBr)cc2N1`)의 반응 중심(C13)과 이탈기(Br)에 대해 Discovery Studio Visualizer로 15개 다중 컨포머의 3D CPK 입체 접근성을 분석하였다. 반응 중심 C13과 직접 결합한 원자(C13 및 결합한 C·H·Br)는 계산에서 제외하였으며, `1.83 Å` 및 `1.26 Å`는 반응 중심 C13에서 잰 거리가 아니라 이탈기(Br) 결합 반대 방향 `3.0 Å` 배면 접근 지점(probe 반경 `3.5 Å`)에서 가장 가까운 비결합 원자까지의 거리이다[9].

 sterics_3d.json에 따르면 평균 혼잡 원자 수 3.93, 최소 2, 최대 12이며 평균 최근접 원자 거리는 1.83 Å, 최소 1.26 Å이다. 판정 기준은 평균 혼잡 원자 수 2.0개 미만이면 열려 있음, 2.0개 이상이면 부분 가려짐으로, 본 중간체는 평균 3.93으로 부분 가려짐으로 판정되었다. 1차 알킬 브로마이드는 본래 SN2에 유리한 구조이나, 유연한 부톡시 사슬의 접힘으로 일부 컨포머에서 배면 혼잡이 발생함을 시사한다. 반응 중심의 입체 접근성이 완전히 열려 있지 않으므로, 실제 반응 속도에 컨포머 분포와 배면 접근 가능성이 영향을 줄 수 있다.

### EPI Suite 물질 상태 분석

![그림 5. EPI Suite 실험 물성 기반 액체 온도 구간(MP~BP)과 예측 반응 온도 비교.](figures/fig5_episuite_temp_window.png){width=13.5}

EPI Suite Web Beta(1.1.0 / MPBPWIN v1.44)를 이용하여 반응 온도에서의 물질 상태를 검토하였다[8]. 1단계 ASKCOS 예측 온도 38.07°C, 2단계 36.66°C에서 각 물질의 상 상태를 확인한 결과는 아래와 같다. 1,4-다이브로모뷰테인(MP -16.50°C, BP 197.0°C)과 에탄올(MP -114.0°C, BP 78.20°C), DMF(MP -60.30°C, BP 153.0°C)는 모두 예측 반응 온도에서 액체 상태로, 반응 온도 38.07°C 및 36.66°C가 각각 에탄올과 DMF의 끓는점 미만임을 확인하였다. 반면 7-하이드록시-3,4-다이하이드로퀴놀린-2(1H)-온(CAS 22246-18-0)과 1-(2,3-다이클로로페닐)피페라진(CAS 41202-77-1)은 EPI Suite 실험값 DB에서 미등록(HTTP 404)으로 반환되어 상 상태를 단정하지 않고 "상 상태 미확인(실험 전 문헌 융점 및 용해도 별도 확인 필요)"으로 기록한다.

### MOPAC 양자 계산 (pKa 및 HOMO-LUMO)

![그림 6. MOPAC PM6 양자 계산 기반 1단계 기질의 pKa 평형 및 HOMO–LUMO 에너지 준위.](figures/fig6_mopac_pka_homo_lumo.png){width=13.5}

7-하이드록시-3,4-다이하이드로퀴놀린-2(1H)-온(`O=C1CCc2ccc(O)cc2N1`)에 대해 MOPAC 23.2.5, PM6 OPT PKA CHARGE=0 방법으로 양자 계산을 수행하였다[7]. 페놀성 O–H의 PM6 추정 pKa는 8.860이며, 탄산칼륨(K₂CO₃)의 짝산 HCO₃⁻ 참고 pKa 10.3과 비교하여 1.44 낮다. 이는 정성적 1차 지표상 탈양성자화가 가능할 것임을 시사하며, 탄산칼륨이 염기로 권장된다. 다만 PM6 pKa는 수용액 기준 반경험적 추정값이므로 비수용매(에탄올) 효과와 반경험적 오차 범위(차이 1.44)를 고려한 실험적 확인이 필요하며, 정성적 1차활로만 활용해야 한다.

중성 기질의 전자 구조는 HOMO -8.878 eV, LUMO -0.268 eV, 에너지 갭 8.610 eV, 생성열 -76.29 kcal/mol(-319.21 kJ/mol)로 산출되었다. 페놀·페녹사이드 음이온 대조 계산 없이는 탈양성자화 후 전자 주개 활성 변화를 정량 단정할 수 없으므로, 음이온 상태의 추가 MOPAC 계산이 필요하다.

표. MOPAC PM6 계산 결과 요약

| 항목 | 값 |
|---|---|
| 분자 | 7-하이드록시-3,4-다이하이드로퀴놀린-2(1H)-온 |
| SMILES | `O=C1CCc2ccc(O)cc2N1` |
| MOPAC 버전 | 23.2.5 |
| 방법 | PM6 OPT PKA CHARGE=0 |
| 전하 검사 | NO CHARGES FOUND (정상) |
| OH 수소 원자 인덱스 | 19 |
| 계산된 pKa (PM6) | 8.860 |
| 권장 염기 | K₂CO₃ (탄산칼륨) |
| 염기 짝산 | HCO₃- |
| 짝산 pKa 참고 | 10.3 |
| ΔpKa | 1.44 |
| 탈양성자화 가능(정성) | 가능 (pKa 8.860 < HCO₃- pKa 10.3) |
| 최종 생성열 | -76.29 kcal/mol (-319.21 kJ/mol) |
| 이온화 퍼텐셜 | 8.878 eV |
| HOMO | -8.878 eV |
| LUMO | -0.268 eV |
| HOMO-LUMO 갭 | 8.610 eV |

### 하네스별 결과 비교 및 스킬 프롬프트 개선

`extra/harness_comparison.json`이 존재하며, 동일 SKILL.md(v3)와 Solar Pro 4로 OpenCode, Pi 1.10.0, Feynman 3종 하네스를 비교하였다.

![그림 7. SKILL 프롬프트 개선(v1→v2→v3) 및 에이전트 하네스 3종(OpenCode · Pi · Feynman) 정량 비교.](figures/fig7_harness_tuning_comparison.png){width=13.5}

표. 하네스 3종 정량 비교

| 하네스 | 환경 | 출력 파일 | 줄 수 | 바이트 수(B) | 표 수 | 삽입 그림 | 확인 수치 | 미근거 수치 | 화학 환각 | 비고 |
|---|---|---|---|---|---|---|---|---|---|---|
| OpenCode | Windows PowerShell | report/report_opencode_v2.md | 199 | 18249 | 7 | 5 | 89 | 0 | 0 | 규칙 준수 최상, 8절 상위 제목 생략 |
| Pi (v1.10.0) | Windows PowerShell + Portable Git Bash | report/report_pi.md | 237 | 25171 | 7 | 5 | 121 | 0* | 0 | 첫 실행 안정성 높음, API compat 수동 설정 필요 |
| Feynman | Windows PowerShell (feynman -p) | report/report_feynman.md | 264 | 27088 | 10 | 5 | 130 | 0* | 0 | 표 10개로 구조화 우수, 기존 파일 존재 시 복사 편향, 세부 화학 서술 오기 2건 |

* Pi·Feynman의 미근거 수치 5건은 모두 이미지 너비 표기 `{width=80%}`의 숫자 80이며, 실제 화학·모델 수치 환각은 0건이다.

프롬프트 v1 → v2 → v3 개선 과정을 통해 미근거 수치 9건(v1) → 0건(v2)으로 개선되었다.

표. SKILL 프롬프트 개선 전후

| 버전 | 하네스 | 줄 수 | 확인 수치 | 미근거 수치 | 주요 변경 |
|---|---|---|---|---|---|
| v1 | OpenCode | 243 | 98 | 9 | 초기 지침(소수 반올림·미근거 끓는점 억제 규칙 미흡, 8.1~8.5 소제목 사용, fig4 누락, 완료 점검 본문 유입) |
| v2 | OpenCode | 199 | 89 | 0 | 임의 반올림·외부 수치 금지, 번호 없는 소제목, 그림 5종 삽입 강제, 중성 친핵체·반응 중심 C13 통일, 완료 점검 본문 제외 |
| v3 | OpenCode (reasoning_effort: medium) | — | — | 0 | 모델명·추론 레벨 재현 명세 추가, 검증 참고문헌 [1]~[12] 인용, 논문식 학술 평서체 통일, 마크다운 제목(#/##/###) 강제, 그림 번호 1-A~8 순차 정렬, 추가 Plot 4종 및 원자 경제성·공정 리스크·적용 범위 표 반영 |

중요한 해석 한계: (1) 미근거 수치 0건은 자동 수치 검증 기준의 수치 무결성을 의미할 뿐 화학 서술의 정확성(예: Feynman의 세부 화학 오기 2건)까지 자동 보증하는 것은 아니다. (2) 각 하네스 1회 실행 결과이므로 절대적 순위가 아니라 동일 조건에서의 사례 관찰로 서술한다.

### 유도체 확장 대조 (브렉스피프라졸)

![그림 8. 도메인별 수율 예측 모델(Yield-BERT vs DRFP) 출력 및 예측 괴리 비교.](figures/fig8_yield_model_disagreement.png){width=13.5}

아리피프라졸의 2,3-다이클로로페닐 고리를 벤조[b]티오펜 고리로 치환하고 퀴놀리논–부톡시–피페라진 기본 골격을 유지한 후속 비정형 항정신병 약물인 브렉스피프라졸(알츠하이머 치매 관련 초조 증상 최초 FDA 승인, 2023년 5월 11일)로 수율 예측 모델을 확장 대조하였다[11]. 두 물질의 Morgan Tanimoto 유사도(2-레이어)는 0.4342이다.

브렉스피프라졸의 벤조[b]티오펜-피페라진 C–N 결합 형성 단계에 대해 Buchwald–Hartwig 커플링 반응 유형으로 Yield-BERT와 DRFP + XGBoost를 적용하였다. Yield-BERT 출력은 57.55%, DRFP + XGBoost 출력은 50.47%로 두 모델 간 격차는 7.08 %p이다. 이는 아리피프라졸 2단계(아민 N-알킬화, 학습 범위 밖)에서 관찰된 Yield-BERT 32.88%와 DRFP 62.2%의 격차 29.32 %p보다 작게 나타났다.

표. 브렉스피프라졸 수율 모델 확장 대조

| 항목 | 값 |
|---|---|
| 기준 약물 | 아리피프라졸 (aripiprazole) |
| 확장 약물 | 브렉스피프라졸 (brexpiprazole) |
| 확장 약물 설명 | 아리피프라졸의 2,3-다이클로로페닐 고리를 벤조[b]티오펜 고리로 치환, 퀴놀리논–부톡시–피페라진 골격 유지, 알츠하이머 치매 관련 초조 최초 FDA 승인 |
| 확장 약물 SMILES | `O=c1ccc2ccc(OCCCCN3CCN(c4cccc5sccc45)CC3)cc2[nH]1` |
| Morgan Tanimoto 유사도(R2) | 0.4342 |
| Buchwald–Hartwig 단계 | `Brc1cccc2sccc12.N1CCNCC1>>c1cc2ccsc2c(N2CCNCC2)c1` |
| Yield-BERT 수율(%) | 57.55 |
| DRFP + XGBoost 수율(%) | 50.47 |
| 모델 간 격차(%p) | 7.08 |
| 아리피프라졸 1단계 격차(%p) | 10.40 |
| 아리피프라졸 2단계 격차(%p) | 29.32 |
| 반응 유형 범위 내 여부 | 범위 내 (Buchwald–Hartwig) |
| 적용 판정 | 부분 적용 (반응 유형 범위 내, 기질 외삽 한계 및 조건 성분 미입력) |

해석 시 유의점: (1) 단일 사례 1건만으로 "예측 일관성이 회복되었다"거나 정확도가 보장된다고 과장하지 않는다. (2) 학습 Buchwald–Hartwig HTE 데이터는 제한된 아민·아릴 할라이드 중심이므로 피페라진(2차 고리형 아민)과 벤조[b]티오펜 브로마이드 조합은 기질 공간 외삽 한계가 존재한다. (3) 브렉스피프라졸 Yield-BERT 출력값(57.55%)은 정규화 원시 출력이 별도 기록되지 않았고 대조군 B 실측값(57.55%)과 동일하므로, 재추론 검증이 필요한 단일 참고값으로만 제시한다. (4) 조건 성분(촉매·리간드·염기)이 입력되지 않아 완전한 적용이 아니라는 점에서 부분 적용 판정에 그친다.

---

## 9. 참고문헌

1. Genheden, S.; Thakkar, A.; Chadimová, V.; Reymond, J.-L.; Engkvist, O.; Bjerrum, E. AiZynthFinder: a fast, robust and flexible open-source software for retrosynthetic planning. *J. Cheminform.* 2020, 12, 70. https://github.com/MolecularAI/aizynthfinder
2. Schwaller Group. Strategy-first synthesis planning for complex natural products (SynthEx). *arXiv* 2026, arXiv:2608.07454. https://github.com/schwallergroup/synthex/tree/submission
3. Gao, H.; Struble, T. J.; Coley, C. W.; Wang, Y.; Green, W. H.; Jensen, K. F. Using Machine Learning to Predict Suitable Conditions for Organic Reactions. *ACS Cent. Sci.* 2018, 4(11), 1465–1476. https://gitlab.com/mlpds_mit/askcosv2/context_recommender
4. Wang, X.; Hsieh, C.-Y.; Yin, X.; Wang, J.; Li, Y.; Deng, Y.; Jiang, D.; Wu, Z.; Du, H.; Chen, H.; Li, Y.; Liu, H.; Wang, Y.; Luo, P.; Hou, T.; Yao, X. Generic Interpretable Reaction Condition Predictions with Open Reaction Condition Datasets and Unsupervised Learning of Reaction Center (Parrot). *Research* 2023, 6, 0231. https://github.com/wangxr0526/Parrot
5. Schwaller, P.; Vaucher, A. C.; Laino, T.; Reymond, J.-L. Prediction of chemical reaction yields using deep learning (Yield-BERT). *Mach. Learn.: Sci. Technol.* 2021, 2(1), 015016. https://github.com/rxn4chemistry/rxn_yields
6. Probst, D.; Schwaller, P.; Reymond, J.-L. Reaction classification and yield prediction using the differential reaction fingerprint DRFP. *Digit. Discov.* 2022, 1(2), 91–97. https://github.com/reymond-group/drfp
7. Stewart, J. J. P. Optimization of parameters for semiempirical methods V: Modification of NDDO approximations and application to 70 elements (MOPAC PM6). *J. Mol. Model.* 2007, 13, 1173–1213.
8. U.S. Environmental Protection Agency (EPA). *Estimation Programs Interface Suite™ (EPI Suite™) Web Beta (1.1.0 / MPBPWIN v1.44)*. https://episuite.dev
9. Dassault Systèmes BIOVIA. *Discovery Studio Visualizer*.
10. Oshiro, Y.; Sato, S.; Kurahashi, N.; Tanaka, T.; Kikuchi, T.; Tottori, K.; Uwahodo, Y.; Nishi, T. Novel Antipsychotic Agents with Dopamine Autoreceptor Agonist Properties: Synthesis and Pharmacology of 7-[4-(4-Phenyl-1-piperazinyl)butoxy]-3,4-dihydro-2(1H)-quinolinone Derivatives. *J. Med. Chem.* 1998, 41(5), 658–667.
11. U.S. Food and Drug Administration (FDA). *FDA Approves First Drug to Treat Agitation Symptoms Associated with Dementia due to Alzheimer's Disease (Rexulti / brexpiprazole)*. FDA Press Announcement, May 11, 2023. https://www.fda.gov/news-events/press-announcements/fda-approves-first-drug-treat-agitation-symptoms-associated-dementia-due-alzheimers-disease
12. Trost, B. M. The Atom Economy—A Search for Synthetic Efficiency. *Science* 1991, 254(5037), 1471–1477.
