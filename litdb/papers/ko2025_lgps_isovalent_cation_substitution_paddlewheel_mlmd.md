# Li-ion transport kinetics of Li₁₀GeP₂S₁₂ solid electrolyte and its response to isovalent cation substitutions: density functional theory and machine-learning-assisted molecular dynamics study — Ko *et al.* (*J. Alloys Compd.* 2025)

> slug `ko2025_lgps_isovalent_cation_substitution_paddlewheel_mlmd` · DOI `10.1016/j.jallcom.2025.180614` · type `mixed (DFT + MLIP-MD)` · PDF `litdb/inbox/paper2_main.pdf` (저자 원고 · Univ. Birmingham 저장소본 · 표지 + 42 쪽) + `litdb/inbox/paper2_SI.pdf` (SI 23 쪽) · digested 2026-12-18 · status ✅
> elements: Li, Ge, P, S, C, Co, Pb, Ti, Sb, Bi, Mn, Nb, Si, Sn, O, V, Cr, Zr, As, Mo, Ta
> methods: DFT, MLIP, MD, PDOS, ESW
>
> 🎤 **관련 발표**: 해당 없음 — 대기열이 있는 발표 카드는 `talks/lee2026_skku_mlip_materials_design.md` 하나뿐이고 그 대기열에 이 논문은 없다.
>
> 🏷 인용 태그 **`[Ko25LGPS]`** (⚠ `[Ko25MIL]` = `papers/ko2025_metal_interlayer_anode_less_li_plating_stripping_mechanism.md` 는 **다른 논문**이다)
>
> 📌 **경위**: 1저자 (사용자) 가 2026-12-18 듀엣 세션에 직접 올린 둘째 편 (후보 표 N-166). 우주 읽기 목록 · S8 표에는 없다. 사용자 요청은 *"dft, dem 잘 분류해서 써줭"* — 이 논문은 **DFT · MLIP-MD 벌크 이온 수송** 논문이라 **SE 축 (INDEX.md · comparison_vs_ours.md) 에만** 싣고 DEM 표에는 싣지 않는다.
> ⚠ **판**: 손에 있는 본문은 **저자 원고 (accepted manuscript)** 다. 출판본과 쪽 · 그림 배치가 다를 수 있다 — 이 카드의 쪽 번호는 **PDF 쪽** (원고 쪽 = PDF 쪽 − 1) 이다.

---

## 1. 한 줄 요약

LGPS 50 원자 셀의 **Ge 자리에 C · Co · Pb · Ti (4가)**, **P 자리에 Sb · Bi · Mn · Nb (5가)** 를 반만 바꿔 넣고 (Li₁₀Ge₀.₅M₀.₅P₂S₁₂ · Li₁₀GeP₁.₅M₀.₅S₁₂), **M3GNet 보편 MLIP 로 900 원자 · 300–500 K · 20 ps MD** 를 돌려 **"Ge 자리 치환은 사면체 회전 (paddle-wheel) 과 3 중 협동 hop 을 늘려 Li 확산을 돕고, P 자리 치환은 그렇지 않다"** 고 주장하는 편이다 (+ PDOS 로 M–S 결합 세기, 0 K 분해 전위창 · ΔE_hull).

**그러나 SI 표를 직접 대조하면 헤드라인 숫자 몇 개가 흔들린다.**
- 초록의 **"+43.5 %"** 는 SI 표로 계산하면 **C 를 400 K 에서** 본 값이다 (Pb 는 최대 +27 % · 300 K 에서 C +27 % · Pb +15 %) — [카드 산술] · §10-1.
- 생산 MD 의 Ea **0.085–0.098 eV** 는 같은 MLIP 로 단위 셀 고온 검증한 **0.235 eV (DFT-MD 0.21 eV)** 의 절반 아래이고, Nernst–Einstein 으로 바꾸면 300 K σ 가 **실험 12 mS/cm 의 약 130 배**다 — [카드 산술] · §10-2. **절대 수송값은 검증 구간 밖**이다.
- Fig. 3 의 순서를 본문은 *"C > Co > Pb > Ti"* 로 적었지만 SI 표 (MSD · ⟨θ⟩) 는 **Co 가 순수보다 아래, Pb 가 위**다 — §10-4.

