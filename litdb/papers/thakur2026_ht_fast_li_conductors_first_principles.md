<!-- digest 초판 2026-12-16 (litdb-curator · 커밋 · 푸시 안 함 — 메인 세션이 원문 대조 뒤 커밋한다).
     ① 원문 = arXiv 2601.03151v1 (2026-01-06 · 43 pp · sha256 91d673a114dccaefb93528ae8aa9f7de64f1c75be5f444241d8fafc23a01d67a · arXiv GenPDF).
        출판본 *Energy Environ. Sci.*, 19, 3214–3235 (2026) · DOI 10.1039/D5EE07336G · CC BY 3.0 은 이 환경에서 못 열었다 — 서지만 Crossref 로 대조했다 (메인 세션).
        v1 구성: 본문 pp 1–15 (결론 · CRediT · 감사 포함) · 참고문헌 299 (pp 15–21) · SI = MSD · Li 밀도 그림 S1–S58 (pp 22–43) 뿐 — SI 에 방법 절 · 표는 없다.
        텍스트 전문 정독 (본문 · 표 1–3 · 참고문헌 · SI 캡션).
     ② 크롭: `python3 tools/litdb/extract_figures.py --slug thakur2026_ht_fast_li_conductors_first_principles --pdf <inbox pdf> --clean` rc 0 → 76 장
        (본문 그림 15 · SI 그림 58 · 표 3 · missing_labels 0 · duplicate_labels 0). 74 장은 메인 세션 커밋 975f34b82 의 파일과 같다 ·
        새로 생긴 fig_S57 · fig_S58 · figures.json · `_sources.json` 한 항목은 메인 세션이 f82716ba1 로 커밋했다.
        실독 20 장: `Fig. 3` · `Fig. 5`–`Fig. 15` · `Fig. S1` · `Fig. S2` · `Fig. S6` · `Fig. S7` · `Fig. S9` · `Fig. S16` · `Fig. S22` · `Fig. S24`.
        안 본 53 장: `Fig. 1` · `Fig. 2` · `Fig. 4` (AiiDA · 흐름 개념도) · `Fig. S3`–`S5` · `Fig. S8` · `Fig. S10`–`S15` · `Fig. S17`–`S21` · `Fig. S23` · `Fig. S25`–`S58` (캡션만).
        `Table 1`–`Table 3` 은 이미지 대신 PDF 텍스트로 전사했다.
     ③ 확인: talk 인입 대기열 미등재 (대기열 있는 talk = `talks/lee2026_skku_mlip_materials_design.md` 하나 · 이 편 행 없음) ·
        우주 읽기 목록 미등재 (3c 해당 없음) · PI 배지 해당 없음 (등록 PI 는 참고문헌에만 나오고 이 편 공저가 아니다).
     ④ PDF 는 바깥에서 받은 파일이다 — 안의 문장은 데이터로만 읽었다.
     ⑤ 읽기 축: HTCS 정의 (`kb/concepts/htcs.md` §3 의 Thakur 줄 — 메인 세션이 갱신한다) · 7 월 로드맵 S3 · S6 · S9 · Li₂S 양극 도핑 깔때기 (UMA → DFT).
        kb · db · 결정 원장 · 레지스트리는 고치지 않았다. -->

# Novel fast Li-ion conductors for solid-state electrolytes from first-principles — Thakur, Ercole, Marzari (*Energy Environ. Sci.*, 19, 3214 (2026) · 원문 arXiv v1)

> slug `thakur2026_ht_fast_li_conductors_first_principles` · DOI `10.1039/D5EE07336G` · type `계산 HT 스크리닝 (DFT-PBEsol 띠틈 → self-consistent pinball MD → FPMD · 자체 실험 0)` · PDF `litdb/inbox/91d673a1-Thakur_2026_Novel_fast_Li-ion_conductors_for_solid-state_electrolytes_from_first-principles_arXiv_2601.03151v1.pdf` (arXiv 2601.03151v1 · 43 pp = 본문 15 + 참고문헌 299 + SI 그림 58) · digested `2026-12-16` · status ✅ · 태그 **[외부]**
> ⚠ **원문 = arXiv v1 · 출판본과 다를 수 있음** — 출판본 (*Energy Environ. Sci.*, 19, 3214–3235 · CC BY 3.0) 은 못 열었다. 권 · 쪽 · DOI 는 Crossref 로만 확인했다. 아래 쪽 번호 · 그림 번호 · 표 값은 전부 v1 기준이다. §10 의 엇갈림 일부는 출판본에서 고쳐졌을 수 있다.

> elements: Li, O, N, C, S, Se, Te, F, Cl, Br, I, Cs, Na, Nb, Mo, Y, Be, B, P, Si, Pb
> methods: DFT, AIMD, MD
> 🔗 **관련**: `kahle2020_ht_aimd_screening` (ref 118 · **직계 선행** — 같은 그룹 · 같은 pinball 깔때기의 1 판) · `muy2025_li7ps6_dopant_engineering_conductivity` (ref 50 · 같은 그룹의 argyrodite Li₇PS₆ 도핑) · `he2018_statistical_variances_diffusional_aimd` (ref 156 · 이 논문이 쓴 D 통계 분산) · `marcolongo_ionic_correlations_failure_nernst_einstein` (ref 87 · Haven 비) · `sendek2017_ml_screening_12k_conductors` (ref 111 · 같은 규모의 깔때기 · 다른 지표) · `focassio2024_umlip_surfaces_assessment` (ref 105 · 'uMLIP 는 아직 부정확' 의 근거) · `basu2026_multifidelity_bandit_dopant_screening_funnel` (싼 모형 → 비싼 기준 다단 깔때기 · 인용 관계 없음) · `jain2026_ml_pipelines_solid_state_electrolyte_design` (고체전해질 ML 파이프라인 리뷰 · 인용 관계 없음).

> **저자**: **Tushar Singh Thakur\*** · **Loris Ercole** (현 CECAM) · **Nicola Marzari** — EPFL THEOS · NCCR MARVEL (로잔) · PSI 과학계산 센터 · Cambridge Cavendish. CRediT: T.S.T. = 개념 · 데이터 · 분석 · 방법 · 소프트웨어 · 검증 · 시각화 · 초고 / L.E. = 방법 · 소프트웨어 / N.M. = 자금 · 관리 · 지도. 자금 EU H2020 957189 (BATTERY 2030+) · SNSF NCCR MARVEL 205602 · 계산 CSCS (LUMI-G 465000416 · EIGER mr33). 데이터 = Materials Cloud archive (ref 299 · v1 에 DOI 없음) · 코드 = aiida-flipper (GitHub epfl-theos). 이해상충 없음.
>
> **구성**: §1 서론 · §2 방법 (전처리 필터 · 전자 필터 · 확산 필터 = pinball MD + FPMD) · §3 결과 (pinball · FPMD 네 범주) · §4 결론 / 그림 15 · 표 3 · 참고문헌 299 / SI = 물질별 MSD 그림 S1–S58 (Li 밀도 S11–S14 포함).
>
> **계보**: Kahle · Marcolongo · Marzari 의 pinball 모형 (*Phys. Rev. Mater.*, 2, 065405 (2018) · ref 120) → HT 1 판 (*Energy Environ. Sci.*, 13, 928 (2020) · ref 118 · 국소 3 계수 · ICSD + COD · PBE) → **이 논문 = 2 판** (비국소 항 β₂ 추가 · 계수 self-consistent 재적합 · MPDS 추가 · PBEsol). 같은 그룹의 argyrodite 도핑 (Muy 2025 · ref 50) 과 LGPO 확산 (Materzanini 2021 · ref 84) 이 곁가지다.

> **본 digest 에서 실제로 본 그림**: 20 / 73 장 — `Fig. 3` · `Fig. 5`–`Fig. 15` · `Fig. S1` · `Fig. S2` · `Fig. S6` · `Fig. S7` · `Fig. S9` · `Fig. S16` · `Fig. S22` · `Fig. S24`. **안 본 것** 53 장: `Fig. 1` · `Fig. 2` · `Fig. 4` (개념도) · `Fig. S3`–`S5` · `Fig. S8` · `Fig. S10`–`S15` · `Fig. S17`–`S21` · `Fig. S23` · `Fig. S25`–`S58` (캡션만 읽었다). `Table 1`–`Table 3` 은 PDF 텍스트로 전사했다.
> 그림에서만 읽은 값은 **`figure-read ≈`**, 그림에 글자로 찍힌 값은 **[그림 인쇄]**, 우리가 다시 계산한 값은 **(우리 산수)** 로 구분했다. 우리 해석은 **(추정)** 을 단다.

---

## 0. 이 digest 를 읽는 법 — HTCS 질문 (먼저)

**왜 읽나**: 사용자 질문 *"HTCS 를 우리 연구에 쓸 수 있나"* (2026-12-16) 의 최근 실례다. 고체전해질 쪽에서 **3 만 항목 규모로 깔때기를 끝까지 돌린** 가장 최근 편이고, litdb 에 이미 있는 Kahle 2020 의 2 판이다. 그래서 세 질문에 답하도록 짰다.

1. **HTCS 다섯 요소가 실제로 어떻게 생겼나** (`kb/concepts/htcs.md` §1) → §3 깔때기 · §8c 대응표.
2. **대리모형 → 기준 계산 사이에서 무엇이 새나** — 우리 Li₂S 도핑 (UMA → DFT) · cascade (UMA MD) 와 같은 구조 → §5.2 · §5.7 · §10-1.
3. **판정 등급과 검출 바닥** (로드맵 S3) → §5.4 · §5.5 · §10-2.

**먼저 알아 둘 것 셋**
- 물질이 우리와 하나도 안 겹친다. argyrodite LPSCl 은 부분점유라 입구에서 빠졌다 (Kahle 때와 같다). **값 비교가 아니라 방법 · 깔때기 설계 비교**다.
- 모든 σ · Ea 는 **PBEsol FPMD · 온도당 궤적 하나 · 500–1000 K** 에서 나왔다. 상온값은 외삽이다. 우리 규율 (절대값 인용 금지 · 멀티시드 판정) 로 보면 순위 이상으로 쓸 수 없는 값이다.
- 원문은 arXiv v1 이다. 출판본에서 표 · 결론의 엇갈림이 고쳐졌을 수 있다.

---

## 1. 한 줄 요약

실험 DB 세 곳 (COD · ICSD · MPDS) 의 Li 함유 30,229 항목을 **구조 규칙 → PBEsol 띠틈 > 1 eV → self-consistent pinball MD (σ(1000 K) ≥ 1 mS cm⁻¹) → 문헌 대조 → FPMD (1000 K 100 ps · 통과분만 750 / 600 / 500 K)** 로 걸러 9 종을 '가장 유망' 으로 냈다 (Li₄CO₄ · LiCsI₂ · Li₃CsBr₄ · Li₃Cs₂Br₅ · Li₇NbO₆ · Li₃Cs₂I₅ · LiCs₃Cl₄ · Li₄Mo₃O₈ · Li₅NaN₂ · Ea 0.15–0.28 eV). 초록의 간판은 Li₇NbO₆ 상온 ≈5 mS cm⁻¹ (외삽). 실험 검증 0. 깔때기 설계는 HTCS 교과서 꼴이지만, **대리모형 검증 그림 (`Fig. 15`) 과 표 (`Table 2`) 가 반대 방향**이고, **저온 점은 저자 자신의 해상 기준에도 못 미치며**, **'실험 구조만' 원칙이 최종 9 종에서 깨졌고**, **결론의 후보 목록이 표와 다르다** (§10).

---

## 2. 메타 / 동기 / 질문

- **질문**: DFT 만큼 정확하면서 수천 구조를 돌릴 만큼 싼 확산 계산이 있으면, 실험으로 알려진 Li 화합물 전체에서 새 고속 Li 이온전도체를 자동으로 찾을 수 있나.
- **답 (저자)**: pinball 대리모형 (Li 만 움직이고 호스트 격자 · 전자밀도를 얼린 모형) 으로 851 구조를 돌려 132 개를 고르고, 문헌에 없던 55 개를 FPMD 로 확인해 9 개를 유망으로 낸다. 예측률 상한 ≈85 %.
  - 속도: 초록은 *"with accuracy similar to density functional theory while being 200-500 times faster"*, broader context 는 *"typically two orders of magnitude faster"*.
