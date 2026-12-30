# 배치 451 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-30 · 듀엣2 · SIB-2)

대상: `liu2017_ec_pc_vc_es_ps_fec_reduction_na_dft` · SIB-2 (소듐 이온전지 축 · 액체 전해질 환원 계산)
서지: Qi Liu, Daobin Mu (교신), Borong Wu (교신), Lei Wang, Liang Gai, Feng Wu, *Density Functional Theory Research into the Reduction Mechanism for the Solvent/Additive in a Sodium-Ion Battery*, *ChemSusChem* 10 (2017) 786–796 · DOI 10.1002/cssc.201601356

고립 분자 덩어리의 DFT 만 — 주기 계산 0 · MD 0 · 실험 0 · DEM 0 · MPM 0 · 가압 0.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음.

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음.

## c — 항복·경도·크리프와 환산

이 배치에 없음.

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음.

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음.

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음.

## g — 2D → 3D 전이

이 배치에 없음.

## h — DEM 에서 FE · MPM 으로 넘긴 선례

이 배치에 없음.

## i — 복합 양극 (AM + SE) 의 압력별 기공

이 배치에 없음.

## j — 카드가 스스로 적은 한계 가운데 가압 · 탈압과 닿는 것

이 배치에 없음.

## k — DEM 의 한계

이 배치에 없음.

## l — 소성변형이 왜 어려운가

이 배치에 없음.

## m — 받아들일 통찰

- [m] `liu2017_ec_pc_vc_es_ps_fec_reduction_na_dft` (Liu et al. 2017 ChemSusChem) | 관측량 정의 — '환원되는 차례' 는 어느 단계의 어느 양인지 표 머리에 적는다. 이 논문의 카보네이트끼리 1전자 차례 VC > PC > EC 는 고리가 열린 라디칼 둘이 붙는 단계의 기체 ΔG (−105.14 · −90.98 · −66.18 kcal/mol) 이고, 같은 표로 전자 하나 + 고리 열림을 재면 EC > PC > VC (기체 ΔG −142.88 · −140.94 · −127.85 · 용매도 같은 차례) 다. 이합체까지의 값으로는 어떻게 세어도 VC 가 EC 앞이다 | 흐름 밖: SIB 트랙 물음 1 (환원 전위 표의 칸 나누기) | p.4 · 표 1–3 · 카드 §5-5 · 차례 되셈은 [카드 산술]
- [m] 같은 카드 | 함정 — Na⁺ 하나에 용매 하나를 붙이고 전자를 넣으면 전자가 Na 에 앉을 수 있다. X@Na 의 C(=O)–O 가 1.347–1.361 Å 로 늘지 않았고 다섯 분자의 자리가 기체 1.17 · 용매 0.46 kcal/mol 안에 모인다. 전하 · 스핀은 원문에 없어 확정은 못 한다 | 흐름 밖: SIB 트랙 물음 1 (전자를 넣은 구조마다 스핀 밀도와 결합 길이를 적기) | SI p.2 그림 S1 · 표 1–5 · 카드 §5-3 · [카드 해석]
- [m] 같은 카드 | 함정 — 기체에서 푼 전이 상태에 용매 에너지만 얹으면 장벽이 음수로 나온다 (EC −1.99 · PC −0.09 · ES −17.03 · PS −7.26 · 남는 것은 VC +2.72 kcal/mol) | 흐름 밖: SIB 트랙 물음 1 (구조를 용매 안에서 푼다) | 그림 1–3 · 5 · 7 의 괄호 · 카드 §5-1 · 차는 [카드 산술]
- [m] 같은 카드 | 보고 방식 — 이합체는 2 X + 2 Na⁺ + 2 e⁻ 의 알짜식으로 적는다. 본문의 '1 → 5' −209.06 과 도식 1 의 −351.94 kcal/mol (기체 ΔG) 은 둘째 라디칼을 세었는지만 다르다 | 흐름 밖: SIB 트랙 물음 1 (생성물 ΔG 표) | p.2 · 도식 1 (p.10) · 카드 §4 · §10 ②

## n — 논문 에이전트 후보 (원문 참고문헌 목록 그대로 · litdb 카드 없음 — papers/ 목록 12-30)

- [n] Y. Wang, S. Nakamura, M. Ue, P. B. Balbuena, J. Am. Chem. Soc. 2001, 123, 11708–11718. (참고 30) | m (같은 꼴의 Li⁺ 판 · 원문은 앞선 연구로 든다) | papers/ 에 없음 · 받을 목록 47 편에 없음
- [n] K. Leung, Chem. Phys. Lett. 2013, 568, 1–8. (참고 33) | m (EC 의 환원 경로를 다시 살핀 계산) | papers/ 에 없음 · 받을 목록에 없음
- [n] S. Komaba, T. Ishikawa, N. Yabuuchi, W. Murata, A. Ito, Y. Ohsawa, ACS Appl. Mater. Interfaces 2011, 3, 4165–4168. (참고 23) | m (첨가제의 이로움과 해로움을 잰 소듐 셀 실험) | papers/ 에 없음 · 받을 목록에 없음
- [n] S. Komaba, W. Murata, T. Ishikawa, N. Yabuuchi, T. Ozeki, T. Nakayama, A. Ogata, K. Gotoh, K. Fujiwara, Adv. Funct. Mater. 2011, 21, 3859–3867. (참고 21) | m (리튬 셀과 소듐 셀의 표면 막 견줌) | papers/ 에 없음 · 받을 목록에 없음
- [n] H. Ota, Y. Sakata, Y. Otake, K. Shima, M. Ue, J. Yamaki, J. Electrochem. Soc. 2004, 151, A1778–A1788. (참고 39) | m (VC 가 유기 성분을 만든다는 리튬 전지 보고) | papers/ 에 없음 · 받을 목록에 없음

## 카드 문제

새 카드다. 카드 §10 의 열 항목 = 결론이 바뀌는 것 하나 (1전자 차례의 잣대) · 값을 옮길 때 조심할 것 일곱 · 오타 수준 하나 · 저자가 스스로 적은 한계 하나. 이웃 카드의 틀린 곳은 못 봤다.