---

## 고른 의도 대조

이 편은 S8 표 · 읽기 목록에서 고른 편이 아니라 사용자가 직접 올린 편이다. 의도 문장은 사용자의 요청 하나뿐이다.

| 의도 문장 (사용자 12-18) | 판정 | 원문 위치 · 값 · 조건 |
|---|---|---|
| *"dft, dem 잘 분류해서 써줭"* — DFT 쪽인지 DEM 쪽인지 나눠 적기 | **채움** | DFT (VASP PBEsol 550 eV · PDF p.30–31) + MLIP-MD (M3GNet · 900 원자 · 300–500 K · 20 ps · PDF p.32–33) 뿐이다. **DEM · 입자 · 압축 · 기계 물성 내용은 없다** (탄성 상수 · 기공률 · 압력 0 건). ⇒ SE 축 (INDEX.md · comparison_vs_ours.md 축 A) 에만 싣고 DEM 표 · `comparison_vs_ours_DEM.md` 에는 싣지 않았다 |
| (암묵) 이온 수송 축에 쓸 값 | **일부** | Ea · D · MSD · ⟨θ⟩ · hop 수는 SI Table S1–S2 (SI p.14–15) 에 다 있다. 다만 절대값은 검증 구간 밖 (§10-2) 이라 **같은 계산 안의 상대 비교로만** 쓸 수 있다 |

2 차 인용 대조: 이 논문을 인용하는 기존 카드는 없다 (`grep -rl "180614\|Ko25LGPS" papers/` = 0).

---

## 2. 메타

| 저자 | 저널/년 | DOI | 조성 | 연구유형 |
|---|---|---|---|---|
| Hyeok Jin Ko†, Min Ha Cho†, Hong-Kyu Kim, David O. Scanlon, Hee Jung Park, Yong-Seok Choi* († 공동 1저자 · * 교신) | *J. Alloys Compd.* **1027**, 180614 (2025) | 10.1016/j.jallcom.2025.180614 | Li₁₀GeP₂S₁₂ · Ge 자리 Li₁₀Ge₀.₅M₀.₅P₂S₁₂ (M = C, Co, Pb, Ti; SI 에 Si, Sn) · P 자리 Li₁₀GeP₁.₅M₀.₅S₁₂ (M = Sb, Bi, Mn, Nb) · S 자리 Li₁₀GeP₂S₁₁.₅O₀.₅ (SI 검증용) | DFT + MLIP-MD (계산만, 실험 없음) |

- 소속 (원고 p.1): 단국대 재료공학과 · 단국대 수소연구센터 · KIST 첨단분석·데이터센터 · University of Birmingham (Scanlon). 손에 있는 PDF 는 Birmingham 저장소의 저자 원고 (Peer reviewed version · CC BY-NC-ND) 다.
- 그림: 본문 Fig. 1–7 · SI Fig. S1–S12 · Table S1–S2 · SI 식 (1)–(12).

---

## 3. 핵심 물성 (수치)

모든 값은 원문 (본문 · SI 표) 값이다. **절대값은 MLIP 검증 구간 밖** (§10-2) 이므로 같은 계산 안 상대 비교로만 읽는다.

### 3-1. Ge 자리 (SI Table S1 · SI p.14 · 300–500 K · 900 원자)

| 계 | 확산 공간 부피 V (Å³) | ln D (cm²/s) 300 / 350 / 400 / 450 / 500 K | Ea (eV, 표) | hop 수 n · 3 중 비율 | MSD 20 ps (Å²) | ⟨θ⟩ 20 ps (°) |
|---|---|---|---|---|---|---|
| 순수 | 908.17 | −11.295 / −10.821 / −10.476 / −10.185 / −9.8418 | 0.0965 | 530 · 11.13 % | 25.316 | 27.923 |
| C | 896.03 | −11.056 / −10.538 / −10.114 / −9.8778 / −9.6034 | 0.0926 | 604 · 17.05 % | 30.518 | 40.052 |
| Pb | 922.15 | −11.155 / −10.702 / −10.238 / −9.9569 / −9.7228 | 0.0937 | 549 · 16.76 % | 29.907 | 31.681 |
| Ti | 909.83 | −11.339 / −10.953 / −10.483 / −10.197 / −9.9298 | **0.0948** | 547 · 11.52 % | 24.414 | 23.322 |
| Co | **896.03** (본문 900.44) | −11.373 / −10.887 / −10.538 / −10.243 / −9.8935 | **0.0961** | 466 · 10.94 % | 22.473 | 23.989 |