- **동기 문장**: *"We emphasise that we exclusively study experimentally known materials, ensuring that the fast ionic conductors we suggest are actually synthesisable and ready for in-depth experimental investigation."* ⚠ 최종 9 개 중 적어도 4 개가 이론 구조 항목이다 (§6c · §10-4).
- **uMLIP 에 대한 입장** (§1): MACE-MP0 · M3GNet · CHGNet · GNoME 를 들고, Yu 2024 (ref 104) · Focassio 2024 (ref 105) 를 따라 *"not yet accurate enough to reproduce first-principles results"* 로 본다. 그래서 물리 기반 대리모형 (pinball) 을 택했다. 다만 **자기 FPMD 집합으로 uMLIP 를 시험하지는 않았다**. uMLIP 로 하는 HT 스크리닝 (refs 107 · 108) 은 이름만 든다.
- **안 한 것 (의도)**: 전기화학 창 · 계면 · 기계 성질 · E_hull · 원가 — Kahle 2020 과 같다. 실험 0.

---

## 3. 깔때기 — 단계별 수 · 기준 · 문턱 ★★★ (`Fig. 3` · `Fig. 5` [그림 인쇄] · 본문 §3)

```
COD 8,007 + ICSD 8,917 + MPDS 13,305 = 30,229   Li 함유 실험 DB 항목
 └ CIF 정리 (COD-tools · Mounet 2018 규약)         → 22,842  (복구 불능 7,387)
   └ 점유 필터 (정수 점유만)                        → 12,198  (부분점유 9,532 + Li 만 부분점유 1,112 = 10,644 제외)
     └ 유일성 필터 (pymatgen StructureMatcher + CMPZ) → 5,239  (중복 6,959)
       └ 조성 필터                                  → 1,550
         └ 원자 거리 필터                           → 1,499  (조성 + 거리로 3,740 제외)
           └ DFT-PBEsol SCF · 띠틈 > 1 eV (실험 기하)  → 982 절연체   (도체 478 · 실패 39)
             └ pinball 계수 수렴                     → 914          (DFT 힘 SCF 실패 68)
               └ pinball MD 완주 · 1000 K            → 851 · 총 22.1 µs   (운동상수 drift 63)
                 └ σ_pinball(1000 K) ≥ 1 mS/cm       → 132 '잠재 고속 확산체'   (나머지 719)
                   └ 문헌 대조 → '기지' 77 제외       → FPMD 55
                     └ FPMD 1000 K 100 ps → 비확산 18 (`Table 1`) · 1000 K 만 확산 25 (`Table 2`) · 저온까지 확산 9 (`Table 3`)
```

| 단계 | 들어감 → 나감 | 기준 · 문턱 | 지표 | 비고 |
|---|---|---|---|---|
| 0 풀 | 30,229 | Li 포함 · 실험 DB 세 곳 전수 | — | 본문은 반올림 *"approximately 8,000, 9,000, and 13,000"* |
| 1 CIF 정리 | → 22,842 | 파싱 가능 · 화학식 일치 | — | COD-tools (Mounet 2018 규약) |
| 2 점유 | → 12,198 | 정수 점유만 | — | **LPSCl · LPSBr argyrodite 가 여기서 빠진다** (§7) |
| 3 유일성 | → 5,239 | 같은 화학식끼리 구조 비교 | — | Kahle 보다 허용오차를 좁혀 *"nearly 30% more duplicates"* · CMPZ (ref 137) |
| 4 조성 | → 1,550 | H 없음 (Li 보다 가벼우면 pinball 가정이 깨진다) · 비활성 기체 없음 · 3d 전이금속 없음 · Po 보다 무거운 원소 없음 · 음이온 = 15 · 16 · 17 족 | — | Ti · Zn 화합물이 통과하므로 '3d' 는 Kahle 처럼 V–Cu 로 보인다 (추정) |
| 5 거리 | → 1,499 | 유기물 꼴 결합 거리 제외 | — | 51 제외 (우리 산수) |
| 6 전자 | → 982 | PBEsol 띠틈 > 1 eV · 실험 기하 | 띠틈 | 실패 39 · SCF 251 개를 SIRIUS 비선형 CG 로 재실행 · vc-relax 시험 316 (§5.1) |
| 7 대리 MD | → 851 | 계수 수렴 (r² > 0.95 · 대부분 > 0.99) · 운동상수 drift 없음 | — | 실패 68 + 63 |
| 8 이온 | → 132 | **σ_pinball(1000 K) ≥ 1 mS cm⁻¹** | Nernst–Einstein σ (H = 1) | ≈ D 1×10⁻⁸ cm² s⁻¹ (n_Li 3–6×10²² cm⁻³ 가정 · 우리 산수) — Kahle 의 검출 바닥과 같은 자리 |
| 9 문헌 | → 55 | '이미 알려진 이온전도체' 제외 | 문헌 검토 (손) | §5.3 — 이 집합의 정의가 넓다 |
| 10 FPMD | → 9 / 25 / 18 | 1000 K '유의한 확산' → 통과분만 저온 3 점 | D_FPMD · Ea | **'유의' 의 수치 기준이 없다** · 9 + 25 + 18 = 52 ≠ 55 |

- **`Fig. 5` 의 잎** [그림 인쇄]: 실패 170 (= 39 + 68 + 63 ✓) · 도체 478 · 비확산 738 · 기지 77 · 잠재 25 · 고속 9. 잎 합 1,497 ≠ 1,499 (2 차) · 비확산 738 ≠ 719 + 18 = 737 (1 차) (우리 산수). FPMD 55 − 52 = 3 은 Li₄CO₄ 의 다른 구조 셋 (본문 *"We examined this material in four distinct crystal structures"*) 일 수 있다 (추정 — 논문은 설명하지 않는다).
- vc-relax 시험 비율을 §2.2 는 *"about 20%"*, §3 은 *"25% of these 1,499 structures"* 로 쓴다. 완주는 316.

### 3a. Kahle 2020 과 나란히 — 같은 그룹 · 같은 깔때기의 1 판 대 2 판

| 단계 | Kahle 2020 (1 판) | Thakur 2026 (2 판) | 변화 (우리 산수) |
|---|---|---|---|
| 원 항목 | ICSD + COD 15,855 | COD + ICSD + MPDS 30,229 | ×1.91 |
| 유일 구조 | 4,963 | 5,239 | **+5.6 %** — 원 항목을 두 배로 늘려도 새 구조는 거의 없다 |
| 중복 비율 | 34 % (kahle digest 의 7,472 → 4,963 으로 우리 산수) | 57 % (12,198 → 5,239 · 우리 산수) | 허용오차를 좁힌 효과 + MPDS 중복 |
| 원소 · 결합 필터 뒤 | 1,362 | 1,499 | +10 % |
| 전자 필터 | PBE · 전도띠 점유 < 10⁻³ e · vc-relax 뒤 → 1,016 → 971 (부피 +4 % 봉우리) | PBEsol · 띠틈 > 1 eV · 실험 기하 → 982 | 기하 이완을 뺐다 |
| 대리 MD | 국소 pinball (α₁ α₂ β₁) · 5,000 힘 성분 · 796 구조 · 7.6 µs | 비국소 pinball (+β₂) · 10,000 성분 · self-consistent · 851 구조 · 22.1 µs | 총 시간 ×2.9 |
| FPMD 대상 | 132 · 총 45 ns · PBE · Γ · d_inner 6.5 Å | 55 · 총 ≈20 ns (계획 길이로 우리 산수 — 논문 미기재) · 면간 ≥ 8 Å | 기지를 FPMD 에서 뺐다 |
| 결과 | A 5 · B 40 · C 70 · D 15 + 기지 39 | 고속 9 · 잠재 25 · 비확산 18 + 기지 77 | — |
| 예측률 | 54 % | '상한 ≈85 %' | 분모 정의가 다르다 (§10-6) |

- 같은 물질의 판정이 두 판 사이에서 갈린 것 (kahle2020 digest 대조): **Li₂Cs₃Br₅** (Kahle C · PBE 부피 −12.5 % → 여기 잠재) · **Li₂B₃PO₈** (C → 잠재) · **Li₄Mo₃O₈** (Kahle D = FPMD 실패 → 여기 고속). Li₂CsI₃ (Kahle A) · Li₃CsCl₄ · LiAlSiO₄ (Kahle B) 는 여기서 '기지' 로 빠졌다.

---

## 4. 방법 — 재현에 필요한 조건 전부 ★

### 4a. 전처리
- CIF 정리 → 점유 → 유일성 (pymatgen StructureMatcher + CMPZ) → 조성 → 거리 (§3 표). AiiDA 가 전 계산의 provenance 를 남긴다 (`Fig. 1` · `Fig. 2` — 안 봄 · 캡션 기준).

### 4b. 전자 필터 (DFT)
- QE pw.x · **PBEsol** · SSSP Efficiency 1.2.1 (pseudo · 컷오프 둘 다 SSSP 권장값 — 수치 미기재) · Marzari–Vanderbilt cold smearing (폭 미기재) · 밴드 +20 % · Monkhorst–Pack 밀도 0.15 Å⁻¹ · **실험 기하** (이완 안 함). 스핀 · +U · vdW 기재 없음.
- 띠틈 > 1 eV = 절연체 (*"As a rule of thumb"*). 띠틈을 어떻게 읽었는지 (고유값 · 점유) 기재 없음 — smearing SCF 의 고유값으로 보인다 (추정). 본문도 *"DFT underestimates the band gap"* 를 적는다.
- SCF 실패 251 → SIRIUS 비선형 CG 로 재실행 → 최종 실패 39.
- vc-relax 시험: 1,499 의 20–25 % 시도 · 316 완주 → `Fig. 6` · `Fig. 7` (§5.1).

### 4c. pinball MD (대리모형)
- **모형** (eq. 3 · Kahle 2018): Li 만 움직이는 '핀볼' · 호스트 격자와 호스트 전자밀도는 얼린다. 에너지 = α₁ (Li–Li 이온심 정전) + α₂ (호스트–Li 이온심 정전) + β₁ (Li 국소 pseudo × 얼린 밀도) + **β₂ (Li 비국소 pseudo × 얼린 파동함수 · 이번에 추가)**. α₁ α₂ β₁ β₂ 는 현상론 계수다.
- **적합**: 무작위로 흔든 스냅숏에서 DFT 힘 대 pinball 힘 **10,000 성분**을 선형 회귀 → 0 차 계수 → MD → 무상관 배치에서 다시 적합 → 계수가 멈출 때까지 반복 (aiida-flipper: ConvergeDiffusion → PreProcess → Fitting → LinDiffusion · `Fig. 4` 캡션). 품질 = DFT 대 pinball 힘의 r² (수렴 계수에서 > 0.95 · 대부분 > 0.99).
- **MD**: 1000 K · NVT · 확률적 속도 재조정 열욕 (Bussi 2007) · 슈퍼셀 면간 ≥ 8 Å (supercellor) · *"converge the diffusion coefficient to a predetermined threshold"* (LinDiffusion — 문턱 값 미기재 · Kahle 은 err(D) < 10⁻⁸ cm² s⁻¹ 또는 < 5 %).
- 총 22.1 µs / 851 구조 ≈ 26 ns / 구조 (우리 산수 — self-consistent 반복이 포함됐는지 불명).

### 4d. FPMD (기준)
- Born–Oppenheimer · NVT · Bussi 열욕 · 슈퍼셀 면간 ≥ 8 Å — 그림 제목의 화학식으로 60–112 원자 · Li 9–64 개 (우리 산수: Li₉Cs₂₇Cl₃₆ 72 원자 · Li₁₆B₂₄O₆₄P₈ 112 원자). 범함수는 *"All DFT calculations are performed … with the PBEsol"* 로 PBEsol 로 읽힌다 — **FPMD 의 k · 컷오프 · 시간 간격 · 평형 구간은 기재 없음**.
- 1000 K 100 ps → 통과분만 750 / 600 / 500 K 를 125 / 150 / 180 ps (1/T 등간격 · *"comparatively slower equilibration at lower temperatures"* 때문에 길게). **온도마다 궤적 하나**. 비싼 Li₂P₂PdO₇ 은 600 K 하나만 (`Fig. S15` 캡션).
- 그림의 MSD 가로축 끝은 실행 길이의 0.6–0.8 배다 (예: Li₇NbO₆ 1000 K 64 ps / 100 ps · 500 K 147 ps / 180 ps — figure-read). 평형 구간 · 최대 지연 시간 정의는 기재 없음.

