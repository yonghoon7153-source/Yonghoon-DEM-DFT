---
title: "agy (⚑보조) HB 회신 — 도펀트 금속의 자리의 눈금 (fc73cc0ab) — NO-GO · P0 셋 (늘어난 Li₇PS₆ 의 진동 · 부분합 A 는 상한이 아니다 · 격자 모형 B 기각) · P1 다섯 · P2 셋 · Q1–Q7"
date: 2026-12-30
updated: 2026-12-30
tags: [review, cascade, argyrodite, dopant-site, dft, uma, gauge, agy, reply, letter]
letter: HB
track: cascade
channel: agy
kind: reply
status: "수령 2026-12-30 17:00 (사용자가 붙여 넣음 · 증거 ZIP 29 파일 · SHA256SUMS 일치) · ⚑보조 (Codex 와 같은 무게로 확인됨 처리하지 않는다) · ⏳ Codex 의 회신을 기다린다 → 둘이 다 오면 대조표 하나로 · 규칙은 아직 안 고쳤다 · 계산 0 건"
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_HB_prompt_cascade_metal_site_gauge_2026_12_30.md` · 증거 `kb/reviews/agy_HB_reply_evidence_2026_12_30/` (ZIP sha256 `eccc32edb254c61b…`) · 요청 때의 우리 셈 `kb/reviews/claude_HB_repro_2026_12_30/README.md` · 우리가 다시 본 것 `kb/reviews/claude_HB_checks_2026_12_30/README.md`

> ⚑보조: agy 의 판정은 Codex 판정과 같은 무게로 '확인됨' 처리하지 않는다. 아래는 증거 ZIP 의 회신 원문 그대로다.
> 원 논문의 PDF 가 아니라 우리 저장소의 digest 를 읽었다고 밝혔다. 우리 눈금의 수 29 개를 원시 출력에서 따로 다시 내어 5 × 10⁻⁷ 안에서 같다고 했다. 고칠 규칙은 두 회신을 대조하고 사용자가 확인한 뒤에만 쓴다.

NO-GO — 현재 눈금(`Li₇PS₆` 인장 변형 Grüneisen 편향으로 부호가 뒤집힌 `shift = +0.151 eV`), `metal_site.py`의 안전/대조 게이트 버그 3건, 그리고 `W_MAX` 잔여 여유 `0.0477 eV` 상태 그대로 `Zn`·`Ge` 본 계산에 진입하는 것을 보류합니다. 아래 **3가지 선행 조치**(약 10분 GPU의 `Li₇PS₆` 무압력 확인 + 코드 수정 + 금속 진입 전 규칙 확정)를 마친 뒤 `Zn`·`Ge`를 진행하세요.

---

## 0. 감사 범위 · 기준 커밋 · 재현 및 원문 열람 고지

- **저장소 / 기준 커밋:** `yonghoon7153-source/Yonghoon-DEM-DFT` · `claude/friendly-meitner-lldvar` · `fc73cc0aba756de6e879b4c5315a4ab2e6ec2734` (`fc73cc0ab`).
- **격리·안전 준수:** `kb/reviews/`에서는 허용된 `claude_HA_reconcile_cascade_metal_site_card_2026_12_29.md`와 `claude_HB_repro_2026_12_30/`만 열람했고, DFT/MLIP 실행·잡 제출·저장소 수정은 0건입니다.
- **재현 범위 표기:** 모든 발견에 **`reproduced`**(독립 스크립트 직접 재현)와 **`read only`**(규칙·문헌 정독)를 구분 표기했습니다.
- **논문 원문 페이지 열람 고지:** 인용 문헌(`hartel2024`, `shanbhag2026`, `muy2025`, `wang2026`, `kraft2017`, `poletayev2026`, `he2023`, `banik2022`, `zhang2020`, `adeli2021`)은 저장소 **`litdb/papers/*.md` 정리본**만 확인했으며 **출판사 원문 PDF 페이지는 열람하지 않았습니다.** (`Kam 2023`, `Kraft 2018`은 `litdb/papers/`에 별도 정리본이 없었습니다.)
- **원시 출력·체크섬·재실행 일치 (`reproduced`):**
  - `SHA256SUMS` 검증: 입력 `4/4 OK`, 원시 `50/50 OK`, 재현팩 `7/7 OK`.
  - `tools/doping/metal_site.py read` 재실행 출력은 `db/properties/cascade_metal_site_gauge_reading_2026_12_30.json`과 **바이트 단위 완전 일치(`diff = 0`)**.
  - `D-2026-12-29-cascade-metal-site-dft-amend1.rules_text`는 reconcile §4와 **전문 일치**, `machine`은 `prereg`와 일치.
  - 22개 원시 `pw.x` 입출력(`x.in.gz`/`x.out.gz`)과 9개 UMA 진동수(`uma.jsonl.gz`)를 100% 바닥부터 독립 파싱·재계산해 `gauge_reading`의 **29개 스칼라 전항을 `max |Δ| = 4.72×10⁻⁷`**(6자리 반올림 오차) 이내로 재현했습니다.

---

## 1. 발견 사항 (P0–P2)

### P0 — `Zn`·`Ge` 진입 및 여백 축소 전 필수 해결

1. **[P0-1 · 눈금 보정 & 1차 Grüneisen 편향 · `reproduced`] `+0.125 / +0.151 eV` 보정의 117% / 114%는 0 K 전자 오차가 아니라 `Li₇PS₆` 인장 변형(`−1.094 GPa`)의 미보정 1차 Grüneisen 진동 연화 + UMA 연화 탓**
   - **위치:** `tools/doping/metal_site.py:565–593, 904–920, 965–985`; `db/properties/cascade_metal_site_dft_prereg_2026_12_29.json:325`; `db/properties/cascade_metal_site_gauge_reading_2026_12_30.json`.
   - **재현된 수치 (`audit_q2_gauge_and_phonons.py`, `probe_hb_recompute.py`, `probe_hb_details.py`):**
     - `0 K`에서 `X_ours = +0.2096` vs `Kam = +0.1990 eV/fu`로 `2×(Kam − ours)_0K = −0.0211 eV`(음수!)에 불과합니다. 반면 `0→823 K` 진동 몫 `2×(Kam − ours)_vib = +0.1718 eV`(`+0.1459 eV` at 723 K)가 전체 보정 `+0.1507 eV`의 **114.0%**(`+0.1248 eV`의 **116.9%**)를 차지합니다.
     - 진동수는 DFT가 아니라 **UMA(`uma-s-1p1/omat`) 진동수**이며, `Li₇PS₆`만 `Li₆PS₅Cl` 격자(`1016.62 Å³`)에 끼워 넣어 `+3.7% ~ +5.8%` 인장 변형(`P_DFT = −1.094`, `P_UMA = −1.083 GPa`) 상태인 반면 `β-Li₃PS₄`(`−0.001 GPa`)와 `Li₂S`(`−0.199 GPa`)는 무응력입니다.
     - `metal_site.py`는 전자 에너지에만 2차 탄성 보정(`−P²V/(2B) = −0.0365 eV/fu`)을 적용하고 **`F_vib(Li₇PS₆)`의 1차 Grüneisen 이동(`∂F_vib/∂ln V = −γ U_vib(T)`, `U_vib(823) = 3.042 eV/fu`)을 전혀 보정하지 않았습니다.** `γ = 0.8–1.0`이면 이 한 효과만으로 `dvib(0→823)`가 `−0.083 ~ −0.107 eV/fu` 이동해:
       - `dvib = −0.1479` → **`−0.0645 ~ −0.0411`**(Kam `−0.062`와 일치!),
       - `shift(823) = +0.1507` → **`−0.064 ~ −0.124 eV`**(사전등록 예상 부호 `−0.1…−0.4` 및 `"양수가 나오면 셈부터 의심한다"` 경고 복구!),
       - `ε*` 인위적 하향(`~−0.05 ~ −0.07 eV/fu`)과 `add_W` 과대 팽창(`~+0.10–0.12 eV`)까지 동시에 설명됩니다.
     - 게다가 823 K 자유에너지(`E_DFT + F_vib`)에서 `Li7/v0`보다 `−0.0115 eV/cell` 더 낮은 **`Li7/v1`·`v2`를 쓰면 `dvib = −0.1670 eV/fu`**(Kam 대비 `−0.1050`)로 **`DVIB_TOL = ±0.10` 정지선을 실제로 넘습니다.**
     - **금속 단계 연쇄 위험:** `metal_site.py`는 `w0`(`|P| > 2 GPa`)가 돌 때도 `V₀`에서 진동수를 재계산하지 않으므로, 54원자 도핑 셀(`U_vib ≈ 11.7 eV/cell`)은 823 K에서 `~0.43 γ (P/GPa) eV/cell`의 미보정 1차 Grüneisen 오차에 그대로 노출됩니다.
   - **최소 수정:** `Zn`·`Ge` 전에 **`Li₇PS₆` 무압력(`V₀ ≈ 973 Å³`) 셀+이온 이완 + UMA `2×2×2` 진동수 + DFT 이완 1건(약 10분 GPU)**을 실행해 `dvib`/양수 `shift` 원인을 직접 확정하고, 금속 단계에서 `|P|`가 큰 셀(`w0` 또는 `|P| > 0.5–1 GPa`)의 진동수를 이완 부피 `V₀`에서 계산하거나 Grüneisen 오차를 `W`에 편입하세요. 또한 `|shift| < 0.40`이어도 미보정 `D_T`와 보정 `D*`를 병기하세요.

2. **[P0-2 · 5절 선택 A(`arrangement_bound.py`) · `reproduced`] 선택 A는 엄밀한 열역학 상한이 아님(4중 붕괴 → 그대로 `W = 0.294` 채택 불가)**
   - **위치:** `kb/reviews/claude_HB_repro_2026_12_30/arrangement_bound.py:47–68`.
   - **재현된 4가지 반례 (`audit_q3_choice_a.py`, `audit_diagnostics_extra.py`):**
     1. **유한 셀 전역 대칭 과잉 계수(`N = 4 f.u.`, `|G| = 96`):** `F_partial = −(kT/4) ln Σ gᵢ exp(−ΔEᵢ/kT)`는 열역학 극한 `f_∞`가 아니라 4-f.u. 셀만 묶습니다. 배치 엔트로피가 `0`인 완전 질서 결정(`f_∞ = 0`)조차 전역 대칭 복사 `g₀ = 24`~`96`만으로 `−kT ln(24)/4 = −0.0563`(병합 `−0.1242`의 **45.4%**), `−kT ln(96)/4 = −0.0809 eV/fu`(**65.2%**)를 얻습니다. 전역 `|G| = 96`을 나누면 선택 A는 `−0.0432`(병합) / `−0.0608 eV/fu`(미병합)로 무너져 **`W = 0.456 / 0.421`**(축소 0!)이 됩니다. 또한 `merged()`(`:66`)가 궤도 `#1`(`+0.00196 eV, g=96`)을 `#0`(`0.000, g=24`)에 `max(24,96)=96`으로 합쳐 바닥상태 축퇴를 4배 부풀립니다.
     2. **UMA 에너지 압축 `2.4×–3.7×` (`host` 실측):** `host/v1−v0`는 UMA `+0.0197` 대 DFT `+0.0728 eV/cell`(**3.69×**), `v2−v0`는 `+0.0256` 대 `+0.0616/+0.0613`(**2.40×**)이며 `v1/v2` 순위도 역전됩니다. 실제 DFT 분리 `α = 2.0–3.0×`만 적용해도 병합 하한이 `−0.111 ~ −0.102`(`W = 0.321–0.338`)로 약해지고, `σ = 0.05–0.10 eV/cell` UMA 잡음이나 `Δ = 0.10–0.20` 미발견 바닥상태가 있으면 실제 DFT 부분합보다 더 음으로 치우쳐 부등식이 깨집니다.
     3. **동일 `F_vib` 가정 붕괴:** `host/v1 − v0` 사이 `F_vib(823)` 차이가 **`−0.4593 eV/cell` (`−0.1148 eV/fu`)**에 달해 `v1`이 총자유에너지 `G(823)`에서 `v0`보다 **`−0.412 eV/cell` (`−0.103 eV/fu`) 더 낮습니다.**
     4. **틀 왜곡·격자점 모호성:** `cells.json`의 `Cl`이 이상 `4a`에서 `0.78 Å` 치우쳐 `group()` 매칭 오차가 `1.572 Å`이고, 이완 Li의 `max(d1/d2) = 0.999`(`24g` 중간점)로 같은 궤도 내 에너지 퍼짐이 `0.0259 eV/cell`에 달합니다.
   - **최소 수정:** 미검증 UMA 단독 선택 A(`W = 0.294`)는 채택하지 마세요. 굳이 `host` 약한 끝을 보완하려면 **금속 계산 전에** `host` 저에너지 고유 최소 ~10–15개의 DFT 단일점으로 실제 DFT `α`를 보정하고 유한 셀(`N=4`) 가정을 명시해야 하며, 이 경우 현실적 값은 약 `−0.10 eV/fu`(`W ≈ 0.33–0.34`)입니다.

3. **[P0-3 · 5절 선택 B(`arrangement_scale.py`) · `reproduced`] 선택 B 및 A+B 기각 — 회귀 희석, Kam 2023 자기모순, 도펀트 국소 이완 붕괴**
   - **위치:** `kb/reviews/claude_HB_repro_2026_12_30/arrangement_scale.py:7–9`, `arrangement_scale.out`.
   - **재현된 반례 (`audit_q3_choice_b.py`, `audit_q3_choice_b_ti.py`, `verify_clean_numbers.py`):**
     - **회귀 희석(attenuation bias):** `host`는 `r = 0.65`(`R² = 0.423`, 분산 57.7% 미설명)이므로 OLS 기울기 `0.82`가 실제 에너지 척도비(RMA `σ_y/σ_x = 0.82/0.65 = 1.26`)를 과소평가합니다(`Li7`: OLS `1.28`, RMA `1.71`).
     - **Kam 2023과 자기모순:** 선택 B 구간 `f ∈ [0.6, 1.0]`에서 모형은 `Li₇PS₆ = −0.53 ~ −0.41 eV/fu`(823 K)를 예측해 Kam `−0.341`과 `0.07–0.19 eV/fu` 충돌합니다. `arrangement_scale.out`을 `f = 1.28`(`Li7` OLS이자 `host` RMA)로 외삽하면 `Li7 = −0.33`(Kam 일치)이 되지만 동시에 **`M³⁺(P−Li) = −0.04`, `Ge(P−Li) = −0.03`으로 부호가 뒤집히고** `host`도 `−0.14`(`f=1.50`에서 `−0.06`)로 축소됩니다.
     - **점전하 근사 붕괴:** 순수 3D Ewald는 `Li₇PS₆`에서 `R² = 0.016`(`max|res| = 0.678 eV/cell`), `host`에서 `R² = 0.476`에 그치며, 독립 차폐-Ewald 열역학 적분(TI)에서 도펀트 1껍질에 `±0.15 eV`의 소규모 국소 이완만 넣어도 `Zn(P−Li)`가 **`−0.232 → +0.271 eV`(전폭 `0.503 eV = ±0.25 eV`)**, `Ge`가 `0.287 eV` 흔들려 선택 B의 `±0.15 eV` 여유를 깹니다.
   - **최소 수정:** 선택 B와 A+B를 **기각**하고 `COUNT`를 유지하세요(필요 시 사전 지정된 물리 측정 **선택 C**로만 승격).

---

### P1 — `Zn`·`Ge` 실행 전 반드시 고쳐야 할 코드·기준 셀 결함

1. **[P1-1 · `reproduced`] `metal_site.py`의 `NaN` 무경고 통과 및 GPU 상한(`150 h` / `50 h`) 완전 무력화**
   - **위치:** `tools/doping/metal_site.py:728–737, 978–985, 1189–1204, 1310–1318`.
   - **재현 사례 (`Test 07`, `Test 09/09b`):** `Li7/v0['freq_THz']`에 `NaN`을 넣으면 `read_raw()`가 `stop=[]`, `add_W=0.0`, `needs_host=False`로 통과합니다(`max(0.0, −0.15 − NaN) == 0.0`). `cost.jsonl`에 `NaN` 한 줄이 들어가면 A단계 `999 h`를 써도 `CAP_ALL=150 h`·`CAP_A=50 h`가 모두 통과해 DFT를 계속 실행합니다.
   - **최소 수정:** `fvib()`, `gauge()`, `load_run()`, `capped()` 진입부에서 `math.isfinite()`를 강제하고 비유한 값 발견 시 즉시 `Refuse`/정지하세요.

2. **[P1-2 · `reproduced`] `left_site()`가 `next_step()`·`controls()`에서 완전히 누락됨 + 자리 이탈 금속이 `trivalent_order` 1등으로 서열화됨**
   - **위치:** `tools/doping/metal_site.py:1122–1132, 1346, 1372–1380, 2197–2199`.
   - **재현 사례 (`Test B3`, `Test B4`):** `Zn`이 설계 자리(`4b`)에서 `2.5 Å` 이탈해 `read_out()`이 `left=True, line=None`을 내도 `next_step()`과 `controls()`가 `left_site()`를 호출하지 않아 `controls=[]`로 B·C단계까지 자동 진행합니다. `Al`이 `2.5 Å` 이탈해도 C단계 정지 없이 `trivalent_order` 1등(`['Al', -1.5]`)에 오릅니다.
   - **최소 수정:** `controls()`와 `next_step()`의 각 금속 판정 경로에 `left_site()` 실패(`left=True`)를 `hold`/정지 사유로 연결하고, `trivalent_order`에서 `left=True` 또는 `line is None` 금속을 제외하세요.

3. **[P1-3 · `reproduced`] 미해결 허수 모드(`−4.5 THz` Γ 포함) 무경고 통과 + `soft()`가 비-Γ 저주파(`0.768 THz`) 은폐**
   - **위치:** `tools/doping/metal_site.py:575, 593, 732, 1076, 2137–2141`.
   - **재현 사례 (`Test 10`):** `vib_task`가 3회 밀기 후에도 `state='ok'`를 반환해 `−4.5 THz`(Γ)와 `−3.2 THz`(비-Γ)가 `stop=[]`로 통과하고 `+0.5 THz`로 덮어씌워집니다(`add_W: 0.1542 → 0.1601`). 또한 `soft()['lowest_THz']`가 `f[0].min()`(Γ만)을 읽어 `host/v0`에 `1.5173 THz`를 출력하지만 실제로는 비-Γ에 `1.0 THz` 미만 모드가 **8개(최저 `0.768 THz`)** 있어 `lift_eV = +0.0097 eV`가 발생했습니다.
   - **최소 수정:** 밀기 후에도 `min(freq) < −IMAG_THZ`이면 `state='imag'`(정지/보류)로 기록하고, `soft()`에 전체 `q`-점 최저값과 Γ 최저값을 함께 출력하세요.

4. **[P1-4 · `reproduced`] `controls()`는 "반대편" 게이트가 아니며 `COUNT_PAIR = −0.58 eV` 부호 역전**
   - **위치:** `tools/doping/metal_site.py:1122–1132`; `kb/reviews/claude_HA_reconcile_cascade_metal_site_card_2026_12_29.md:159`.
   - **재현 사례 (`audit_q3_margins_and_q5_controls.py`):** `D_core(Zn) = +1.25`(Li 자리), `D_core(Ge) = +0.35`(배치 전 구간 양수, 3줄!)이어도 `d = +0.32 ≥ 0.30`으로 통과합니다. 둘 다 3줄(`+0.45 / −0.45`)이나 `Zn` 음수(`−0.35 / −1.25`)도 통과합니다. 반면 비인력 조합 계수 `COUNT_PAIR(823) = −0.58 eV`는 격자 정전기 모형(`+0.13 ~ +0.23 eV`)과 부호가 반대(`~0.76 eV` 차이)라 정상 `ΔD_core = +0.75 eV`를 거짓 실패시킬 수 있습니다.
   - **최소 수정:** `Zn`·`Ge` 실행 전에 `controls()`의 실제 의미를 *"반대 부호"*로 강화할지(*예: `Zn` 중심값 `> 0`, `Ge` 중심값 `< 0` + `left_site()` 통과*) 아니면 *"방향 분리 경보"*로 문서 문구를 정정할지 확정하세요.

5. **[P1-5 · `reproduced`] `host` 기준 셀 품질 3대 경고 — `ALIKE=0.01` 고유 최소 `#2` 누락 · `Li7/v1==v2` 중복 · `4a/4d` 100% 질서 및 `ε*_hi < g/2`**
   - **위치:** `tools/doping/metal_site.py:89, 859`; `db/inputs/cascade_metal_site_2026_12_29/cells.json`; `db/raw/.../uma.jsonl.gz`.
   - **재현 증거 (`probe_hb_refs.py`, `probe_hb_details.py`):**
     - `host`는 UMA `#1` 위 `0.05 eV/cell` 안에 **23개**(0.10 안에 63개) 고유 정준 최소가 몰려 있고 UMA–DFT 상대 오차가 `0.036–0.053 eV/cell`(순위 역전 포함)인데, 에너지 전용 `ALIKE = 0.01 eV`가 **고유 최소 `#2` (`host/h602#1`, `deg=96`, `+0.00196 eV/cell`, 두 묶음 모두 발견)**를 중복으로 버렸습니다. 반대로 `Li7/v2`는 정밀 이완 중 `Li7/v1`과 동일 구조(`ΔE = 9 µeV` UMA, `20 µeV` DFT)로 합쳐져 DFT가 `Li7`에서 고유 2구조만 검사했습니다.
     - `host`는 `4a/4d` S/Cl 무질서 0%(실험 550 °C ~50/50의 이상 혼합 엔트로피 `−0.0983 eV/fu` 누락)이며, 현재 판독에서는 **823 K 상한 `ε*_hi = +0.0529`조차 `g(823)/2 = +0.05435 eV/fu` 아래**여서(`2ε* − g = −0.0029`) 사전등록 구간 전체에서 호스트가 열역학적으로 불안정합니다.
     - `W = 0.4223`에서 `W_MAX = 0.47`까지 잔여 여유가 **`0.0477 eV`**뿐이라 `Zn/Ge/Al/La` 중 하나만 `|swap_dD| > 0.1477 eV`가 나와도 전 공정이 즉시 중단됩니다.
   - **최소 수정:** `lowest()`의 중복 제거를 에너지만이 아닌 정준 구조 거리/지문 병행으로 바꾸고, `Li₇PS₆` 무압력 재계산 뒤 `host` 고유 최소 `#2` 포함 상위 5–10개 DFT 단일점 점검을 권고합니다.

---

### P2 — 부수 코드·진단 정리

1. **[P2-1 · `reproduced`] `gauge()`에 `W > W_MAX` 조기 정지 누락 (`metal_site.py:979–985, 1341`, `Test B5`):** `W_gauge = 0.75 eV`여도 `allow=['gauge']`에서 `Zn/Ge` 1,000개 태스크(~30 GPU-h)를 다 돌린 뒤에야 `judge_metal()`이 멈춥니다. `gauge()`에도 `W_REST + add_W > W_MAX` 정지를 추가하세요.
2. **[P2-2 · `reproduced`] `next_step():1346`의 `None in lines.values()` 오귀속 (`Test B6`):** 보류된 `Zn` 때문에 `Al`/`La`가 정상이면서 `"Al 과 La 가운데 판정하지 못한 것이 있다"`로 잘못 멈춥니다 → `None in (lines['Al'], lines['La'])`로 수정.
3. **[P2-3 · `reproduced`] 기타 세부 (`metal_site.py` & `arrangement_bound.py`):** `hop():498` 정밀 재이완 후 `closest <= TOUCH` 검사 누락(HB 데이터는 `2.027 Å`로 무해); `metal():1028`의 4-조합 `B` 검정에서 `gauge()` `B=None` 고정으로 `Li7`의 `±0.0145 eV` `B`-불확도 누락; `step_bad():1088` 사방정 `beta/w0` PBC 누락; `unpack():2068–2079` `cells.json`/`starts.json` 해시 미검증(`Test 14`); `arrangement_bound.py:51`의 `h`-태스크 최저 구조 이중 계수(`544` vs 고유 `448`).

---

## 2. Q1–Q7 짧은 답변

- **Q1 (값 재현):** **예, 수치 계산과 규칙 구현 자체는 정확합니다.** 22개 `pw.x` 출력과 9개 UMA 진동수, `LiCl` BM3(`5.1495 Å`, `31.76 GPa`), `k`-조밀(`+0.001 / +0.00027`), 이동 거리(`0.0073 / 0.0066 Å`), 비용(`3.89 h`)을 바닥부터 독립 재계산해 `gauge_reading` 29개 수치를 `4.72×10⁻⁷` 이내로 재현했고, `metal_site.py read`는 바이트 일치했습니다. 다만 그 **물리적 원인**이 `Li₇PS₆` 인장 변형 진동수 편향(P0-1)임이 드러났습니다.
- **Q2 (보정값 `+0.125 / +0.151 eV`의 타당성):** **아니오 — 현 상태 그대로 도핑 셀에 단일 상수로 적용하는 것은 물리적으로 타당하지 않습니다.** 보정의 **114–117%**가 전자 에너지(`−0.021 eV`)가 아니라 `−1.083 GPa` 인장 `Li₇PS₆`의 UMA 진동수 연화(`+0.172 eV`)에서 나왔으며, 압축 응력이 걸릴 수 있는 `M_P` 도핑 셀(`La_P`, `Y_P`, `In_P`)에는 같은 부호로 전이되지 않습니다. `M–S` PBE 대 r²SCAN 결합 오차(`0.1–0.3 eV/M`)도 상쇄되지 않습니다. `Li₇PS₆` 무압력 재계산으로 `shift`를 바로잡고, 미보정 `D_T`와 보정 `D*`를 함께 보고하세요.
- **Q3 (여백과 5절 A / B / A+B / C — 핵심 질문):**
  - 현 규칙(`W = 0.422`, 미판정 폭 `1.83 / 1.69 / 1.58 eV`)에서도 `Zn`, `Ge`와 극단 3가(`La`, `Al/Ga`)의 방향·대조와 3가 간 상대 서열(`W` 무관, `0.10 eV` 간격)은 의미를 가질 수 있으나, **`W_MAX = 0.47`까지 여유가 `0.0477 eV`뿐**이고 `shift` 자체가 인장 편향이라 먼저 P0-1을 풀어야 합니다(`Li₇PS₆` 무압력 교정 시 `ε*`가 `+0.05–0.07` 올라가 **`add_W` 자체가 `~0.10–0.12 eV` 자연 감소해 `W ≈ 0.30–0.32`**로 내려올 가능성이 큽니다!).
  - **선택 판정:** **B와 A+B는 기각(P0-3)**, **미검증 UMA 단독 A도 기각(P0-2)**. 가장 깨끗한 길은 (1) **`Li₇PS₆` 무압력 교정으로 `ε*`와 `W`를 정공법으로 정리**하고, (2) `COUNT`는 그대로 동결한 채 `Zn`·`Ge`를 실행하며, (3) 배치 양 끝이 갈려 3줄에 걸리는 금속에만 **사전 규정한 선택 C(정·역방향 히스테리시스 검증 포함 초이온 TI + UMA→DFT 자유에너지 섭동 재가중)**를 적용하는 것입니다. 만약 A를 꼭 쓰려면 금속 진입 전에 `host` 상위 10–15개 최소의 DFT 단일점으로 `α`를 교정해 약 `−0.10 eV/fu`(`W ≈ 0.33–0.34`) 수준으로만 제한하세요.
- **Q4 (기준 셀 품질과 최우선 재실행 대상):**
  - `Li₇PS₆`와 `host` 모두 UMA 두 묶음은 같은 정준 최소(`ΔE ≤ 0.0004 eV`)에 수렴했지만, (i) `Li₇PS₆`는 `−1.094 GPa` 인장 변형 진동수 편향 + `v1==v2` 중복, (ii) `host`는 `0.05 eV/cell` 내 23개 최소 밀집 + `ALIKE=0.01`로 `#2` 누락 + `v1`이 `G(823)`에서 `v0`보다 `−0.412 eV/cell` 낮음 + `4a/4d` 100% 질서 문제가 있습니다.
  - **1순위 최우선 재실행(약 10분 GPU):** **`Li₇PS₆` 무압력 평형 부피(`V₀ ≈ 973 Å³`) 이완 + UMA `2×2×2` 진동수 + DFT 이완 1건**.
  - **2순위:** **`host` 고유 최소 `#2`(`host/h602#1`) 포함 상위 5–10개 DFT 단일점**(+ 선택적으로 50/50 S/Cl 치환 `host` 확인).
- **Q5 (대조군 `Zn`·`Ge`와 `0.30 eV` 기준):** 문헌(`litdb/papers/*.md` 기준, 원문 PDF 미열람)에서 `Härtel 2024`는 `Li₅.₅PS₄.₅Cl₁.₅`/`Li₆PS₅Br`에서 `Zn`의 `48h` 자리를 직접 정밀화했고 `Shanbhag 2026`은 `Li₆PS₅Cl`에서 `Zn`을 `48h`에 구속 적합(`P` 미검정)했으며, `Ge`는 `Li₆.₆Ge₀.₆P₀.₄S₅I`(요오드화물) 2차 인용만 있어 방향 대조로 쓸 만하지만 Cl 호스트 직접 정밀화는 비어 있습니다. 코드의 `controls()`는 **"반대편"이 아니라 단순 `ΔD* ≥ 0.30` 검정**(둘 다 Li 유리해도 통과)이고 `left_site()`가 빠져 있어(P1-2, P1-4), **`left_site()` 필수화 + 부호 분리 조건(또는 명칭 정정)**을 `Zn`·`Ge` 실행 전에 확정해야 합니다.
- **Q6 (작업 순서 — 0 K `Zn`·`Ge` 먼저 vs 선택지 사전 동결):** **`Zn`·`Ge` 결과를 본 뒤 A·B·A+B 중 고르는 것은 사후 문턱 쇼핑으로 사전등록을 위반합니다.** 반면 **지금(금속 계산 전) 규칙과 승격 조건을 동결**한다면 — 즉 (1) P0-1(`Li₇PS₆` 무압력)과 P1-1~P1-4 코드 수정을 닫고, (2) `COUNT` 동결·`B` 기각·최종 `W`를 확정한 뒤, (3) *"3줄 중 양 끝이 다른 금속만 사전 규정한 선택 C(TI + DFT 재가중)로 승격"*하는 분기표를 미리 잠가 두고 — **0 K `Zn`·`Ge`를 먼저 계산하는 순서는 방법론적으로 완전히 정당합니다.**
- **Q7 (기타 P0/P1):** (1) `metal_site.py`의 `NaN` GPU-상한 우회(P1-1), `left_site()` 누락·이탈 금속 서열 오염(P1-2), 미해결 허수 모드 통과·비-Γ 은폐(P1-3); (2) `host/v1 − v0 = −0.459 eV/cell`에 달하는 단일 최소 조화 진동수 변동(도핑 셀의 0 K 최저 선택이 823 K 자유에너지 최저와 어긋날 수 있는 미계상 오차); (3) `W_MAX = 0.47`까지 `0.0477 eV` 잔여 여유 및 `gauge()` 조기 정지 누락(P2-1).

---

## 3. `Zn`·`Ge` 진입 전 최소 해제 체크리스트

1. **`Li₇PS₆` 무압력 검증(~10분 GPU):** `V₀ ≈ 973 Å³` 이완 + UMA `2×2×2` 진동수 + DFT 이완 1건으로 `dvib`/양수 `shift`/`ε*`를 재확인하고, 금속 단계 고압 셀(`w0` 등)의 `V₀` 진동수 정책을 결정.
2. **`metal_site.py` 안전/게이트 수정:** `NaN`/비유한 차단(P1-1), `controls()`/`next_step()`/`trivalent_order`에 `left_site()` 연동(P1-2), 미해결 허수 모드 정지 및 `soft()` 전 `q`-점 보고(P1-3), `gauge()` `W > W_MAX` 정지 및 `next_step():1346` 수정(P2-1/2), `controls()` 반대편 조건 확정(P1-4).
3. **금속 진입 전 여백·승격 규칙 동결:** B·A+B 기각, 무압력 재계산 후 확정된 `W` 및 *"양 끝 불일치 3줄 → 선택 C(정·역 TI + DFT 재가중)"* 분기표를 개정안으로 잠근 뒤 `Zn`·`Ge` 착수.