- **본문 (PDF p.14) 의 Ea**: C 0.0926 · Pb 0.0937 · **Co 0.0948 · Ti 0.0961** · 순수 0.0965 eV — Fig. 2b 범례도 본문과 같다. **SI Table S1 은 Co · Ti 를 서로 바꿔 적었다** (둘 다 적는다 · §10-5).
- **Co 확산 공간 부피**: 본문 900.44 Å³ · SI 표 896.03 Å³ (= C 의 값 복사로 보인다 · [미확인]).
- ⟨θ⟩ 5 / 10 / 15 / 20 ps: 순수 16.529 / 21.901 / 24.819 / 27.923 · C 24.049 / 28.556 / 34.578 / 40.052 · Pb 19.053 / 23.27 / 28.518 / 31.681 · Ti 16.306 / 19.088 / 21.559 / 23.322 · Co 18.306 / 19.625 / 22.236 / 23.989.
- MSD 5 / 10 / 15 / 20 ps (Å²): 순수 7.1941 / 13.350 / 19.179 / 25.316 · C 9.0472 / 16.442 / 23.766 / 30.518 · Pb 8.7023 / 16.275 / 23.302 / 29.907 · Ti 7.1552 / 13.048 / 19.285 / 24.414 · Co 6.7734 / 12.087 / 17.16 / 22.473. **MSD · ⟨θ⟩ 표의 온도는 적혀 있지 않다** (§10-6).

### 3-2. P 자리 (SI Table S2 · SI p.15)

| 계 | V (Å³) | ln D 300 / 350 / 400 / 450 / 500 K | Ea (eV) | n · 3 중 | ⟨θ⟩ 20 ps (°) | MSD 20 ps (Å²) |
|---|---|---|---|---|---|---|
| Sb | 922.44 | −11.227 / −10.857 / −10.59 / −10.24 / −9.9636 | 0.0854 | 492 · 11.38 % | 18.32 | 23.424 |
| Nb | 916.36 | −11.196 / −10.862 / −10.52 / −10.215 / −9.8998 | 0.0896 | 504 · 11.51 % | 19.49 | 24.181 |
| Mn | 904.65 | −11.491 / −11.063 / −10.726 / −10.352 / −10.107 | 0.0921 | 457 · 11.16 % | 19.834 | 19.84 |
| Bi | 926.83 | −11.408 / −10.946 / −10.588 / −10.301 / −9.9244 | 0.0982 | 421 · **12.11 %** | 21.453 | 21.185 |

### 3-3. 안정성 · 전자구조 (본문)