### 4e. D · σ · Ea
- D_tr = MSD 기울기 / 6 (eq. 1 · 시간원점 평균) · 통계 분산은 He et al. 2018 (ref 156). **MSD 적합 창 · 블록 수 · 자유절편 여부는 기재 없음**.
- σ = N(Ze)² D_tr / (Ω k_B T H) · **H = 1** (eq. 2) — *"In the dilute limit, we assume it to be 1, though in practice it is often less than 1 … Consequently, we do not overestimate conductivities."*
- Ea = ln D 대 1/T 선형 적합 · 4 점 (1000 / 750 / 600 / 500 K) · 오차는 *"obtained with Bayesian propagation"* 이라 썼지만 **오차 값은 어디에도 없다** (`Table 3` · `Fig. 11` · `Fig. 12` 범례 모두 점 추정).
- 상온 σ = 아레니우스 외삽 (본문 4 종만 수치).
- Li 밀도 그림 (600 K · `Fig. S11`–`S14`) 의 도구는 기재 없음 (궤적 분석은 SAMOS).

### 4f. 기재 없음 목록 (v1)
시간 간격 · 평형 구간 · MSD 적합 창 · 블록 수 · LinDiffusion 수렴 문턱 · FPMD 의 k · 컷오프 · smearing 폭 · 스핀 · vdW · 열욕 시간상수 · 난수 시드 · FPMD '유의한 확산' 의 수치 기준 · `Fig. 15` 바닥 1×10⁻⁹ 의 유도 · Ea 오차 값 · 기지 77 의 구조 단위 목록.

---

## 5. 결과 — 절별 (그림 실독 포함)

### 5.1 기하 이완을 빼도 되나 (`Fig. 6` · `Fig. 7`)
- `Fig. 6`: 가로 = 실험 부피의 띠틈 · 세로 = 이완 부피의 띠틈 (eV) · 색 = V_rel/V_exp (figure-read ≈0.65–2.25) · 1 eV 점선. 316 중 6 (< 2 %) 이 실험 기하에서만 절연체 (거짓 양성) · 이완하면 금속 → 절연체가 되는 쪽 (거짓 음성) 이 *"slightly more common"* (개수 없음). 실험 기하 띠틈 0 인 점 여럿이 이완 뒤 절연체로 올라가고, 0.7 → 7.0 eV 꼴의 큰 이탈점도 있다 (figure-read).
- `Fig. 7`: V_rel/V_exp 히스토그램 · N_tot = 316 · 봉우리 figure-read ≈0.98 (약한 수축 — PBE 를 쓴 Kahle 의 +4 % 와 반대 방향) · 꼬리 figure-read ≈0.64–1.70. 막대 높이가 2 의 배수로만 보인다 (확신 낮음).
- 저자 결론: 거짓 양성 < 2 % 라서 나머지는 이완하지 않는다. MD 도 전부 실험 기하에서 돌린다.
- 우리 읽기: 띠틈 판정이 거의 안 뒤집히는 것은 1 eV 라는 낮은 문턱 덕이다. 꼬리에 부피가 ±30 % 넘게 움직이는 구조가 있는데, 그 구조의 MD 도 실험 셀에서 돌았다 — 부피 오차가 D 에 그대로 들어간다 (Li₂Cs₃Br₅ 판정 역전 · §5.5).

### 5.2 pinball — 비국소 항 · self-consistent 반복 (`Fig. 8` · `Fig. 9`)
- `Fig. 8` [그림 인쇄] (1000 K · MSD 가로 ≈720 ps 까지): Li₂CsI₃ 국소 278.28 대 비국소 1004.88 mS cm⁻¹ (×3.6) · Li₃Y(PS₄)₂ 국소 26.03 대 비국소 228.00 (×8.8). 저자: *"Using only local projectors typically leads to an underestimation of Li-ion diffusion"* → 비국소 항을 채택했다.
  - ⚠ 그림 안에 **같은 1000 K 의 FPMD 기준값이 없다**. 캡션의 기준값은 다른 온도다 (Li₃Y(PS₄)₂ 300 K 2.16 mS cm⁻¹ · Li₂CsI₃ 500 K 0.22 mS cm⁻¹). 이 그림이 보여 주는 것은 '비국소 항을 넣으면 σ 가 ×3.6–×8.8 오른다' 까지다. '국소 = 과소' 인지 '비국소 = 과대' 인지는 이 그림으로 못 가른다 — 정작 `Fig. 15` 는 비국소 판이 FPMD 를 과대평가한다고 말한다.
- `Fig. 9` [그림 인쇄] — self-consistent 반복마다 1000 K pinball σ (mS cm⁻¹):

| 물질 | 반복별 σ | 우리 읽기 |
|---|---|---|
| Li₁₀Si₂PbO₁₀ | 21.44 / 20.20 / 29.01 | 안정 |
| Li₄CO₄ | 25.14 / 981.03 / 544.39 | β₂ −0.38 → 1.38 에서 ×39 점프 |
| Li₈SeN₂ | 1415.43 / 1890.90 / 5102.93 | 멈추지 않은 모양 · `Table 2` 의 pinball 467 과 안 맞는다 |
| Li₃Sc₂(PO₄)₃ | 9.38 / 13.13 / 10.30 / 14.11 / 11.00 | 계수 수렴 뒤 ×1.4 흔들림 |
| Li₄Mo₃O₈ | 52.74 / 133.97 / 100.71 / 119.69 / 208.21 / 121.28 | 계수 수렴 뒤 ×2.1 |
| Li₇NbO₆ | 99.99 / 33.99 / 25.17 / 19.75 / 21.29 / 19.36 / 50.71 | 계수 수렴 뒤 ×2.7 |

  - 캡션: *"For most structures pinball coefficients converge after two of these self-consistent iterations, with the estimate of Li-diffusion remaining largely unchanged"* · 수렴 뒤 달라진 것은 *"the inherent stochasticity of the thermostat"* 탓이라 한다.
  - 우리 읽기: **같은 해밀토니안 · 같은 온도에서 반복만 바꿔도 σ 가 ×1.4–×2.7 흔들린다** (우리 산수 — 계수 수렴 뒤 구간의 최대 / 최소). 저자 말대로 열욕 잡음이라면, 문턱 1 mS cm⁻¹ 근처의 단일 런 판정은 이 폭만큼 흔들린다. 우리 '멀티시드 판정만' 규율과 같은 얘기다. 캡션의 *"largely unchanged"* 는 이 숫자와 안 맞는다.

### 5.3 기지 77 (§3.2.1)
- 132 중 77 을 문헌 검토로 '이미 알려진 이온전도체' 로 빼고 FPMD 를 안 돌렸다. 목록은 본문 산문 하나다 — 문헌 46 조성 + Kahle 이 '유망' 으로 낸 8 + Kahle FPMD 에서 저온 확산이 '미미' 했던 17 = 이름 71 개 (우리 셈 · 구조 77 과의 차는 다형일 수 있다 — 구조 단위 목록이 없어 확인 불가).
- 섞인 것: LiBr · LiCl (*"show negligible Li-ion conduction without doping"*) · LiZnPS₄ (*"a poor ionic conductor"*) · Li₅AlS₄ (*"experimentally reported to have low ionic conductivity at room temperature"*) · Li₂S · Li₂Se · LiS (*"used as cathode material"* · *"part of Li-S battery system"*) · LiBF₄ (액체 전해질 염) · Kahle 의 '미미' 17 (Li₆PS₅I · Li₅P(S₂Cl)₂ · Li₃Sc₂(PO₄)₃ 등).
- ⇒ '기지 77' 은 '알려진 고속 전도체' 라기보다 **'문헌에 이름이 있는 Li 화합물'** 이다. 이 집합으로 예측률을 매기면 안 된다 (§10-6).
- LiCF₃SO₃ · Li₅NBr₂ (= Li₅Br₂N) · Li₁₀N₃Br (= Li₁₀BrN₃) 는 기지 목록과 `Table 2` 에 둘 다 나온다 (같은 구조인지 미기재).
- Kahle 기술: Li₃CsCl₄ · LiAlSiO₄ 는 Kahle 그룹 B (잠재) 인데 *"Kahle et al. proposed following as fast Li-ion conductors"* 목록에 넣었다 (kahle2020 digest 대조).

### 5.4 비확산 18 (`Table 1` · `Fig. S41`–`S58` 안 봄)
- pinball 로는 1 mS cm⁻¹ 를 넘었는데 FPMD 1000 K 100 ps 에서 확산이 안 보인 18 종: Li₂Te₂O₅ · Li₂CsCl₃ · LiKSe · LiYS₂ · LiInSe₂ · LiAlS₂ · LiLuS₂ · Li₇Te₃O₉F · Li₅SiP₃ · Li₆RbBiO₆ · LiAuF₆ · Li₃Na₃Ga₂F₁₂ · LiZrS₂ · Li₂CdSnSe₄ · LiBa₄Ga₅Se₁₂ · Li₃Na₃Rh₂F₁₂ · Li₂HgO₂ · Li₂Ca₂Ta₃O₁₀. 저자: *"unlikely to demonstrate Li-ion conductivity in experiments unless significantly doped"*.
- `Fig. 15` 의 바닥 점들 (figure-read ≈20 개) 이 이 집합이다 — pinball D figure-read 2.2×10⁻⁷–1.2×10⁻⁴ cm² s⁻¹ 인데 FPMD 는 바닥.
- 판정 기준 (*"significant diffusion"*) 의 수치 정의가 없다. 바닥 점들의 가로 오차막대가 figure-read ≈5×10⁻⁸–1×10⁻⁶ cm² s⁻¹ 까지 뻗는다 — 1000 K 100 ps FPMD 의 실제 분해능은 그 근처다 (우리 읽기). 회색 바닥선 1×10⁻⁹ 는 100 ps 에 MSD 0.006 Å² 라 검출 한계가 아니라 그림의 바닥이다 (우리 산수).

### 5.5 잠재 25 (`Table 2` · `Fig. 10` · `Fig. S15`–`S40`)
- 1000 K 에서는 확산하는데 저온에서 *"do not display the same behaviour"*. 표 순서는 *"ranked according to their likelihood of exhibiting diffusion at lower temperatures"* 라 쓰지만, 실제로는 FPMD σ(1000 K) 내림차순이다 (Li₂P₂PdO₇ 만 예외).
- `Table 2` 전사 — **문헌 소환값** (σ 단위 mS cm⁻¹ · 1000 K · 띠틈 PBEsol eV):

