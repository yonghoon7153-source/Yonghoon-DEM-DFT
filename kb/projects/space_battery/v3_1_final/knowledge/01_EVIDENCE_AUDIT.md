# Evidence Audit | 검증 정책 · 1차 원문 대조 · 탐색적 코퍼스 해명 (v3.1 FINAL)

**버전:** v3.1 FINAL · **기준일:** 2026-11-29 (KST)

## 1. 6단계 검증 상태 및 E0–E4 등급 계약
- **`VERIFIED` (E3–E4):** 1차 원문(PDF 또는 출판사 HTML/공식문서)의 표·그림·수식·시험 조건을 직접 대조 확인(필요 시 독립 검산 완료).
- **`PARTIALLY VERIFIED` (E2):** 초록·발행 요약·기관 보도자료·일부 페이지 확인 완료; 유료 본문/SI 또는 일부 세부 조건 추가 확인 필요.
- **`METADATA ONLY` (E1):** DOI·Crossref·OpenAlex·arXiv 서지 실존 확인(과학적 수치 근거로 불충분).
- **`CONTRADICTED`:** 1차 원문과 기존 해석이 불일치하여 교정 완료.
- **`UNVERIFIED` (E0):** 공개 근거 부재(`NR`) 또는 장비·시설 승인 미확인.
- **`HYPOTHESIS`:** 실험·모델링으로 검증해야 하는 연구 가설.

## 2. 1차 원문 직접 대조 결과 요약 (`05_CLAIM_REGISTER.csv` 30건 연동)