| 물성 | 값 | 조건 · 위치 |
|---|---|---|
| 분해 전위창 (0 K, Li 대비) | 순수 **1.73–2.17 V** (본문: ref 48 과 일치) · C · Pb · Co · Mn · Nb 순수와 같음 · Bi · Sb · Ti 좁음 · **Ti 1.97–2.16 V** 가장 좁음 (LiTiS₂ 생성) | PDF p.27 · Fig. 7a |
| 분해 전위창 (유한 T) | 300 K: 순수 1.78–2.22 V · Ti 2.02–2.22 · Sn 1.86–2.11 V [판독, 그림 인쇄 라벨] · 800 K: 순수 1.86–2.30 · Ti 2.10–2.30 · Sn 1.99–2.17 V [판독] | SI Fig. S11b–c · Bartel SISSO ΔG(T) |
| ΔE_hull (eV/atom) | Mn **0.103** · Bi 0.063 · Co 0.063 · C 0.057 · Pb 0.045 · Nb 0.037 · Sb 0.034 · Ti 0.025 · 순수 0.022 · (합성된 Sn 치환 0.025) | PDF p.28 · Fig. 7b — 본문은 *"모두 0.1 eV/atom 아래"* (Mn 과 모순 · §10-7) |
| 분해 부피 변화 | LGPS → Li₄GeS₄ + 2 Li₃PS₄ **+2 %** · C 2.9 · Pb 1.2 · Ti 0.1 · Si 2.6 · Sn 2.4 · Mn 1.2 · O 1.5 % | SI p.19 식 (1)–(12) · Fig. S12 |
| PDOS M–S 결합 | C: 띠틈 안 도펀트 준위 없음 · Pb ΔE ≈ 4 eV · Ti ≈ 3 eV · V ≈ 1 eV [판독, Fig. S8 의 화살표 간격] | SI Fig. S6–S10 |
| 검증 (단위 셀 · 고온) | M3GNet Ea **0.235 eV** · D_RT 0.68 × 10⁻⁷ cm²/s 대 DFT-MD (ref Mo 2012) 0.21 eV · 1.43 × 10⁻⁷ | SI Fig. S3 · 약 600–1500 K |
| 검증 (치환 → 실험 σ) | Ea 순수 0.096 · Si 0.108 · Sn 0.096 · O 0.097 eV · D [판독] 순수 ≈ 12.4 · Sn ≈ 9.1 · O ≈ 8.4 · Si ≈ 7.8 × 10⁻⁶ cm²/s 대 문헌 σ [판독] ≈ 12 · 7 · 2.7 · 2.2 mS/cm | SI Fig. S4 · 4 점에 "선형 관계" 주장 |
| 이온 반경 (4 배위 Shannon, Å) | Ge⁴⁺ 0.39 · P⁵⁺ 0.17 · C 0.15 · Co 0.4 · Pb 0.65 · Ti 0.42 · Sb 0.6 · Bi 0.76 · Mn 0.33 · Nb 0.48 | SI Fig. S1 |

---

## 4. DFT/계산 방법 ★

- **code**: VASP (PAW) · **functional PBEsol** · vdW 보정 언급 없음 · ecut **550 eV** (0.01 eV/atom 수렴) · k 점은 0.001 eV/atom 수렴으로 정함 (격자 미기재) · 힘 0.01 eV/Å (PDF p.30–31).
- **구조**: Materials Project 의 LGPS (P4₂mc · 50 원자) 에서 시작 · Ge2 자리 하나를 M⁴⁺ 로, 또는 P2 자리 하나를 M⁵⁺ 로 (Fig. 1 의 셀 식은 2 f.u. = Li₂₀GeMP₄S₂₄ · Li₂₀Ge₂P₃MS₂₄). **Li 부분 점유 처리 (어느 배열을 골랐는지 · 몇 개를 봤는지) 는 적혀 있지 않다** [미확인].
- **MLIP-MD**: **M3GNet 보편 퍼텐셜** (Chen & Ong 2022 · 미세조정 없음) · 300 K NVT 3 ps 로 평형 + 격자 이완 → 300 / 350 / 400 / 450 / 500 K **Berendsen NVT** · Verlet · **1 fs · 20 ps** · [3×3×2] 초셀 (본문 "~1000 원자" · 50 × 18 = 900 · Fig. 2a 캡션 "1,800 원자" · §10-3) · 시드 · 반복 수 언급 없음 (단일 궤적으로 읽힌다 [미확인]).
- **D**: kinisi (Bayesian MSD 회귀) · Ea 는 5 점 아레니우스.
- **무질서 처리**: 단일 배열 (명시 없음).
- **특이사항**: 200 원자 아래 DFT-MD 는 c 축 1 차원 확산만 보이고 큰 셀에서야 ab 면 확산이 보인다는 것을 큰 MLIP 셀의 근거로 든다 (PDF p.13).

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| `Fig. 1` | Ge 자리 · P 자리 치환 단위 셀 (2 f.u.) | 치환 자리 그림 양식 |
| `Fig. 2` | (a) 큰 셀 · (b) 아레니우스 (Ge 자리) · (c–d) P 자리 · (d) 축 "log D" 는 실제로 **ln D** (값 −11 → 자연로그) | ⚠ 축 라벨 |
| `Fig. 3` | Li MSD (a,d) · 사면체 ⟨θ⟩ (b,e) · 확산 공간 부피 (c,f) | 본문 순서 서술과 그림이 다름 (§10-4) — 그림 · 표가 맞다 |
| `Fig. 4` | 협동 hop (단일 · 2 중 · 3 중) 빈도 — 캡션 (c),(f) 라 했지만 패널은 c,d | hop 세는 규칙 (1.0 ps · 2.5 Å · 4 Å) 은 우리 분석 도구에 없는 꼴 |
| `Fig. 5` | van Hove 자기 상관 G(r,t) — Co · Ti 는 ≈ 1 Å · ≈ 4 Å 로 갈라진 봉우리, Pb · C 는 ≈ 5 Å 까지 넓은 띠 [판독] | 협동 hop 시각화 양식 |
| `Fig. 6` | σ (색 축 "log D" = ln) · ⟨θ⟩ · 결합 길이 상관 — 표에 없는 도펀트 (V · Zr · Cr · Sn · Si · As · Mo · Ta) 도 점으로 있음 | 표에 없는 점은 값 출처 [미확인] |
| `Fig. 7` | (a) 분해 전위창 · (b) ΔE_hull · (c) 합성 가능성 ("Syntesis" 오타) | — |
| `Fig. S3` | M3GNet 대 DFT-MD 검증 (단위 셀 · 고온) | ⭐ §10-2 의 핵심 |
| `Fig. S4` | Si · Sn · O 치환으로 D ↔ 실험 σ "선형" 검증 | 4 점 · 비례 아님 (§10-8) |
| `Fig. S5` | M–S 분자궤도 그림 — 라벨이 ΔE_{M–O} (오기) | — |
| `Fig. S6–S10` | PDOS (Nb 식을 Ge 자리로 오기 · §10-9) | — |
| `Fig. S11` | ΔE_hull(T) · 300 / 800 K 전위창 · 범례 "Doped on Ge site" 가 두 번 | — |
| `Fig. S12` | 분해 생성물 부피 비 | — |
| `Table S1–S2` | §3-1 · §3-2 의 원표 | 정본 값 |