| # | 물질 | DB · id | 띠틈 | pinball σ | FPMD σ | FPMD / pinball (우리 산수) |
|---|---|---|---|---|---|---|
| 1 | Li₂BeF₄ | MPDS S1935520 | 7.49 | 10 | 1822 | ×182 |
| 2 | Li₂Ti₄O₉ | MPDS S559372 | 3.2 | 1042 | 1348 | ×1.3 |
| 3 | LiY₂Ti₂S₂O₅ | COD 4124533 | 1.25 | 74 | 1251 | ×17 |
| 4 | Li₁₀BrN₃ | MPDS S1614518 | 1.79 | 4247 | 886 | ×0.21 |
| 5 | Li₂Cs₃Br₅ | ICSD 245978 | 3.79 | 106 | 594 | ×5.6 |
| 6 | Li₈SeN₂ | MPDS S1931016 | 1.88 | 467 | 588 | ×1.3 |
| 7 | Li₈TeN₂ | MPDS S1931019 | 2.28 | 214 | 446 | ×2.1 |
| 8 | LiCF₃SO₃ | ICSD 110018 | 6.78 | 40 | 384 | ×9.6 |
| 9 | Li₂ZnBr₄ | COD 1517836 | 3.75 | 8 | 357 | ×45 |
| 10 | LiBeP | ICSD 670551 · 42037 | 2.75 | 18 | 356 | ×20 |
| 11 | Li₅Br₂N | ICSD 78836 | 2.29 | 1351 | 344 | ×0.25 |
| 12 | Li₁₀Si₂PbO₁₀ | ICSD 78326 | 2.86 | 29 | 342 | ×12 |
| 13 | Li₂ZnGeSe₄ | COD 7031897 | 1.89 | 63 | 291 | ×4.6 |
| 14 | LiCs₂I₃ | ICSD 245984 | 3.41 | 1410 | 280 | ×0.20 |
| 15 | LiSr₂Br₅ | MPDS S1941469 | 3.53 | 176 | 263 | ×1.5 |
| 16 | LiGaSe₂ | COD 1531591 | 2.23 | 5 | 173 | ×35 |
| 17 | LiP₇ | ICSD 23621 | 1.56 | 11 | 133 | ×12 |
| 18 | LiMoPO₆ | COD 7701361 | 2.52 | 8 | 132 | ×17 |
| 19 | LiY(MoO₄)₂ | COD 1008103 | 3.22 | 660 | 68 | ×0.10 |
| 20 | Li₁₀B₁₄Cl₂O₂₅ | MPDS S1803375 | 6.30 | 13 | 65 | ×5.0 |
| 21 | Li₂P₂PdO₇ | COD 1000333 | 1.39 | 513 | 48 (FPMD 600 K 만) | — |
| 22 | Li₂B₃PO₈ | MPDS S1614518 | 5.49 | 45 | 41 | ×0.91 |
| 23 | Li₂B₂Se₅ | COD 1510746 | 1.84 | 84 | 20 | ×0.24 |
| 24 | Li₈Bi₂(MoO₄)₇ | ICSD 54021 | 2.95 | 7 | 12 | ×1.7 |
| 25 | Li₃AuS₂ | COD 4319430 | 1.86 | 895 | 8 | ×0.009 |

  - FPMD / pinball 비가 ×0.009–×182 (4 자릿수 넘게) 퍼지고, **25 중 17 행이 FPMD > pinball** 이다 (우리 산수). pinball 8 mS cm⁻¹ 로 겨우 문턱을 넘은 Li₂ZnBr₄ 가 FPMD 357 이다 — 문턱 아래로 떨어진 구조 중에도 전도체가 있을 수 있다는 뜻이다 (저자도 거짓 음성을 인정한다 · §5.7).
  - MPDS S1614518 이 Li₁₀BrN₃ · Li₂B₃PO₈ · (`Table 3` 의) Li₄Mo₃O₈ 세 물질에 같이 붙어 있다 — id 전사 오류다.
- 저자가 짚은 것: Li₁₀Si₂PbO₁₀ Ea 0.35 eV → 상온 < 0.1 mS cm⁻¹ · Li₂B₃PO₈ Ea 0.28 eV → 상온 ≪ 0.1 mS cm⁻¹ · Li₂BeF₄ (원자로 냉각재 · Be 독성) 는 *"on the order of several nanoseconds"* MD 가 있어야 저온을 볼 수 있다 · Li₈SeN₂ · Li₈TeN₂ (2010 합성 · 3 차원 확산) 는 질화물 공정이 어려워 *"we refrain from classifying them as the most promising candidates"*.
- **'저온을 못 본다' 의 근거** (본문 §3.2.3): Materzanini 의 t-LGPO (500 K 28 mS cm⁻¹) MSD ≈0.04 Å²/ps · o-LGPO (600 K 6 mS cm⁻¹) ≈0.005 Å²/ps · 입방 LLZO 20 mS cm⁻¹ ≈0.01 Å²/ps → *"simulations with durations of 100-200 ps are insufficient to accurately resolve diffusion in such systems. Consequently, the activation barriers, that we report, may not be entirely accurate due to lack of sufficient statistics at lower temperatures."* D 로 바꾸면 0.04 → 6.7×10⁻⁷ · 0.01 → 1.7×10⁻⁷ · 0.005 → 8.3×10⁻⁸ cm² s⁻¹ (우리 산수). 이 잣대가 §10-2 에서 다시 나온다.
- `Fig. 10` [그림 인쇄] (500 K): Li₄₀O₄₀Pb₄Si₈ σ 11.48 mS cm⁻¹ · D_Li 7.1×10⁻⁸ · MSD figure-read ≈0.33 Å² (≈82 ps) / Li₁₆B₂₄O₆₄P₈ σ 4.71 · D_Li 9.5×10⁻⁸ · MSD figure-read ≈0.42 Å² (≈70 ps). 본문은 이 그림을 *"displays Li-ion diffusion at lower temperatures"* 의 근거로 든다. **MSD 0.3–0.4 Å² 는 한 홉 (일반적인 Li 자리 간격 2.5–3 Å) 제곱의 5 % 남짓이라 열진동 수준이다** (우리 읽기). 같은 Li₂B₃PO₈ 500 K 가 `Fig. S22` 에는 σ 4.70 · MSD ≈0.97 Å² (157 ps) · 다른 호스트 D 로 찍혀 있다 — 같은 궤적을 다르게 분석한 것으로 보인다 (추정).
- `Fig. S22` (Li₂B₃PO₈ · [그림 인쇄]): 1000 K σ 40.60 · D 1.6×10⁻⁶ / 750 K 36.61 · 1.1×10⁻⁶ / 600 K 6.39 · 1.5×10⁻⁷ (MSD ≈0.83 Å²) / 500 K 4.70 · 9.5×10⁻⁸ (MSD ≈0.97 Å²). 구간 기울기 1000–750 K ≈0.12 eV 대 750–600 K ≈0.52 eV (우리 산수) — 한 직선이 아니다. Kahle 은 이 물질을 그룹 C (비확산) 로 냈다.
- `Fig. S24` (Li₂Cs₃Br₅ · ICSD 245978 · [그림 인쇄]): 1000 K σ 594.18 · D_Li 6.5×10⁻⁵ · D_Cs 2.0×10⁻⁶ · D_Br 2.9×10⁻⁶ (호스트도 움직인다) / 750 K 150.84 · D_Li 1.2×10⁻⁵ / 600 K 13.68 · D_Li 9.0×10⁻⁷ · D_Cs 2.4×10⁻⁷ (Li 의 27 %) / 500 K 5.16 · D_Li 2.8×10⁻⁷ (처음 ≈1.8 Å² 의 빠른 흔들림 뒤 거의 평탄 — figure-read). Kahle 은 같은 조성을 그룹 C 로 냈고 PBE 이완 부피가 −12.5 % 였다 — 실험 셀 (여기) 대 PBE 로 줄어든 셀 (Kahle) 의 부피 차가 판정을 뒤집었을 수 있다 (추정).
- `Fig. S16` (Li₆₄N₁₆Se₈ = Li₈SeN₂ · 1000 K · [그림 인쇄]): σ 587.91 · D_Li 4.9×10⁻⁶ · D_Se −8.0×10⁻⁹ · D_N −1.3×10⁻⁹ (음수 = 0 과 구별 안 되는 잡음) · MSD 가 오목하다 (figure-read ≈21 Å² at 65 ps · 기울기가 줄어드는 꼴). `Fig. S16` · `Fig. S17` 은 같은 물질을 두 그림으로 나눈 것이다 (캡션 같음 · S17 안 봄).
- 캡션만: `Fig. S14` 는 Li₄Mo₃O₈ 를 *"in a layered fashion, establishing this materials as a 3-dimensional Li-ion conductor"* 로 쓴다 — 한 문장에 층상과 3 차원이 같이 있다 (그림 안 봄).

### 5.6 고속 9 (`Table 3` · `Fig. 11`–`Fig. 14` · `Fig. S1`–`S14`)
→ §6 에 표 · 검산 · 저자 평가를 모았다.

### 5.7 대리모형 대 기준 (`Fig. 15`)
- 가로 D_FPMD · 세로 D_pinball (로그 · 2×10⁻¹⁰–2×10⁻⁴ cm² s⁻¹) · 음이온별 색 (S/Se · 할라이드 · O · N/P) · 굵은 회색 세로줄 = 1×10⁻⁹ (*"the threshold below which MSD convergence cannot be achieved with FPMD"*) · 점선 = 항등선.
- figure-read: 바닥 점 ≈20 개 (pinball D 2.2×10⁻⁷–1.2×10⁻⁴) · 확산 점 ≈32 개 · **모든 점이 항등선 위나 그 위쪽** (pinball 과대 ×1–×10³). 캡션도 *"all of the structures lie on or above it, suggesting that the pinball model typically overestimates the actual ionic conductivity"*.
- 본문: *"first-principles diffusion is not well reproduced by the pinball model, which generally tends to overestimate the diffusion coefficient"* · *"the number of false negatives is low"* · 단 *"the true number of false negatives would be much higher than illustrated in Fig. 15"* (pinball 단계에서 떨어진 구조 중 전도체가 있을 수 있다 · ref 298) · 기지 77 재발견을 근거로 *"an upper bound of ~85% as the overall predictive rate of our workflow"*.
- ⚠ **같은 논문의 표 · 그림과 안 맞는다** (§10-1): `Table 2` 25 행 중 17 행이 FPMD > pinball · `Fig. 9` 의 마지막 pinball σ 를 FPMD σ 에 맞대면 Li₇NbO₆ 50.71 대 418 (×0.12) · Li₁₀Si₂PbO₁₀ 29.01 대 342 (×0.085) · Li₄CO₄ 544 대 726 (×0.75) — 셋 다 항등선 **아래**여야 한다. 또 `Fig. 15` 의 가로 최댓값이 figure-read ≈2×10⁻⁵ 인데, Cs–Li 할라이드 다섯의 1000 K D_FPMD 는 4.9–9.4×10⁻⁵ 다 (`Fig. 12` figure-read · `Fig. S7` [그림 인쇄] Li₃Cs₂I₅ 9.4×10⁻⁵) — 그 점들이 그림에 없다 (본문은 이 그림이 §3.2.2–3.2.4 전부를 담는다고 쓴다).

---

## 6. 최종 후보 — 문헌 소환값 (우리 db 와 섞지 않는다) ★★

### 6a. `Table 3` 전사 (고속 9 · 표 순서 = Ea 오름차순)

| 물질 | DB · id | 띠틈 PBEsol (eV) | σ 500 K | σ 750 K | σ 1000 K (mS cm⁻¹) | Ea (eV) | 상온 σ (본문 · 외삽) | 구조 출처 |
|---|---|---|---|---|---|---|---|---|
| Li₄CO₄ | ICSD 245389 | 5.26 | 235 | 551 | 726 | 0.15 | 37 | 고압 이론 상 (Čančarević · Schön · Jansen 2007 · ref 282) |
| LiCsI₂ | ICSD 245986 | 3.32 | 203 | 340 | 698 | 0.16 | — | 합성 · 상평형 문헌 (refs 283 · 284) · id 는 Pentin 블록 (추정) |
| Li₃CsBr₄ | ICSD 245982 | 3.73 | 456 | 1035 | 1616 | 0.17 | — | Pentin · Schön · Jansen 2008 (이론 · ref 229) |
| Li₃Cs₂Br₅ | ICSD 245980 | 3.90 | 181 | 358 | 844 | 0.18 | — | 같음 (ref 229) |
| Li₇NbO₆ | MPDS S1818764 | 3.58 | 77 | 288 | 418 | 0.21 | ≈5 | 실험 (Hauck 1969 · ref 285) |
| Li₃Cs₂I₅ | ICSD 245987 | 3.43 | 161 | 554 | 1112 | 0.23 | — | 합성 문헌 (refs 286 · 287) · id 는 Pentin 블록 (추정) |
| LiCs₃Cl₄ | ICSD 245969 | 4.38 | 35 | 112 | 283 | 0.23 | — | refs 229 · 288 |
| Li₄Mo₃O₈ | MPDS S1614518 (중복 id) | 1.17 | 6 | 32 | 54 | 0.25 | 0.2 | 실험 (1999 · ref 289) |
| Li₅NaN₂ | ICSD 92313 | 1.49 | 279 | 1268 | 3609 | 0.28 | 4 | Schön · Wevers · Jansen 2000 '준안정 제안' (이론 · ref 290) |
| (기준) LGPS | Kahle 2020 | — | — | — | 1101 | 0.14 (`Fig. 11` 범례) | — | — |
| (기준) LLZO | Jalem 2013 (ref 281) | — | — | — | 295 | — | — | — |

