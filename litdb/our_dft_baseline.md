# 🎯 우리 DFT 기준값 (comp1 / modelc) — 모든 문헌 비교의 기준점

> 출처: Excel "DFT 관련" 시트 [본 연구] 0-1 / 0-2 + 세션 결과. 문헌 digest의 §7은 항상 이 표와 대조.
>
> ⚠ **방법 라벨 주의 (2026-07-27 정정)**: 우리 Ea·D 는 **AIMD 가 아니라 MLIP-MD**(UMA-s-1p1, omat)다.
> 진짜 AIMD 논문과 대조할 땐 '둘 다 AIMD라 직접 비교' 식으로 쓰지 말 것 — 힘 계산 축이 다르다.
> gap 2.099 는 fixed-occ nscf 고유값(canonical). 2.098 은 lobster_nscf 교차검증값이라 헤드라인에 쓰지 않는다.
> 그리고 comp1/modelc Ea 는 **온도당 단일 궤적**이다 — 멀티시드 비교엔 modelc 3-seed 0.197±0.032 를 쓴다.

| 물성 | **comp1 = Li₆PS₅Cl** | **modelc = Li₅.₄PS₄.₄Cl₁.₆** | 방법 | 판정 · 할 일 (문헌과 견줌) |
|---|---|---|---|---|
| Band gap | 2.066 eV | **2.099** eV | DFT PBE · **fixed-occ nscf VBM/CBM 고유값** (DOS-threshold 금지) | 범위 안 `value.gap` |
| E_F / VBM / CBM | 3.724 / 2.128 / 4.194 eV | 3.487 / 2.445 / 4.544 eV | DFT | — (절대 준위라 문헌과 견주지 않는다 · 띠틈으로만 쓴다) |
| E_VRH (relaxed-ion) | 22.06 GPa | **27.66 GPa** | DFT elastic (C_ij) | 범위 안 `value.e_vrh` · 다름 (Cl 을 늘릴 때의 방향) — "Cl 을 늘리면 단단해진다" 고 쓰지 않는다. 같은 설정으로 낸 쌍이 생기면 다시 본다. `value.e_vrh_vs_cl` |
| B₀ | **26.23 GPa** | 21.71 GPa | EOS BM3 (V0 254.16 / 243.29 Å³·fu⁻¹) | 범위 안 `value.b0` |
| Ea (활성화에너지) | 0.253 eV | **0.224 eV** | **MLIP-MD** (UMA-s-1p1) Arrhenius · ⚠단일 궤적(오차막대 없음) | 문헌끼리 갈림 — 섞임 비율과 함께만 적는다. 계끼리의 차로만 쓴다. `value.ea_md` |
| D(600 K) | 3.09×10⁻⁶ cm²/s | **7.90×10⁻⁶ cm²/s** | **MLIP-MD** (UMA-s-1p1), MSD 2–50 ps | 범위 안 — 폭이 두 자릿수라 "맞는다" 는 뜻이 아니다. 절대값으로 쓰지 않는다. `value.d600` |
| ICOHP(Li–Cl) | −1.86 | −2.10 | LOBSTER | 근거 없음 — 값을 문헌과 견주지 않는다. 두 조성의 차만 쓴다. `value.icohp_licl` |
| 산화 onset (grand-potential) | **2.256 V** (LiS4 포함 시 2.14) | **2.256 V** (LiS4 포함 시 2.14) | get_element_profile, LiS4/SCl3/Li5PS4Cl2 제외 = GG set | 범위 안 — 어떤 상을 뺐는지 같이 적는다. `value.ox_onset` |
| **환원 한계** / 첫 환원 평탄 | **1.717 V** / ~~1.242 V~~ | **1.717 V** / ~~1.242 V~~ | grand-potential | 맞음 `value.red_limit` |

> **판정 칸 (2026-12-24)** — 문헌 값 · 조건 · digest 줄은 근거 지도 `kb/methodology/method_literature_basis.md` 의 같은 이름 줄에 있다 (여기에는 문헌 숫자를 옮기지 않는다). 방법 · 문턱의 근거도 그 지도에 있다. 칸을 고칠 때는 `db/governance/method_basis.json` 을 고치고 여기 말을 맞춘다 (`tools/litdb/basis.py check` 가 견준다).