**직접 크게 본 그림**: Fig. 1–7 · S3 · S4 · S5 · S8 · S11 · Table S1–S2 (텍스트 대조 포함). **모음 그림 섬네일로만 본 것**: S1 · S2 · S6 · S7 · S9 · S10 · S12 · 식 · 본문 크롭.

## 6. Post-processing ★

- **MSD → D**: kinisi (Bayesian) · **각변위 θ**: 중심 양이온 → 꼭짓점 S 벡터의 회전각, 0.5 ps 마다 평균 (900 원자에서 432 개 θ) · **hop 세기**: 1.0 ps 간격으로 2.5 Å 넘게 움직이면 hop, 4 Å 안에서 동시면 2 중 · 3 중 · **van Hove**: 식 (1) 은 i≠j (distinct) 로 적었지만 해석은 자기 상관 (§10-10) · **PDOS**: sumo · **분해 전위창 · ΔE_hull**: pymatgen 상도 + Bartel SISSO ΔG(T) · 시각화 GROMACS 언급.

## 7. 우리 DFT 대비 (comp1 / modelc) → `litdb/our_dft_baseline.md`

| 항목 | [Ko25LGPS] | 우리 | 차이 · 판정 |
|---|---|---|---|
| 계 | Li₁₀GeP₂S₁₂ (P4₂mc) 치환 | argyrodite Li₆PS₅Cl / modelc (F-43m) | **다른 구조족** — 값 1:1 대응 금지 |
| 힘 모델 | M3GNet (보편 · 미세조정 없음) · Berendsen · 20 ps | UMA-s-1p1 · Langevin · 200 ps · MSD 창 2–50 ps 고정 · 600/800/1000 K | 모델 · 열욕 · 길이 · 창 · 온도가 다 다르다 |
| Ea · D | 0.085–0.098 eV (300–500 K) | 우리 값은 `our_dft_baseline.md` · 정본 원장 위치만 (상대 차이 정책) | **비교하지 않는다.** 그들 값은 자기 검증 (0.235 eV) 과도 안 맞는다 |
| 오차 | 단일 궤적 · 오차막대 없음 | 결정계 600 K 3 시드 (`our_dft_baseline.md`) | 우리 규율 (멀티시드 판정) 이 더 엄격하다 |
| 분해 전위창 | 0 K 순수 LGPS 1.73–2.17 V | 우리 ESW 는 `our_dft_baseline.md` ESW 절 | 계가 달라 수치 비교 아님 · 둘 다 pymatgen 상도 계열 잣대 |