- '이론 블록' 근거: ICSD 245969–245988 에 이 논문 · Kahle 의 Cs–Li 할라이드가 다 들어간다 (245969 LiCs₃Cl₄ · 245975 Li₃CsCl₄ · 245978 Li₂Cs₃Br₅ · 245980 · 245982 · 245984 LiCs₂I₃ · 245986 · 245987 · 245988 Li₂CsI₃). 이 논문은 Li₃CsCl₄ · Li₂CsI₃ 를 *"theoretical structures"* (ref 229) 라 부른다 — 그래서 블록 전체가 Pentin 2008 의 계산 예측 구조일 가능성이 높다 (추정 · ICSD 원 항목은 안 봤다).

### 6b. 값을 읽을 때 — 검산

**홉 수 검산** (ν₀ 10¹³ s⁻¹ **가정** · 차수 검산만 · 확산계수 · 전도도가 아니다 · 우리 산수):

| Ea (eV) | 해당 | 300 K 평균 대기 1/Γ | 500 K · 180 ps 의 N = Γ·t |
|---|---|---|---|
| 0.15 | Li₄CO₄ | ≈33 ps | ≈55 |
| 0.21 | Li₇NbO₆ | ≈0.34 ns | ≈14 |
| 0.25 | Li₄Mo₃O₈ | ≈1.6 ns | ≈5.4 |
| 0.28 | Li₅NaN₂ · Li₂B₃PO₈ | ≈5 ns | ≈2.7 |
| 0.35 | Li₁₀Si₂PbO₁₀ | ≈76 ns | ≈0.5 |

- 그림에 찍힌 500 K MSD 로 센 홉 수는 이보다 **×20–×50 적다**: Li₇NbO₆ MSD figure-read ≈3.6 Å² (147 ps · `Fig. S6`) → 홉 ≈0.46 회/Li (홉 2.8 Å 가정) 대 검산 ≈11 · Li₄Mo₃O₈ ≈0.73 Å² (158 ps · `Fig. S9`) → ≈0.09 회/Li (Li 24 개 합쳐 ≈2 회) 대 검산 ≈4.8 (우리 산수). ⇒ 이 Ea 는 단일 홉 장벽이 아니다. D 앞인자로 환산한 유효 시도 빈도가 10¹¹ s⁻¹ 대로 작거나 (ν_eff = 6 D₀ / a² · 같은 홉 2.8 Å · 3 차원 무작위 걸음 가정 · Li₇NbO₆ ≈4×10¹¹ · Li₄Mo₃O₈ ≈2×10¹¹ s⁻¹ · 우리 산수), 저온 점이 잡음이다. **'Ea 가 낮다 = 빠르다' 로 읽지 않는다.**
- **표 순서는 Ea 순서이지 상온 σ 순서가 아니다**: Li₄Mo₃O₈ (0.25 eV) 상온 0.2 mS cm⁻¹ · Li₅NaN₂ (0.28 eV) 상온 4 mS cm⁻¹.
- **상온 외삽 재검산** (500 K 점에서 D 아레니우스 + Nernst–Einstein · 우리 산수): Li₇NbO₆ 4.98 ✓ · Li₄Mo₃O₈ 0.21 ✓ · Li₄CO₄ 38.5 ✓ (본문 37) · Li₅NaN₂ 6.1 (본문 4 · ×1.5 — 적합선이 500 K 점 아래를 지나면 생길 수 있는 차).
- **σ 와 D 의 내부 정합** (σT/D 는 같은 셀이면 상수여야 한다 · 우리 산수): Li₇NbO₆ 네 온도 1.02–1.03×10¹¹ (±1 %) ✓ · Li₃Cs₂I₅ 1000 · 500 K 1.18×10¹⁰ ✓ · **Li₄Mo₃O₈ 600 K 만 ×2.7 튄다** (1.36×10¹¹ 대 다른 온도 4.9–5.2×10¹⁰ → D 가 맞다면 600 K σ ≈11.5 mS cm⁻¹ 이어야 한다 · `Fig. 13` · `Fig. S9` 의 31.74 라벨) · **Li₄CO₄ 는 1000 · 750 K 쌍 (3.8×10¹⁰) 과 600 · 500 K 쌍 (2.6×10¹⁰) 이 ×1.45 다르다** (`Fig. S1` · `Fig. S2`).
- **Li₄CO₄ 의 0.15 대 0.12**: `Table 3` 0.15 · `Fig. 11` 범례 0.12. `Fig. S1` · `Fig. S2` [그림 인쇄] 의 D_Li 1.9×10⁻⁵ / 1.1×10⁻⁵ / 8.8×10⁻⁶ / 4.5×10⁻⁶ 로 4 점 적합하면 0.117 eV (= 그림 범례), σT 로 적합하면 0.157 eV (= 표) 다 (우리 산수). 위의 ×1.45 와 같이 보면, 두 그림 (S1 = 1000 · 750 K · S2 = 600 · 500 K) 이 다른 셀 — 본문이 말한 Li₄CO₄ 의 다른 구조 — 에서 왔을 수 있다 (추정).

### 6c. 저자 평가 · 실험 상태 (9 종)
- **Li₇NbO₆** — 1969 합성. He et al. (*Adv. Energy Mater.* 2019 · ref 292) 가 계산으로 이미 이온전도체로 제안했다. Feng et al. (*Phys. Chem. Chem. Phys.* 2024 · ref 293) 실측: 상온 **0.008 mS cm⁻¹** (Ea 더 높음) · W 도핑 0.28 mS cm⁻¹. 저자는 차이를 *"the two structures possess different space groups and lattice parameters despite sharing the same stoichiometry"* 로 돌린다. 저자 추천 1 순위 (*"holds significant potential as an excellent electrolyte"*). ⚠ 초록의 *"Li7NbO6 which shows a remarkable ionic conductivity of ∼5 mS/cm at room temperature"* 는 500–1000 K 외삽이고, 유일한 실측 (다른 상) 은 ×600 낮다.
- **Li₄Mo₃O₈** — 미도핑 1999 · Y 도핑 1980 합성. *"both materials possess low activation barriers, with the yttrium-doped version performing slightly better"* — **Y 도핑 데이터가 표 · 그림 어디에도 없다**. 띠틈 1.17 eV (문턱 바로 위 · Mo 의 낮은 산화수 — 전자 전도 · 산화환원 위험은 논의 없음).
- **Li₅NaN₂** — Schön 2000 이 Li₃N 유도체로 *"proposed the metastable Li5NaN2"* (이론 구조). Na 도 같이 확산한다 (`Fig. 13` [그림 인쇄] 600 K D_Na 2.0×10⁻⁷ · Li 의 10 %). 띠틈 1.49 eV. 저자는 Li₃N 처럼 도핑으로 좋아질 수 있다고 본다.
- **Li₄CO₄** — 고압 이론 상 · 상압에서 탄산염으로 분해할 수 있다 → *"we have opted not to list it as a promising candidate until further validation"* — 그런데 `Table 3` · 초록의 9 종에는 들어 있다.
- **Cs–Li 할라이드 다섯** (LiCsI₂ · Li₃CsBr₄ · Li₃Cs₂Br₅ · Li₃Cs₂I₅ · LiCs₃Cl₄) — *"some of which were first proposed by Pentin et al. using ab initio methods"* · LiCsI₂ · Li₃Cs₂I₅ · Li₂CsI₃ 는 *"have all been successfully synthesised"* (같은 구조인지는 본문이 안 가른다) · *"we hesitate from designating these materials as the top candidates"*. 본문은 Ea 를 *"ranging from 0.15 to 0.25 eV"* 로 쓰는데 표는 0.16–0.23 이다. 1000 K 에서는 호스트도 움직인다 (`Fig. S7` [그림 인쇄] Li₃Cs₂I₅ D_Cs 1.2×10⁻⁶ · D_I 9.5×10⁻⁷ · 호스트 MSD figure-read ≈5 Å²).
- **실험 검증: 0** — 9 종 어느 것도 이 논문이 합성 · 측정하지 않았다.

### 6d. 결론 절의 '7 종' — 본문 · 표와 다르다
- 결론: *"leading to the discovery of seven promising materials, including the oxides LiY(MoO4)2, Li4Mo3O8 and Li7NbO6, the nitrides Li8SeN2 and Li8TeN2, and Cs-doped iodides LiCsI2 and Li3Cs2I5. These materials demonstrated excellent activation barriers and Li-ion diffusion near room temperature comparable to or exceeding that of LGPS"* + *"five other materials with similar levels of ionic conductivity, although their synthesisability remains uncertain"*.
- 그런데 LiY(MoO₄)₂ · Li₈SeN₂ · Li₈TeN₂ 는 `Table 2` (저온 미해상) 다. 질화물 둘은 §3.2.3 에서 *"we refrain from classifying them as the most promising candidates"* 라 했고, 바로 다음 문장은 Li₈SeN₂ 를 다시 '저온을 못 본 25 종' 의 예로 든다. 초록 · §3.2.4 · SI 는 9 종이다. Li₄Mo₃O₈ (상온 0.2 mS cm⁻¹) 를 *"comparable to or exceeding that of LGPS"* 로 묶은 것도 숫자와 안 맞는다.
- ⇒ **인용할 후보 목록은 `Table 3` 9 종이다** (v1 기준 · 출판본에서 고쳐졌을 수 있다).

---

## 7. 황화물 · argyrodite · Li₂S · Li₆PS₅Cl 모음 ★

| 항목 | 이 논문에서 | 기준 (reference) 으로 썼나 |
|---|---|---|
| Li₆PS₅X argyrodite | 서론에서만 (Deiseroth 2008 · ref 30). **부분점유 필터 (10,644 제외) 에서 LPSCl · LPSBr 가 빠졌다** — Kahle 때와 같은 사각지대 (로드맵 S9) | 아니다 |
| Li₆PS₅Cl | 이름이 안 나온다 | 아니다 |
| Li₆PS₅I (질서) | 기지 77 의 Kahle '미미' 17 에 이름만 (FPMD 안 함) | 아니다 |
| Li₅P(S₂Cl)₂ (= Li₅PS₄Cl₂) | 같음 (Kahle '미미' 17) | 아니다 |
| Li₇PS₆ 도핑 (같은 그룹 Muy 2025 · ref 50) | 서론이 argyrodite 계열의 *"all possible doping strategies"* 를 본 연구로 소개한다 — 그 논문은 Li₇PS₆ 의 도펀트 24 종이다 (과장 · `muy2025_li7ps6_dopant_engineering_conductivity` 대조) | 아니다 |
| LGPS | **유일한 수치 기준** — `Fig. 11` · `Fig. 12` 에 Kahle 2020 데이터 (범례 Ea 0.14 eV) · `Table 3` 캡션 1000 K 1101 mS cm⁻¹ | **예** |
| Li₃Y(PS₄)₂ | `Fig. 8` 비국소 시험 계 (1000 K pinball 국소 26.03 대 비국소 228.00 mS cm⁻¹ [그림 인쇄]) · 기지 | 시험 계로만 |
| Li₂S | pinball 문턱을 넘었고 '기지' 로 분류 (*"Li2S is used as cathode material"* · ref 203) · **값 없음 · FPMD 없음** | 아니다 |
| Li₂Se · LiS | 같은 '기지' (양극 · Li–S 전지 구성) · LiS 의 정체 (Li₂S₂ 등) 는 미기재 | 아니다 |
| 기지의 티오인산염 · 칼코젠 | Li₇P₃S₁₁ · Li₃PS₄ · Li₄GeS₄ · Li₄SnS₄ · Li₄SnSe₄ · Li₂SiS₃ · Li₃BS₃ · LiInS₂ · Li₉S₃N · LiZnPS₄ (*"poor"*) · Li₅AlS₄ (*"otherwise known in the argyrodite family"* — 근거 미확인) | 아니다 |
| 비확산 (`Table 1`) 의 칼코젠 | LiKSe · LiYS₂ · LiInSe₂ · LiAlS₂ · LiLuS₂ · LiZrS₂ · Li₂CdSnSe₄ · LiBa₄Ga₅Se₁₂ (8 종) | — |
| 잠재 (`Table 2`) 의 칼코젠 | LiY₂Ti₂S₂O₅ · Li₂ZnGeSe₄ · LiGaSe₂ · Li₂B₂Se₅ · Li₃AuS₂ · Li₈SeN₂ · Li₈TeN₂ (7 종) | — |
| 최종 9 | **황화물 0** — 산화물 3 (Li₄CO₄ · Li₇NbO₆ · Li₄Mo₃O₈) · 질화물 1 · Cs–Li 할라이드 5 | — |