> ✅ **2026-09-22 정정 완료 — 라벨을 바꿨다.** 종전 이 줄은 `1.242` 를 *환원 한계*, `1.717` 을 *OCV* 라 불렀다. **뒤바뀌어 있었다**: 1.242 V 에서 이 계는 아직 **Li 을 5 개 흡수**하므로(`+5Li → 5Li₂S + LiCl + P`) 안정창의 가장자리일 수 없고, **교환이 0 인 1.717 V 가 가장자리**다. ⇒ 창은 **1.717–2.256 = 0.539 V** 이고 종전 인쇄값 **1.014 V 는 쓰지 않는다.** 우리 1.717 은 `[Zhu15]`·`[Schw21]` 의 환원한계 **1.72 와 0.003 V** 차다 — 라벨만 고치면 환원 쪽은 일치한다. 값은 **취소선으로 남긴다**(이력 보존). 근거: `papers/schwietert2021_…md` §7-2·§7-3 · 원장 `HZ-esw-reduction-limit-label`(**CONDITIONAL** 로 하향) · 코드 `tools/oxidation/constrained_esw.py:esw_window_edges()`. ⚠ **산화 한 변은 아직 열려 있다** — 우리 2.256 vs 문헌 2.01 의 **0.246 V** 는 이 정정과 무관하고 원인 미확정이다(상 배제 ≈0.116 V + MP 판본). **창 절대값이 문헌과 맞는다고 쓰지 않는다.**

### ESW 상세 (LiS4 제외, 2026-06-23 gabia 재계산 — `esw_lis4excluded.json`)
> LiS4(현 MP id `mp-aaaceqmj`)·SCl3·Li5PS4Cl2 제외(Gil-González 2022 phase set). **두 조성 onset 동일 2.256 V (S²⁻-limited).**
- **comp1 onset (2.256 V)**: `Li6PS5Cl → Li3PS4 + LiCl + S + 2 Li⁺ + 2 e⁻` ← **Zuo Eq1과 정확히 일치** (원소 S, 2 e⁻)
- **modelc onset (2.256 V)**: `Li5.4PS4.4Cl1.6 → Li3PS4 + 1.6 LiCl + 0.4 S + 0.8 Li⁺ + 0.8 e⁻` (Cl-rich: 전자 적게·LiCl 많이 = Zuo Eq2 거동)
- 이후 단계: 2.385 V(P₂S₇+S), 3.326 V(SCl); modelc만 3.388 V(PCl₅).
- GG K_eff=0 anodic 2.40 V와 격차 **0.14 V**(LiS4 포함 시 0.26). 환원 한계 **1.717 V** 불변 (⛔ 2026-09-22 라벨 정정: 종전 표기 "환원/OCV 1.242/1.717" 에서 **1.717 이 환원 한계**이고 1.242 는 첫 환원 평탄이다 — 위 주석).

## 핵심 발산 (comp1 → modelc, Cl 증가 효과)
- **이온전도**: D↑(2.6×), Ea↓ — Cl-rich가 더 빠름 (disorder·vacancy)
- **기계적**: B₀↓ (26.2→21.7, Coulomb 응집 약화) ↔ E_VRH↑ (22→27.7, C44↑/disorder) — **방향 반대** (⚠ 2026-12-24: E_VRH 의 두 값은 비교 묶음이 달라 방향을 말하지 않는다 · 문헌 한 편은 조금 준다 → `value.e_vrh_vs_cl`)
- **전자구조**: gap·VBM character 거의 불변 (둘 다 VBM=S 3p)
- **산화 onset**: 동일(S²⁻-limited) — Cl는 onset이 아니라 *분해 양·산물·계면*에 작용

## 비교 시 주의 (방법 의존성)
- **band gap**: PBE는 과소평가(실험·HSE 대비 ~1 eV↓). 무질서 배열·k-mesh로 ±0.2–0.3 eV 흔들림 → 문헌과 절대 gap 직접 비교 금지, "wide-gap insulator" 수준만.
- **mechanical**: relaxed-ion vs clamped-ion, PBE vs PBEsol/D3 로 E/B/G 크게 달라짐 → functional 명시 후 비교.
- **ESW**: 0-pressure grand-potential은 S-limited라 **comp1·modelc 두 무도핑 조성 사이에서** 동일한 onset만 봄 (⛔ "조성 무관"으로 일반화 금지 — 도펀트 없는 host 도 −Li−S+Cl 4회면 2.356 V 로 점프하고 도핑 D_plain 은 1.893–2.356 V 로 벌어진다). 무질서 metastability·기계 구속·계면은 별도 축.
- 🆕 2026-09-22 — **ESW 산화 onset 은 "층①(분해 onset)" 이다.** `[Schw20]`(*Nat. Mater.* 19, 428 · `papers/schwietert2020_redox_activity_vs_electrochemical_stability.md`)이 같은 물질에 대해 보고한 **2.24 V** 는 **층②(골격 유지 탈리튬화)** 라 **다른 양**이다. **0.016 V 차를 일치로 쓰지 않는다.** 우리에게는 층② 값이 **없다** = 창의 하한만 있고 상한이 없다 (`comparison_vs_ours.md` §B①·§H).
