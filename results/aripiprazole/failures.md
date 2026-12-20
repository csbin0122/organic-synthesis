# 실패 및 적용 한계 기록 (아리피프라졸)

## 1. SynthEx (`reviewed_routes` 단계 실패 및 구조 오인)

- **실행 환경**: `synthex-py311` (Solar Pro 4 API, `run_id: 318319c2557eab23`)
- **입력 확인**: AiZynthFinder와 동일한 표준 SMILES(`O=C1CCc2ccc(OCCCCN3CCN(c4cccc(Cl)c4Cl)CC3)cc2N1`)를 입력했음을 원본 기록에서 확인함(입력 오류가 아닌 LLM 해석 한계; 1회 실행 사례).
- **완료 단계**: `strategies` (`48.42`초), `routes` (`269.54`초)
- **중단 단계**: `reviewed_routes` (`212.38`초)
- **오류 메시지**: `ValueError: every item in stage 'reviewed_routes' failed; first failure was ValidationError: 1 validation error for ToolCall arguments Input should be a valid dictionary [type=dict_type, input_value='{}', input_type=str]`
- **구조 오인 사례 (`routes.json`)**: `O9-C10` 에터 결합 절단 제안 과정에서 실제 아리피프라졸의 4탄소 뷰틸 사슬(`C10–C13`)을 3탄소 프로필 사슬(`3-halopropylpiperazine`)로, `3,4-다이하이드로퀴놀린-2(1H)-온` 골격을 `tetrahydroisoquinolinone`으로, `2,3-다이클로로페닐` 치환기를 `2,6-dichlorophenyl`로 오인했다.

## 2. Parrot (온도 미예측)

- **사례**: 공개 USPTO 설정(`configs/config_inference_use_uspto.yaml`)은 반응 온도를 예측하지 않는다.
- **처리**: 온도는 ASKCOS 예측값(K → °C 변환)만 사용하고, Parrot 출력은 용매·시약·촉매 비교에 한정한다.

## 3. Yield-BERT 및 DRFP + XGBoost (수율 적용 범위 밖)

- **사례**: 1단계(윌리엄슨 에터 합성)와 2단계(아민 N-알킬화) 모두 Buchwald–Hartwig 커플링 학습 범위 밖이며, 입력 반응 SMILES에 촉매·리간드·염기 성분이 포함되지 않았다.
- **원시 출력값**: Yield-BERT 1단계 `51.10%`, 2단계 `32.88%` / DRFP + XGBoost 1단계 `61.5%`, 2단계 `62.2%`.
- **처리**: 적용 판정을 모두 `아니오`로 기록하고, 원시 수치는 진단값으로만 표기하며 보고 수율은 `예측하지 못함`으로 처리한다.
- **학습 범위 안 대조군 오차 (Yield-BERT)**: 대조군 C에서 실측 `27.05%` 대비 예측 `56.70%`(절대 오차 `29.65` %p)로 과대 예측하며 조합 B와 C의 순위가 뒤바뀌었다.

## 4. EPI Suite Web Beta (출발물질 2종 DB 미등록)

- **사례**: 1단계 출발물질 `7-하이드록시-3,4-다이하이드로퀴놀린-2(1H)-온` (CAS `22246-18-0`)과 2단계 출발물질 `1-(2,3-다이클로로페닐)피페라진` (CAS `41202-77-1`)은 EPI Suite 실험값 DB에서 미등록(`HTTP 404`)으로 반환되었다.
- **처리**: 추정값이나 임의 수치를 지어내지 않고 미조회로 기록한다.