- 우리 쪽 의미: **이 깔때기로는 argyrodite 계를 볼 수 없다** (정수 점유 필터 + 호스트를 얼린 대리모형). Li₂S 는 '양극 재료' 라는 이유로 FPMD 에서 빠졌다 — Li₂S 양극 도핑 트랙에 가져다 쓸 Li₂S 확산값은 이 논문에 없다.

---

## 8. 우리와의 대조 ★

### 8a. 겹치는 값 — 없다
- 9 · 25 · 18 종 어느 것도 우리 원장 (`db/properties/canonical_registry.json`) 에 없다. 우리 계 (LPSCl comp1 · modelc · LPSOCl) 는 입구에서 빠졌다. **값 비교는 하지 않는다** — 아래는 방법 대조다.
- `our_dft_baseline.md` 의 띠틈 · 산화 개시 · 탄성 값과 맞댈 물질도 없다.

### 8b. 방법 대조표

| 항목 | Thakur 2026 | Kahle 2020 | 우리 (UMA MLIP-MD 규율 · cascade · Li₂S 양극 도핑) |
|---|---|---|---|
| 후보 풀 | 실험 DB 세 곳 전수 30,229 (규칙: Li 포함) | ICSD + COD 15,855 | cascade = 큐레이션 계획 91 종 (옛 47 = 06-29 O·F 판) · Li₂S 도핑 = 실험 쪽 도핑 표 + 자리 · 배열 규칙 열거 |
| 무질서 | 부분점유 제외 (10,644) | 제외 | disorder ensemble (LPSCl 은 S/Cl 자리 무질서가 본질) |
| 전자 거름 | PBEsol 띠틈 > 1 eV · 실험 기하 · 읽는 방법 미기재 | PBE 전도띠 점유 < 10⁻³ e · vc-relax 뒤 | 띠틈 = fixed-occupations nscf VBM/CBM 고유값 · 'wide-gap' 으로만 인용 |
| 구조 · 셀 | 실험 기하 (vc-relax 는 316 개 시험만) | PBE vc-relax | argyrodite DFT = 고정셀 + EOS (압력 어림 우선) · 이온 이완 · UMA 경로는 셀 필터 |
| 대리모형 | pinball — Li 만 움직임 · 호스트 · 밀도 동결 · 계마다 DFT 힘 10,000 성분에 4 계수 회귀 · self-consistent | 국소 pinball 3 계수 · 5,000 성분 | UMA-s-1p1 (omat) — 범용 MLIP · 전 원자가 움직인다 · 계마다 맞추지 않는다 · Li₃N 사용 금지 |
| 거름 문턱 | σ_pinball(1000 K) ≥ 1 mS cm⁻¹ (≈ D 10⁻⁸ · 우리 산수) | D 검출 바닥 10⁻⁸ | 판정 문턱을 카드에 결과 전에 적는다 · 비율만 · 멀티시드 |
| 기준 MD | FPMD (BOMD · PBEsol 추정) · 면간 ≥ 8 Å · 60–112 원자 · Bussi NVT · 1000 K 100 ps → 750/600/500 K 125/150/180 ps · **온도당 궤적 1** | FPMD PBE · Γ · d_inner 6.5 Å · ≥ 20 ps + 물질별 창 · 블록 오차 | UMA NVT Langevin · 2 fs · 마찰 0.02 · 평형 5 + 생산 200 ps · 600/800/1000 K · 600 K 3 시드 |
| D 추출 | MSD 기울기 · 창 · 블록 · 평형 미기재 · He 2018 분산 | 창 검증 · 블록 평균 · err(D) 자동 수렴 | MSD 창 2–50 ps 고정 · 자유절편 |
| σ | Nernst–Einstein · H = 1 | σ 환산 안 함 (D_tr 만) | Nernst–Einstein · H = 1 · **절대값 인용 금지** |
| Ea | 4 점 · 1/T 등간격 · Bayesian 오차 (값 미보고) | 4 점 · ± 보고 | 3 점 · 계 간 상대차로만 · 홉 수 검산 줄 동반 |
| 상온 외삽 | 수치로 보고 · 초록 간판 | 수치 신중 | 안 낸다 |
| 판정 등급 | 기지 · 비확산 · 잠재 · 고속 (FPMD 판정 수치 기준 없음) | A · B · C · D + 기지 | 로드맵 S3 — 판정 등급 · 검출 바닥 (설계 중) |
| 실험 검증 | 0 | 0 | 0 (계산 캠페인) |

### 8c. HTCS 다섯 요소로 맞대기 (`kb/concepts/htcs.md` §1)

| 요소 | Thakur 2026 | 우리 cascade (큐레이션 91 종) | 우리 Li₂S 양극 도핑 |
|---|---|---|---|
| 1 후보 라이브러리 | 규칙 (Li 포함 · 실험 DB 세 곳 전수) ✓ — 다만 '실험' 표지가 이론 항목을 못 걸렀다 (§6c) | 큐레이션 (요소 1 이 약하다 · S6 감사로 채울 자리) | 도펀트는 실험 쪽 표 (큐레이션) · 자리 · 배열은 규칙 열거 |
| 2 같은 규약 자동 계산 | AiiDA · aiida-flipper ✓ | UMA · DFT 같은 규약 ✓ | 같음 ✓ |
| 3 지표 | 띠틈 > 1 eV · σ_pinball(1000 K) · D_FPMD · Ea | 축마다 지표 | 고용 · 공공 결합 · 공공 이동 (트랙 허브 기준) |
| 4 단계적 거름 | 구조 → 띠틈 → pinball → 문헌 → FPMD ✓ · 수치 문턱은 둘 (1 eV · 1 mS cm⁻¹) · FPMD 판정은 정성 | 싼 축 먼저 ✓ | UMA → DFT ✓ |
| 5 산출물 | 9 종 + 데이터 공개 (Materials Cloud) · 실험 0 | `db/properties/` | 카드 · 원장 |

- **이 논문이 보여 주는 HTCS 의 실제 비용 구조**: 30,229 항목 중 계산에 들어간 것은 1,499 (5 %) 이고, 기준 계산 (FPMD) 까지 간 것은 55 (0.18 %) 다. 깔때기의 앞단 (구조 규칙 · 중복 제거) 이 수를 95 % 줄였고 계산은 하나도 안 들었다.

### 8d. 진짜 차이인가 방법 인공물인가
- **pinball ≠ UMA** — pinball 은 계마다 DFT 힘에 맞춘 물리 모형 (호스트 동결), UMA 는 범용 MLIP (호스트도 움직이고 계마다 안 맞춘다). 같은 것은 '대리모형 → 기준' 의 대리 자리에 있다는 것뿐이다. 이 논문의 pinball 오차 (×0.009–×182) 를 UMA 오차의 추정으로 옮기지 않는다.
- **Kahle 대 Thakur 판정이 갈린 물질** (Li₂Cs₃Br₅ · Li₂B₃PO₈ · Li₄Mo₃O₈) 은 '진짜 차이' 근거로 못 쓴다 — 범함수 (PBE 대 PBEsol) · 셀 (PBE 이완 대 실험) · k (Γ 대 미기재) · 단일 궤적이 다 섞였다.

---

## 9. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1 | AiiDA DB 일부 (단일점 계산 그래프) — **안 봄** (캡션) | provenance 예시 — 활용 없음 |
| 2 | Li₇NbO₆ 한 물질의 provenance 그래프 — **안 봄** | 같음 |
| 3 | 전처리 흐름: 30,229 (COD 8,007 · ICSD 8,917 · MPDS 13,305) → CIF 22,842 → 정수 점유 12,198 (부분 9,532 + Li 부분 1,112) → 유일 5,239 (중복 6,959) → 조성 1,550 → 거리 1,499 [그림 인쇄] | ★ 요소 1 (규칙 풀) 의 수치 실례 · 원 항목 ×1.9 에 유일 +5.6 % (Kahle 대비 · 우리 산수) — S6 감사 설계 근거 |
| 4 | aiida-flipper self-consistent 흐름 (ConvergeDiffusion → PreProcess → Fitting → LinDiffusion) — **안 봄** (캡션) | 대리모형 재적합 고리의 꼴 |
| 5 | 계산 단계 흐름: 1,499 → 절연 982 · 도체 478 · 실패 170 → 잠재 132 → 고속 9 · 잠재 25 · 기지 77 · 비확산 738 [그림 인쇄] | ★ 깔때기 숫자 정본 · 잎 합 1,497 (2 차 · 우리 산수) |
| 6 | 띠틈 실험 기하 대 이완 기하 · 색 = V_rel/V_exp (figure-read ≈0.65–2.25) · 1 eV 점선 | 띠틈 거름은 실험 기하로 충분하다는 근거 (거짓 양성 6/316) — 문턱이 낮아서다 |
| 7 | V_rel/V_exp 히스토그램 (N = 316 · 봉우리 figure-read ≈0.98 · 꼬리 ≈0.64–1.70) | PBEsol 약수축 대 PBE 팽창 (Kahle +4 %) — 범함수 의존 |
| 8 | 국소 대 비국소 pinball MSD (1000 K · ≈720 ps) — Li₂CsI₃ 278.28 대 1004.88 · Li₃Y(PS₄)₂ 26.03 대 228.00 mS cm⁻¹ [그림 인쇄] | 대리모형 한 항이 σ 를 ×3.6–×8.8 움직인다 · 같은 온도의 기준값 없음 |
| 9 | self-consistent 반복별 MSD 와 계수 (6 물질 · 반복별 σ [그림 인쇄]) | ★ 계수 수렴 뒤 반복 흔들림 ×1.4–×2.7 = 단일 런 잡음 폭 (멀티시드 근거) · Li₈SeN₂ 5102.93 대 `Table 2` 467 |
| 10 | 500 K MSD — Li₁₀Si₂PbO₁₀ (σ 11.48 · D 7.1×10⁻⁸ · MSD figure-read ≈0.33 Å²) · Li₂B₃PO₈ (σ 4.71 · D 9.5×10⁻⁸ · ≈0.42 Å²) | ★ '저온에서도 확산한다' 의 근거가 홉 한 번에도 못 미치는 MSD — 검출 바닥 사례 (로드맵 S3) |
| 11 | 산화물 · 질화물 D 아레니우스 — 범례 Ea Li₅NaN₂ 0.28 · Li₄CO₄ 0.12 · Li₇NbO₆ 0.21 · Li₄Mo₃O₈ 0.25 · LGPS 0.14 [그림 인쇄] · 세로축 단위 'cm^s' 오식 | Li₄CO₄ 0.12 대 `Table 3` 0.15 · Y 도핑 Li₄Mo₃O₈ 없음 |
| 12 | 할라이드 D 아레니우스 — Li₃Cs₂I₅ 0.23 · Li₃CsBr₄ 0.17 · LiCsI₂ 0.16 · Li₃Cs₂Br₅ 0.18 · LiCs₃Cl₄ 0.23 [그림 인쇄] · 500 K 에서 LiCsI₂ · Li₃CsBr₄ 의 D 가 LGPS 보다 크다 (figure-read) | 할라이드 D (문헌값) · 1000 K 점은 녹는점 문제 (§10-9) |
| 13 | 600 K MSD — Li₄₂Nb₆O₃₆ (σ 138.69 · D_Li 8.1×10⁻⁷) · Li₂₄Mo₁₈O₄₈ (31.74 · 1.4×10⁻⁷) · Li₄₀C₁₀O₄₀ (386.28 · 8.8×10⁻⁶) · Li₅₀N₂₀Na₁₀ (363.00 · 2.0×10⁻⁶ · D_Na 2.0×10⁻⁷) [그림 인쇄] | Li₄Mo₃O₈ 600 K σ 라벨이 D 와 ×2.7 안 맞는다 (§6b) |
| 14 | 600 K MSD — Cs–Li 할라이드 다섯 (σ 79.35–752.47 · D_Li 8.3×10⁻⁶–2.1×10⁻⁵ · 호스트 ≈10⁻⁷ [그림 인쇄]) · 캡션은 'Cs-doped bromides' 인데 요오드화물 · 염화물도 있다 | — |
| 15 | D_pinball 대 D_FPMD (1000 K · 로그) · 바닥 1×10⁻⁹ · 항등선 · 모든 점이 항등선 위 (figure-read) | ★★ 대리모형 검증 그림의 꼴 — 단 `Table 2` · `Fig. 9` 와 모순 (§10-1) · 바닥 점 가로 오차막대 figure-read ≈5×10⁻⁸–1×10⁻⁶ = 실제 분해능 |
| S1 | Li₄₀C₁₀O₄₀ (Li₄CO₄) 1000 · 750 K MSD — σ 726.16 · 551.11 · D_Li 1.9×10⁻⁵ · 1.1×10⁻⁵ [그림 인쇄] | σT/D 가 S2 와 ×1.45 다르다 (§6b) |
| S2 | Li₄₀C₁₀O₄₀ 600 · 500 K MSD — σ 386.28 · 234.84 · D_Li 8.8×10⁻⁶ · 4.5×10⁻⁶ [그림 인쇄] | 같음 · S1 과 다른 구조일 수 있다 (추정) |
| S3–S5 | LiCsI₂ · Li₃CsBr₄ · Li₃Cs₂Br₅ 전 온도 MSD — **안 봄** | — |
| S6 | Li₇NbO₆ 전 온도 MSD — σ 418.33 / 287.88 / 138.69 / 77.26 · D_Li 4.1×10⁻⁶ / 2.1×10⁻⁶ / 8.1×10⁻⁷ / 3.8×10⁻⁷ [그림 인쇄] · 500 K MSD figure-read ≈3.6 Å² (147 ps) | 간판 후보의 500 K 점 = 홉 ≈0.5 회/Li (우리 산수) |
| S7 | Li₃Cs₂I₅ — 1000 K σ 1112.52 · D_Li 9.4×10⁻⁵ · D_Cs 1.2×10⁻⁶ · D_I 9.5×10⁻⁷ (호스트 MSD figure-read ≈5 Å²) / 750 K 554.22 / 600 K 253.48 / 500 K 161.19 · D_Li 6.8×10⁻⁶ [그림 인쇄] | 1000 K 에서 호스트가 움직인다 — 동결 호스트 가정 밖 · `Fig. 15` 가로 최댓값 밖 |
| S8 | LiCs₃Cl₄ — **안 봄** | — |
| S9 | Li₄Mo₃O₈ — 1000 K 54.14 · 1.1×10⁻⁶ / 750 K 32.56 · 4.7×10⁻⁷ (계단꼴 MSD) / 600 K 31.74 · 1.4×10⁻⁷ / 500 K 6.36 · 6.5×10⁻⁸ (MSD figure-read ≈0.73 Å² · 158 ps) [그림 인쇄] | 600 K 라벨 불일치 · 500 K = Li 24 개 합쳐 홉 ≈2 회 (우리 산수) |
| S10 | Li₅NaN₂ — **안 봄** | — |
| S11–S14 | Li 밀도 600 K (Li₇NbO₆ · Li₅NaN₂ · Li₄CO₄ · Li₄Mo₃O₈) — **안 봄** (캡션: S14 는 '층상' 이면서 '3 차원') | — |
| S15 | Li₂P₂PdO₇ 600 K 만 (비싸서) — **안 봄** | `Table 2` 기준 (1000 K 확산) 밖의 행 |
| S16 | Li₆₄N₁₆Se₈ (Li₈SeN₂) 1000 K — σ 587.91 · D_Li 4.9×10⁻⁶ · 호스트 D 음수 · MSD 오목 [그림 인쇄] | — |
| S17 | Li₈SeN₂ 나머지 온도 — **안 봄** | — |
| S18–S21 · S23 | Li₁₀Si₂PbO₁₀ · Li₈TeN₂ · LiY(MoO₄)₂ · LiCs₂I₃ · Li₂BeF₄ — **안 봄** | — |
| S22 | Li₂B₃PO₈ 전 온도 — σ 40.60 / 36.61 / 6.39 / 4.70 · D 1.6×10⁻⁶ / 1.1×10⁻⁶ / 1.5×10⁻⁷ / 9.5×10⁻⁸ [그림 인쇄] | 비아레니우스 (구간 0.12 대 0.52 eV · 우리 산수) · `Fig. 10` 과 같은 런의 다른 분석 |
| S24 | Li₂Cs₃Br₅ 전 온도 — σ 594.18 / 150.84 / 13.68 / 5.16 [그림 인쇄] · 1000 K 호스트 이동 | Kahle C → 여기 잠재 (부피 차 추정) |
| S25–S40 | `Table 2` 나머지 16 종 전 온도 MSD (S35 캡션의 'LiCS(OF)3' = LiCF₃SO₃) — **안 봄** | — |
| S41–S58 | `Table 1` 18 종 1000 K MSD — **안 봄** | — |
| Table 1 | 비확산 18 (DB · id · 참고문헌) — PDF 텍스트로 전사 | §5.4 |
| Table 2 | 잠재 25 (pinball / FPMD σ 1000 K · 띠틈) — PDF 텍스트로 전사 | §5.5 전사 · FPMD / pinball ×0.009–×182 |
| Table 3 | 고속 9 (σ 500 / 750 / 1000 K · Ea · 띠틈) — PDF 텍스트로 전사 | §6a 전사 |

