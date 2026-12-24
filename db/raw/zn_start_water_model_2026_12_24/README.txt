Zn 배터리 — 시작 구조를 xTB 로 이완할 때 물 모형을 COSMO 로 할지 ALPB 로 할지 견준 시험 (2026-12-24)

왜 = 카드 개정 1 은 이완의 물 모형을 ALPB 에서 COSMO 로 바꿨다 (ALPB 는 I3- 를 수소에, -COO- 를 옆 -COOH 의 탄소에 잘못 붙인다). Zn 이 붙은 종에서도 COSMO 쪽 구조가 나쁘지 않은지 시작 구조를 만들기 전에 본다
첫 시험 = 같은 시작을 두 모형으로 따로 이완한 짝 (a = ALPB · c = COSMO) 을 r2SCAN-3c · SMD 물 단일점으로 견줬다: 주 숫자의 종 [Zn(H2O)5 · 가운데 -COO- 토막 (n 3)]+ 여섯 짝 · 사슬 1 짜리 네 짝
  규칙 = rule_1_six_pairs.txt (짝 하나를 본 뒤, 나머지를 보기 전에 적음)
  결과 = python3 compare.py. 같은 모양인 세 짝의 평균 +0.045 eV (COSMO 가 높다 · 넘지 말아야 할 것 0.03) -> (a) 에 걸렸다. 가장 낮은 것끼리는 +0.035 eV (0.05 안) -> (b) 에는 안 걸렸다. 짝마다 +0.27 에서 -0.11 eV 까지 갈린다
  -> 여섯 짝으로 정하지 않는다. 처음 보는 시작 96 개로 크게 다시 견준다
큰 비교 = rule_2_larger_comparison.txt (큰 비교의 숫자를 하나도 보기 전에 적음 · 이 폴더의 첫 커밋이 그 증거다). 시작은 rule_two_steps.txt 의 두 걸음 시험과 같은 96 개를 쓴다
  길 셋 = S (전부 COSMO) · T1 (전부 ALPB) · T2 (ALPB 로 이완한 뒤 낮은 열 개만 COSMO). 길마다 점수가 낮은 셋씩, 모두 아홉 모양을 DFT 로 견줬다
  결과 = python3 compare.py. 규칙 1: DFT 최저는 COSMO 쪽이 0.023 eV 낮다 (0.05 안) -> COSMO 를 그대로 쓴다
         규칙 2: 두 걸음의 DFT 최저는 한 걸음보다 0.011 eV 높다 (0.05 안) · 점수 조건 둘도 안 -> Zn 이 붙은 종의 시작 구조는 두 걸음 (tools/zn/zn_search.py --two_step) 으로 만든다. Zn 이 없는 종은 한 걸음 그대로다
같이 봐야 할 것 = 줄을 세우는 점수는 COSMO 구조를 DFT 보다 평균 0.075 eV 좋게 본다 (사슬 1 짜리는 0.031). 그래서 점수는 한 모형 안에서만 고르고, 모형끼리는 DFT 로 견준다
파일 = dft_pairs.csv (DFT 에너지와 점수 · Eh) · shapes_pairs_zn3.xyz · shapes_pairs_zn1.xyz (좌표 · Å)
      큰 비교: dft_nine.csv (아홉 모양의 DFT 와 점수 · Eh) · shapes_nine.xyz · lowest_ten.csv (길마다 점수가 낮은 열) · relaxations_202.jsonl.xz (이완 202 개의 마지막 좌표와 점수) · two_step_test.py (돌린 스크립트)
DFT = PySCF 2.15.1 · db/raw/zn_start_score_test_2026_12_24/dft_single_point.py 와 같은 스크립트 (격자 (50, 194) · SCF 1e-6 — 차 0.01 eV 쯤까지 믿는다)
점수 = g-xTB 기체 에너지 + (GFN2-xTB 의 CPCM-X 물 - GFN2-xTB 의 기체) · xtb 6.7.1 (26dd68d) · tools/zn/zn_search.py 의 score
못 하는 것 = 구조를 DFT 로 이완하지 않았다 · 진동 없음 · 결합 세기나 용매화 값이 아니다 (시작 구조를 고르는 방법의 시험이다)