## 8. 적용 인사이트

- ① **"Ge 자리 = 사면체 회전을 풀어 주는 자리"** 라는 그림은 우리 도핑 서술에 *가설* 로만 빌릴 수 있다 — 그들 자신의 표에서 θ 와 D 가 같은 방향으로 안 가는 경우가 있다 (P 자리 Sb · Nb: θ 는 내려가고 300 K D 는 올라감).
- ② hop 세는 규칙 (1.0 ps · 2.5 Å · 4 Å) 과 van Hove 그림은 우리 MD 분석에 붙일 수 있는 **후처리 양식**이다 (값이 아니라 꼴).
- ③ **보편 MLIP 를 미세조정 없이 쓸 때 고온 단위 셀 검증과 생산 런 Ea 가 2 배 넘게 어긋날 수 있다**는 사례 — 우리 UMA 검증 서술의 반례 · 경고로 쓸 만하다 (원인은 [미확인] · `papers/wang2026_umlff_review_softening_forgetting_longrange.md` 의 '연화' 맥락).

## 9. 인용 가능 문장

- "In a universal-MLIP (M3GNet) MD study of isovalently substituted LGPS, Ge-site substitution was reported to enhance tetrahedral rotation and cooperative Li hopping, whereas P-site substitution was not [Ko25LGPS]." — 주장 소개로만. 숫자 (43.5 % · Ea) 를 붙이지 않는다.

## 10. 주의 / 한계 · 비판 ★