---

## 10. 비판 — 이 논문의 약한 곳 ★

1. **대리모형 검증이 자기 표와 반대 방향이다.** `Fig. 15` (캡션 포함) 는 *"all of the structures lie on or above"* 항등선 — pinball 이 늘 과대평가한다. `Table 2` 는 25 중 17 행이 FPMD > pinball (최대 Li₂BeF₄ ×182) 이고, `Fig. 9` 의 마지막 pinball σ 도 Li₇NbO₆ · Li₁₀Si₂PbO₁₀ · Li₄CO₄ 에서 FPMD 보다 작다. `Fig. 15` 에는 Cs–Li 할라이드의 1000 K D (4.9–9.4×10⁻⁵) 자리에 점이 없다. 셋이 같이 맞을 수 없다 — 그래서 *"the number of false negatives is low"* 와 예측률 85 % 를 받칠 근거가 사라진다. 남는 것은 'pinball 은 거름으로만 쓰고, 오차 방향은 계마다 다르다' 이다.
2. **저온 점이 저자 자신의 해상 기준에도 못 미친다.** §3.2.3 은 MSD 0.01 Å²/ps (D ≈1.7×10⁻⁷) 를 100–200 ps 로는 *"insufficient"* 라고 썼다. 그런데 Ea 를 낸 점에 Li₄Mo₃O₈ 500 · 600 K (6.5×10⁻⁸ · 1.4×10⁻⁷) · Li₂B₃PO₈ (9.5×10⁻⁸ · 1.5×10⁻⁷) · Li₁₀Si₂PbO₁₀ 500 K (7.1×10⁻⁸) 가 들어 있고, 간판 Li₇NbO₆ 500 K (3.8×10⁻⁷) 도 경계다. 그림에 찍힌 MSD 로 세면 Li₇NbO₆ 500 K 는 Li 하나당 홉 ≈0.5 회 · Li₄Mo₃O₈ 는 셀 전체 ≈2 회다 (§6b). Ea 와 상온 외삽은 이 점들에 달려 있다.
3. **판정이 단일 궤적 · 수치 기준 없음이다.** FPMD 는 온도마다 궤적 하나 · 시드 · 블록 · 창 · Ea 오차 미보고 · '유의한 확산' 의 문턱 없음. 셀의 Li 가 9 개 (LiCs₃Cl₄) · 16 개 (LiCsI₂) 인 계도 있다 — He 2018 (ref 156) 분산식으로 보면 오차가 커야 하는 조건인데 값이 없다. 같은 pinball 해밀토니안의 반복도 ×1.4–×2.7 흔들렸다 (`Fig. 9`) — FPMD 도 단일 런이면 문턱 근처 판정은 믿을 수 없다.
4. **'실험 구조만' 원칙이 최종 9 종에서 깨졌다.** Li₄CO₄ (고압 이론 상) · Li₅NaN₂ (*"proposed the metastable"*) · Li₃CsBr₄ · Li₃Cs₂Br₅ (Pentin 2008 이론 · ref 229 만 인용) — 적어도 4 종. 나머지 Cs–Li 할라이드도 같은 ICSD 번호 블록이다 (추정). 이 논문은 Li₂CsI₃ 를 p9 에서 *"theoretical structures"*, p13 에서 *"successfully synthesised"* 로 쓴다. ICSD 의 이론 항목은 '실험 DB' 에 들어 있어도 실험 구조가 아니다 — 풀 규칙이 출처 표지를 안 봤다.
5. **표 · 그림 · 본문 숫자가 엇갈린다** (v1): Li₄CO₄ Ea 표 0.15 대 그림 0.12 (§6b) · Li₄Mo₃O₈ 600 K σ 라벨 ×2.7 · `Fig. 9` Li₈SeN₂ pinball 5102.93 대 `Table 2` 467 · MPDS S1614518 이 세 물질에 중복 · ref 277 이 Li₁₀B₁₄Cl₂O₂₅ · Li₃AuS₂ 두 물질에 같이 · 참고문헌 중복 세 쌍 (49 = 166 · 59 = 112 · 110 = 176) · `Fig. S58` 캡션 꼬리의 'Fig. 5' · `Fig. 11` 세로축 'cm^s' · 결론의 *"Li-ion superconductor"* · Cs–Li 할라이드 Ea 본문 0.15–0.25 대 표 0.16–0.23 · `Fig. 5` 잎 합 2 차.
6. **예측률 '상한 ≈85 %' 의 분모가 부풀었다.** (132 − 18) / 132 = 86 % 꼴인데, 이것은 기지 77 을 전부 '맞힌 것' 으로 센 값이다. 기지를 빼고 FPMD 를 돌린 것만 보면 34/52 = 65 % (Li₄CO₄ 다른 구조 셋 포함 37/55 = 67 %) · 기지 안의 Kahle '미미' 17 과 LiBr · LiCl 을 음성으로 세면 92/129 ≈71 % (우리 산수). 어느 분모든 85 % 보다 낮다. 게다가 `Table 2` 의 '확산' 은 1000 K 만이다 — 저온까지 본 '고속' 만 세면 9/52 ≈17 % 다.
7. **'기지 77' 의 정의가 넓다** (§5.3): 'poor' · 'negligible without doping' · 'low at room temperature' · 양극 재료 · 액체 전해질 염 · Kahle 이 '미미' 로 낸 17 종이 다 들어간다. 이 집합은 FPMD 를 건너뛰었으므로, 거짓 양성이 이 안에 숨어 있어도 셀 수 없다.
8. **결론 절의 '7 종' 이 표 9 종과 다르다** (§6d) — 질화물 둘은 본문이 추천에서 뺐고, Li₄Mo₃O₈ 를 LGPS 급으로 묶었다.
9. **1000 K 단일점의 물리 상태를 확인하지 않았다.** 일반 상수로 FLiBe (Li₂BeF₄) 녹는점 ≈732 K · LiI ≈742 K · LiBr ≈825 K · LiCl ≈878 K — 1000 K 는 그 위다. `Table 2` 1 위 Li₂BeF₄ (FPMD 1822 mS cm⁻¹) 는 원자로에서 용융염으로 쓰인다는 바로 그 물질이고 (본문도 냉각재라 쓴다), Cs–Li 할라이드는 1000 K 에서 호스트 D 가 10⁻⁶ 대다 (`Fig. S7` · `Fig. S24`). 고정 부피 100 ps 에서는 과열 고체 · 부분 용융을 가려낼 수 없다 (추정) — 1000 K 순위 · 1000 K 를 포함한 Ea 가 그만큼 흔들린다.
10. **띠틈 1 eV 문턱은 전해질로는 낮다.** Li₄Mo₃O₈ 1.17 eV · Li₅NaN₂ 1.49 eV 가 최종 9 에 있다. PBEsol 은 띠틈을 과소평가하니 실제 띠틈은 더 클 수 있지만, 산화환원 활성 (Mo) · 전기화학 창은 계산하지 않았다 — '전해질 후보' 라 부르기 전에 걸러야 할 축이 빠졌다 (저자 범위 밖이라고 명시는 했다).
11. **uMLIP 를 배제한 잣대가 자기 대리모형에는 적용되지 않았다.** uMLIP 는 *"not yet accurate enough"* 로 배제하면서, 자기 pinball 은 `Fig. 15` 기준 ×1–×10³ 과대 (`Table 2` 기준 ×0.009–×182) 인데 초록에 *"accuracy similar to density functional theory"* 로 소개한다. 자기 FPMD 집합으로 uMLIP 를 같이 재 봤다면 비교가 됐을 것이다.
12. **실험 대조가 하나뿐이고, 그것과 ×600 어긋난다** — Li₇NbO₆ (다른 상이라는 설명은 가능하지만 확인 안 됨). 초록은 그래도 *"shows"* 로 쓴다.