| 출처 (로컬 PDF 또는 출판사 HTML) | 확인된 원문 위치 및 정량 수치 | 검증 상태 & 주의사항 |
|---|---|---|
| **`Miyazawa et al., Aerospace 2025`** (`https://www.mdpi.com/2226-4310/12/6/514`) | **MDPI HTML 원문 확인:** Table 1(황화물 $\text{Li}_6\text{PS}_5\text{X}$ / NCM / 흑연계, 권장 충전 **+20~120°C**, 방전 **−40~120°C**); Sec 2.2.4 & Fig. 7(**−100°C 800 h** 후 25°C 용량 저하 미검출); Sec 2.2.3 & Fig. 6(**120°C 진공 500사이클 ≥82.6%**); Sec 2.2.5 & Fig. 8(**120°C 충전/−40°C 방전 12사이클 ≥70%**); Sec 2.2.6 & Fig. 9(**2/8 Mrad 감마선 각 99.6%**); Sec 4.2(ISS 운전 **~19~23°C**, 히터 사용). | **`VERIFIED` (HTML 원문 확인)**. 서론의 **−50°C**는 이전 유사 설계 연구 결과로 본 실증 셀과 구분. 적층압 등 미공개 항목은 `NR`. 로컬 PDF 파일 보관 여부는 별도 관리. |
| **`arXiv:2511.19468` (Google Suncatcher, 18p PDF)** | `battery`/`eclipse`/`shadow` 0건; 650 km 클러스터(p.3), 히트파이프+라디에이터(p.2, 7), 67 MeV 양성자 15 krad(Si) TPU / HBM ~2 krad 민감도. | **`VERIFIED`** (본문 미기재) / **`UNVERIFIED`** (실물 위성 배터리 사양 `NR`). |
| **`arXiv:2608.27499` (Turyshev, 58p PDF)** | 1.25 MW 총부하 35분 식(0.729 MWh) → 75–150 Wh/kg EOL 시 **4.9–9.7 t/MW**(p.9, 37), Eq.(F5) 200 Wh/kg·60% DoD·80% EOL 시 **7.6 t/MW**(패키징 제외, p.56; Python 검산 7.595 t/MW), 냉각상실 **0.4 K/s**(p.9, 55), `6.46` = 0건. | **`VERIFIED`** (특정 풀파워 식 유지 모델값; 보편 스펙 아님). |
| **`starlink_batteries_abw_2025.pdf` (14슬라이드)** | **230 Wh/kg 팩**, >100 MWh 궤도(p.7), 가변 SoC(p.8), Room Temp/C/2/mid-SoC(p.9), **>32 V & <1 Torr 파국적 아크**(p.10). | **`VERIFIED`** (상용 LEO 벤치마크; 필수 인증 규격 아님). |
| **`wu_cui_2026_natcomm.pdf`** | 운전압 **50 MPa**(p.10–11), 100% SOC ARC $T_{onset}=163.0\pm8.5^\circ\text{C}$ / $T_{tr}=231.7\pm2.6^\circ\text{C}$, 0% SOC $239/304.7^\circ\text{C}$(p.2), $\text{Li}_4\text{GeS}_4$ $204.0/324.0^\circ\text{C}$(p.9), $\text{SO}_2/\text{O}_2$ 발열. | **`VERIFIED`** (단열 가혹시험 개시점 ≠ 정상 운전 상한). |
| **`Kim/Lim et al., Nat. Commun. 2026`** (`10.1038/s41467-026-79291-1`) | 5°C 저온 포메이션은 실패하나, **45°C 초기 활성화 후 5°C에서 250사이클 87% 용량 유지**. | 구 해석(Ag–C 배제) **`CONTRADICTED`**; 세부 SI는 `PARTIALLY VERIFIED`. 음극 후보로 유지. |
| **`dalton_2021_ieee_iss_liion.pdf` & `iss_liion_startup_cycling.pdf`** | 30×134 Ah LCO/Gr, ~430 lb ORU, 비작동 **−40~+60°C**(dalton p.5) 직접 확인. `+17~+22°C` 및 `60,000 cycles`는 동봉 2 PDF 텍스트 미검출 → 별도 NTRS 대조 필요. | **`PARTIALLY VERIFIED`** |
| **`hong_zou_2025_natcomm.pdf`** | 0.5 ton 가압(p.7), −10/−30/−40/−60°C 용량 183.19 / 164.8 / 143.78 / 51.94 mAh/g @ 18 mA/g(p.1, 5–6) 직접 확인. `120 mg` SE 비율은 SI 대조 필요. | **`PARTIALLY VERIFIED`** |
| **`D'Amore 2022` / `Spencer Jolly 2021` / `Lu 2024` / `Pei 2025` / `TC3-ME-065`** | D'Amore QHA bulk $\alpha_V = 6.5481\times10^{-5}$(298.3 K) / $7.3877\times10^{-5}\text{ K}^{-1}$(400 K); Spencer Jolly 1 MPa(<0.25/0.25/0.5 mA/cm²) & 5 MPa 80°C(2.5 mA/cm²); Lu(60.19/41.39/25.79 kJ/mol); Pei(비등온 FEM); TC3-ME-065("Continuous operation below 5°C is available only for a limited duration"). | **`PARTIALLY VERIFIED`** (유료 본문·SI 및 실물 매뉴얼 추가 확인 대상) |

## 3. v3.0 문헌 데이터(79 / 167 / 208 / 266 / 770 / 84) 생성 경로 및 분류 확정
- `literature_matrix_v2.csv`: **79행** (고유 유효 DOI 71개, 중복 0) — 71개 DOI **100%가 `references_v2.bib`(84건)에 포함**.
- `openalex_systematic_corpus_v3.csv` (**770행**, DOI 760) vs `openalex_prisma_clean_v3.csv` (**266행**, DOI 257): 포함 관계가 아니라 **서로 다른 2개 OpenAlex 검색 스크립트**(`run_openalex_prisma_v3.py` 광범위 검색 vs `refine_openalex_prisma.py` 불리언 EX1–EX7)의 독립 결과(교집합 35 DOI).
- **167 / 208 / 266 불일치 원인:** CSV 원본은 **266행**(EX1–EX6 166고유행 + EX7 100행, 천체물리·의학 무관 논문 포함), Excel 시트 13은 `build_v3_master.py`가 EX7 노이즈 58행만 제거한 **208행**, 구 문서는 EX7을 제외한 **167**을 오기.
- **최종 분류:** 체계적 문헌 선정(PRISMA) 요건 충족 전까지 두 OpenAlex 파일은 **"탐색적 문헌 코퍼스 (Exploratory Literature Corpus)"**로 분류한다.