1. **"43.5 %" 의 정체** — 초록 (PDF p.2) 은 Pb 치환에 43.5 % 를 붙이고, 본문 (PDF p.14) 은 Nernst–Einstein (Haven 1) 으로 σ 가 그만큼 오른다고 쓴다. SI Table S1 의 ln D 로 순수 대비 증가율을 내면 [카드 산술]: C +27.0 / +32.7 / **+43.6** / +36.0 / +26.9 % · Pb +15.0 / +12.6 / +26.9 / +25.6 / +12.6 % (300 / 350 / 400 / 450 / 500 K). ⇒ 43.5 % 는 **C 의 400 K 값**이고, 상온도 Pb 도 아니다.
2. **절대 수송값이 검증 구간 밖** — 같은 M3GNet 이 단위 셀 고온에서 Ea 0.235 eV (DFT-MD 0.21 eV) 를 냈는데 생산 런은 0.085–0.098 eV 다. 순수 LGPS D₃₀₀ = 1.24 × 10⁻⁵ cm²/s (= e^−11.295) 를 Nernst–Einstein (Haven 1 · a 8.72 Å · c 12.63 Å 가정 · Li 20 개/셀) 으로 바꾸면 σ₃₀₀ ≈ 1.6 S/cm ≈ **실험 12 mS/cm (ref 10 Kamaya) 의 약 130 배** [카드 산술]. 실험 LGPS Ea ≈ 0.25 eV (Kamaya) 와도 멀다. 홉 수 검산: Γ = ν₀ exp(−0.0965 eV / kT) (ν₀ 10¹³ s⁻¹ **가정** · 300 K) ≈ 2.4 × 10¹¹ s⁻¹ → 평균 대기 ≈ 4 ps — 20 ps 창 안에 hop 이 여러 번 들어가므로 "느리다" 서술과는 모순 없음. **저자는 이 2 배 차이를 논하지 않는다.**
3. **원자 수 셋** — Fig. 2a 캡션 1,800 원자 · Methods "~1000 원자" · θ 절 900 원자 ([3×3×2] × 50 = 900).
4. **Fig. 3 본문 서술 ↔ 표** — 본문 (PDF p.15–16) 은 MSD 를 *C > Co > Pb > Ti* 로, C · Co 가 순수보다 위라고 쓴다. SI Table S1 (20 ps): MSD C 30.5 > Pb 29.9 > 순수 25.3 > Ti 24.4 > **Co 22.5** · ⟨θ⟩ C 40.1 > Pb 31.7 > 순수 27.9 > Co 24.0 > Ti 23.3. ⇒ **Co 는 순수 아래, Pb 는 위**. 그림은 표와 같다. 또 Fig. 3 캡션은 "MSD of Li" 인데 본문은 사면체 MSD 로 읽는다.
5. **Co · Ti Ea 뒤바뀜** — 본문 · Fig. 2b: Co 0.0948 · Ti 0.0961 / SI Table S1: Ti 0.0948 · Co 0.0961.
6. **표의 D 로 표의 Ea 가 재현되지 않는다** — 표의 ln D 5 점 직선 맞춤 [카드 산술]: 순수 0.0915 · C 0.0932 · Pb 0.0941 · Ti 0.0925 · Co 0.0931 · Sb 0.0806 · Nb 0.0829 · Mn 0.0898 · Bi 0.0930 eV. 이 맞춤에서는 **순수가 Ge 자리 넷보다 낮다** ⇒ *"Ge 자리 치환이 모두 Ea 를 낮춘다"* 는 표의 D 로는 받쳐지지 않는다 (차이 ≈ 0.005 eV · kinisi 가중 회귀 탓일 수 있다 [미확인]). MSD(20 ps)/6t 로 낸 D (순수 2.11 × 10⁻⁵) 가 350 K D (2.00 × 10⁻⁵) 와 가까워 MSD · θ 표는 **350 K 로 보인다** [카드 산술 · 온도 미기재 → 미확인].
7. **ΔE_hull** — *"모두 0.1 eV/atom 아래"* 라 했지만 Mn 0.103. *"Li–Ge–P–S 계에서 실험으로 본 상은 0.5 eV/atom 아래"* 라는 문턱도 일반적인 값 (수십 meV/atom) 보다 훨씬 크다.
8. **P 자리 결론** — 결론은 *"P 자리 치환은 Li 확산을 낮춘다 · Ea 에 큰 변화 없다"* 인데, 표에서 Sb · Nb 는 300 K D 가 순수보다 +7 · +10 % 높고 (θ 는 낮다 → θ–D 역상관), Ea 는 Bi 빼고 전부 순수보다 낮다. Bi 는 3 중 hop 비율이 가장 높은데 (12.11 %) D 는 가장 낮다 — *"3 중 비율이 D 를 따른다"* 와 어긋난다. 본문은 Ti · Sb · Nb 의 상온 σ 가 *"순수와 비슷하거나 높다"* 고 했지만 Ti 는 −4 % [카드 산술].
9. **Fig. S4 '선형'** — 4 점이고, σ 는 순수 대비 5.5 배 내려가는데 D 는 1.6 배 [판독 · 카드 산술] — 비례가 아니다. SI Fig. S6c 는 Nb 식을 Ge 자리 (Li₁₀Ge₀.₅Nb₀.₅P₂S₁₂) 로 적었다. SI 의 *"높은 hull 에너지 → 뛰어난 열 안정성"* 문장은 방향이 거꾸로다.
10. **식 · 표기** — van Hove 식 (1) 은 i≠j (distinct 부분) 로 적고 자기 상관으로 해석 · Fig. S5 라벨 ΔE_{M–O} (실제 M–S) · Fig. S11 범례 중복 · Fig. 7c "Syntesis" · Methods 에 Sn 두 번 · 참고문헌 중복 6 쌍 ([14]=[30] Ong 2013 · [28]=[31] Mo 2012 · [20]=[36] Fang & Jena · [12]=[41] Kato 2020 · [18]=[58] Wang 2022 · [23]=[61] Choi 2024).
11. **단일 배열 · 단일 궤적 · 20 ps** — Li 무질서 배열 · 시드 반복이 없어 도펀트 간 몇 % 차이가 통계 잡음 안일 수 있다 (`papers/he2018_statistical_variances_diffusional_aimd.md` 맥락). 저자는 오차막대를 내지 않았다.