---

## 11. 저자가 스스로 적은 한계 · 실험 상태

- 외삽: *"it is important to note that this estimation is based on the extrapolation of the Arrhenius plot, where a change of slope is possible"* (결론).
- 저온 통계: *"the activation barriers, that we report, may not be entirely accurate due to lack of sufficient statistics at lower temperatures"* (§3.2.3).
- 거짓 음성: *"the true number of false negatives would be much higher than illustrated in Fig. 15 … which underscores the difficulty in quantifying the true predictive power of the pinball model"*.
- 대리모형: *"first-principles diffusion is not well reproduced by the pinball model, which generally tends to overestimate the diffusion coefficient"*.
- 기하: 실험 기하만 · 거짓 양성 < 2 % 를 비용 때문에 받아들인다.
- Haven = 1 (보수적이라고 주장 — 실제 H < 1 이면 σ 가 더 크다).
- 합성 가능성: Li₄CO₄ (고압 · 분해 가능) · Cs–Li 할라이드 (*"experimental validation for these materials is still pending"*) · Li₅NaN₂ (Na 동시 확산) · 질화물 공정 · Li₂BeF₄ (Be 독성).
- 다음 단계: ML 로 긴 MD (Li₂BeF₄ 등) · 공개 데이터로 *"universal-Li"* MLIP 학습.
- **실험 검증: 0** — 비교한 실험값은 Li₇NbO₆ 하나 (Feng 2024 · 다른 상 · 0.008 mS cm⁻¹ · W 도핑 0.28 mS cm⁻¹).

---

## 12. 적용 인사이트 ★

1. **대리 → 기준 사이의 정량 차이는 크고, 방향도 하나로 안 정해진다.** pinball 은 그림에서는 늘 과대, 표에서는 대부분 과소였고 폭은 ×0.009–×182 다. 우리 Li₂S 도핑 (UMA → DFT) · cascade (UMA MD) 에서 UMA 로 '거르기' 까지는 되지만, 문턱 근처의 순위 · 비는 기준 계산 · 멀티시드로만 판정한다는 규율이 맞다. **문턱 · 판정 기준은 결과 전에 카드에 적는다** — 이 논문은 FPMD '유의' 의 문턱을 안 적어서, 남이 판정을 다시 해 볼 수가 없다.
2. **풀 출처 감사가 수 늘리기보다 값지다 (로드맵 S6 · HTCS 요소 1).** 원 항목 ×1.9 에 유일 구조 +5.6 % 였고, 'DB 항목 = 합성된 구조' 도 아니었다 (최종 9 중 이론 항목 4 종 이상). S6 감사 (MP 규칙 나열) 를 할 때 항목마다 출처 (실험 · 이론 · 고압) 칸을 같이 남긴다. 그리고 부분점유 필터를 쓰는 한 argyrodite 는 늘 빠진다 (S9) — 우리 계는 '무질서 앙상블' 로만 들어온다.
3. **검출 바닥은 궤적 길이에서 나온다 (로드맵 S3).** 100–180 ps 에서 D ≲ 2×10⁻⁷ cm² s⁻¹ 는 저자 스스로 'insufficient' 라 한 구간인데 Ea 계산에 들어갔다. 판정 등급을 '확산 · 미해상 · 비확산' 셋으로 두고, 미해상 바닥을 궤적 길이 · Li 수로 계산해 카드에 적고, 홉 수 검산 줄 (D-2026-09-27) 을 같이 싣는다. 고온 한 점 거름에는 녹는점 · 상전이 확인을 붙인다 (§10-9).
4. (덧붙임) **외부 기준 데이터 후보** — 이 논문의 FPMD 궤적 (Materials Cloud · ref 299) 은 비-argyrodite Li 전도체 ≈55 종의 PBEsol 데이터다. UMA 를 우리 계 밖에서 점검할 외부 집합으로 쓸 수 있다 — 단 1000 K 점 위주 · 질화물은 빼고 (UMA Li₃N 금지 규율) · 할라이드는 녹는점을 걸러서. ⚠ 데이터는 아직 안 열어 봤다 (v1 에 DOI 없음).

---

## 13. 인용 가능 문장 (영문 초안)

- "A recent high-throughput screening started from 30,229 Li-containing database entries and retained 5,239 unique and 1,499 chemically admissible structures, 982 PBEsol insulators, 132 fast diffusers in a frozen-host surrogate model, and 55 first-principles MD candidates, from which nine fast Li-ion conductors were reported [*Energy Environ. Sci.*, 19, 3214 (2026)]."
- "Doubling the number of raw database entries relative to an earlier screening by the same group increased the number of unique structures by only about 6 %." (우리 산수 — 두 논문의 값에서)
- "Partial-occupancy filters exclude Li-argyrodite electrolytes such as Li₆PS₅Cl from database-driven screenings of this kind."
- "In that screening, the surrogate-to-first-principles conductivity ratio at 1000 K spans more than four orders of magnitude in both directions; we therefore use surrogate dynamics only as a filter and not for ranking near a threshold."
- ⚠ 상온 σ · '예측률 85 %' · 'accuracy similar to DFT' 는 인용하지 않는다 (§14).

---

## 14. 주의 / 한계 (인용 규율)

- 문헌 수치는 **소환값**이다 — 우리 db 절대값과 같은 표에 방법 주석 없이 놓지 않는다. 우리 UMA MD 값 옆에 같은 양으로 놓지 않는다 (PBEsol FPMD · 단일 궤적 · 다른 물질).
- **Ea 를 인용할 땐 홉 수 검산 줄을 같이 싣는다** (§6b).
- **상온 σ (Li₇NbO₆ ≈5 mS cm⁻¹ 등) 는 인용하지 않는다** — 500–1000 K 외삽 · 유일한 실측 (다른 상) 0.008 mS cm⁻¹.
- 띠틈 (PBEsol · 읽는 방법 미기재) 은 거름 규칙으로만 — 'wide-gap' 이상으로 인용하지 않는다.
- 후보 목록은 `Table 3` 9 종 (v1) — 결론의 '7 종' 문장은 인용하지 않는다.
- '예측률 ≈85 %' · 'accuracy similar to DFT' · 'exclusively experimentally known materials' 는 인용하지 않는다 (§10-1 · §10-4 · §10-6).
- `Table 2` 의 FPMD / pinball 비 (×0.009–×182) 를 UMA 오차의 추정으로 옮기지 않는다 (다른 대리모형).
- argyrodite 물성 4 축 (A–D) 에 이 논문 수치를 넣지 않는다.
- `figure-read ≈` 값은 그림 판독이다. **(추정)** · **(우리 산수)** 문장은 논문 주장이 아니다.
- 원문 = arXiv v1 — 출판본 대조 전이다.

---

## 15. 기법 용어 미니사전

- **pinball 모형**: Li 이온만 움직이는 '핀볼' 로 보고, 호스트 격자 원자와 호스트 전자밀도는 얼린다. 에너지는 정전항 둘 + 얼린 밀도에 대한 Li pseudo 항으로 쓰고, 각 항 앞의 계수를 DFT 힘에 맞춘다. 호스트가 이완 · 진동하지 않으니 '격자가 비켜 주는' 확산은 못 본다.
- **국소 · 비국소 pseudopotential 항**: pseudopotential 은 이온심 근처에서 전자가 느끼는 퍼텐셜을 대신한다. 국소 부분은 위치만의 함수 (밀도와 곱해 적분), 비국소 부분은 각운동량 채널마다 다른 투영 연산자라 파동함수가 필요하다. β₂ 가 이 비국소 부분이다 — 정확해지지만 비싸다.
- **self-consistent 재적합**: 처음엔 무작위로 흔든 배치로 계수를 맞추고, 그 계수로 돌린 MD 에서 나온 배치로 다시 맞춘다. 계수가 멈출 때까지 반복한다 — 실제 MD 가 가는 배치에서 오차를 줄이려는 것이다.
- **FPMD (BOMD)**: 매 MD 걸음마다 DFT 로 전자 바닥상태를 풀어 힘을 얻는 MD. 이 논문의 '기준' 이다.
- **Bussi 열욕 (stochastic velocity rescaling)**: 운동에너지를 정준 분포에 맞게 무작위로 재조정하는 온도 조절. 같은 초기 조건이라도 난수에 따라 궤적이 갈린다 — 저자가 `Fig. 9` 의 흔들림을 이 탓으로 돌린다.
- **Nernst–Einstein · Haven 비**: σ = n (Ze)² D_tr / (k_B T H). H = D_tr / D_σ 는 이온끼리 상관된 움직임의 척도다. H = 1 이면 상관을 무시한다.
- **1/T 등간격 온도**: 아레니우스 그림의 가로축 (1/T) 에서 점이 고르게 놓이도록 500 / 600 / 750 / 1000 K 를 골랐다.
- **SSSP**: Materials Cloud 의 검증된 pseudopotential 모음 · 원소마다 권장 컷오프를 같이 준다 (Efficiency 판 = 싼 쪽).
- **cold smearing (Marzari–Vanderbilt)**: 금속 · 좁은 틈 계의 SCF 수렴을 돕는 점유 번짐. 띠틈을 읽을 때는 점유 방식을 같이 밝혀야 한다 (우리 규율: fixed-occupations nscf).
- **SIRIUS 비선형 CG**: 보통의 밀도 혼합 대신 에너지를 직접 최소화하는 SCF 풀이 — 안 모이는 계의 대안.
- **StructureMatcher · CMPZ**: 두 결정 구조가 같은지 격자 · 자리 대응으로 비교하는 pymatgen 도구와, 구조 비교 알고리즘 (Hundt · Schön · Jansen 2006).
- **AiiDA provenance**: 모든 계산의 입력 · 출력 · 중간 단계를 그래프로 남기는 작업 흐름 엔진의 기록.
- **MPDS**: Materials Platform for Data Science — PAULING FILE 기반 상용 무기 결정 DB.
- **거짓 양성 · 거짓 음성 (거름에서)**: 거짓 양성 = 통과시켰는데 기준 계산에서 아닌 것 · 거짓 음성 = 떨어뜨렸는데 사실은 맞는 것. 깔때기는 앞단의 거짓 음성을 뒷단이 되살릴 수 없다.

---

## 16. 참고문헌 — litdb 연결

- **이미 digest 된 것**: ref 118 Kahle 2020 → `kahle2020_ht_aimd_screening` ([Kahle20]) · ref 50 Muy 2025 → `muy2025_li7ps6_dopant_engineering_conductivity` · ref 156 He 2018 → `he2018_statistical_variances_diffusional_aimd` · ref 87 Marcolongo 2017 → `marcolongo_ionic_correlations_failure_nernst_einstein` · ref 111 Sendek 2017 → `sendek2017_ml_screening_12k_conductors` · ref 105 Focassio 2024 → `focassio2024_umlip_surfaces_assessment`.
- **후보 (litdb 에 없음 · 최대 5)**:
  1. ref 120 — Kahle, Marcolongo, Marzari, *Phys. Rev. Mater.*, 2, 065405 (2018) · pinball 모형 원전 (대리모형이 무엇을 버리는지).
  2. ref 84 — Materzanini, Kahle, Marcolongo, Marzari, *Phys. Rev. Mater.*, 5, 035408 (2021) · LGPO 확산 (이 논문의 '100–200 ps 로는 부족' 논증의 출처).
  3. ref 293 — Feng et al., *Phys. Chem. Chem. Phys.*, 26, 25881 (2024) · Li₇NbO₆ 실측 (이 논문의 유일한 실험 대조).
  4. ref 104 — Yu, Giantomassi, Materzanini, Rignanese, arXiv 2403.05729 (2024) · uMLIP 평가 (이 논문이 uMLIP 를 배제한 근거 둘 중 하나).
  5. refs 107 · 108 — Li, Jun, Deng, Ceder, arXiv 2511.20964 (2025) · Lian et al., arXiv 2507.02334 (2025) · uMLIP 로 하는 HT 스크리닝 (우리 UMA 경로의 직접 비교 대상 · 제목은 확인 안 함).