## 11. 자세한 분석 — 우리 계획에 무엇을 주나

정독 지시서 (READING_BRIEF §3) 의 이름 순서대로. 이 편은 **DFT · MLIP 벌크 수송** 논문이라 DEM 계획 이름 대부분에 줄 것이 없다 — 그대로 적는다.

| 이름 | 주는 것 / 못 주는 것 |
|---|---|
| 단계 0–7 (DEM 압축 · 계면 · 수송 사슬) | **없음.** 입자 · 압력 · 기공률 · 접촉 내용이 없다. 수송 단계에 넣을 *계수* 도 줄 수 없다 (절대값 검증 밖) |
| 후보 D0 · A′-0 · A · A′ · B · C · C′ · M0 | **없음 (흐름 밖).** 기계 물성 · 연화 · 소성 · 계면 강도가 없다 |
| 단위 시험 U0–U6 | **없음** |
| 조건 R1–R7 | **없음** |
| 랩 기준 (순수 SE 기공률 10–13 % · LPSCl 진밀도 1.64 g/cm³) | 나란히 놓을 숫자 없음 (LGPS · 계산 밀도 미보고) |
| 우리 DEM (18 배 연화 · E_eff 1.35 GPa · Heckel P_y 138 MPa) · MPM (E 1.53 · σ_y 0.30 · ν 0.49) | 견줄 자리 없음 |
| 결과 전 대조 항목 | 줄 것은 **방법 쪽 경고 하나** — 보편 MLIP 생산 런의 Ea 를 쓰기 전에 같은 모델의 검증 Ea 와 같은 계 · 같은 온도에서 맞는지 본다 (§10-2) |

## 12. 관련 카드

- `papers/ong2013_lgps_family_substitution.md` (본문 ref 14 · 30) · `papers/kamaya2011_lgps_lithium_superionic_conductor.md` (ref 10 · 실험 σ · Ea) · `papers/jung2026_scalable_ai_dual_doped_lgps.md` (LGPS 치환 스크리닝 · 같은 계)
- 같은 교신저자의 선행 연구: Choi *et al.*, *Carbon Energy* (2024) e594 (본문 ref 23 · 61 · Ge/Cl 이중 도핑 LGPS · MLIP) — litdb 카드 없음 (정독 출력 n 후보)
- `papers/zhu2016_first_principles_interface_stability_assb.md` (ref 48 · LGPS 전위창 1.71–2.14 V)
- `papers/fang2022_argyrodite_transport_beyond_paddlewheel.md` (ref 20 · 36 · paddle-wheel 논쟁)
- `papers/deklerk2018_diffusion_analysis_md_beta_li3ps4.md` (ref 33) · `papers/mccluskey2025_accurate_diffusion_coefficients_uncertainties.md` (kinisi 방법 · ref 62 는 kinisi JOSS 2024 로 다른 글)
- `papers/he2018_statistical_variances_diffusional_aimd.md` (MD 통계) · `papers/wang2026_umlff_review_softening_forgetting_longrange.md` (보편 MLIP 연화 — §10-2 원인 후보 [미확인]) · `papers/zhou2026_high_entropy_lgps_multicationic.md`

정독 출력: `_curation/reading/batch_205.tsv` · `batch_205_findings.md`.

## 13. 남은 [미확인]

- Li 부분 점유 배열을 어떻게 골랐는지 · 시드 수 · k 격자 · 출판본과 원고의 차이.
- MSD · ⟨θ⟩ 표의 온도 (350 K 로 보임 · 카드 산술).
- Co 확산 공간 부피 (본문 900.44 · 표 896.03) 중 어느 쪽이 맞는지 · Co/Ti Ea 중 어느 쪽이 맞는지 (본문 · 그림 쪽이 일관).
- Fig. 6 의 표 밖 도펀트 (V · Zr · Cr · Sn · Si · As · Mo · Ta) 값의 출처.
- 생산 런 Ea 가 검증의 절반 아래로 떨어진 이유 (MLIP 연화 · 크기 · 온도 구간 · 열욕).
