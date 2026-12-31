---
title: "agy HE 회신 (⚑보조) — 도핑한 Li₆PS₅Cl 의 전극 쪽 반응: 다섯 답과 다섯 문장 (eb3690640) — 문장 A · C · E 조건부 · B · D NO-GO (답 2 를 결과에서 거두라) · P0 셋 · P1 여섯 · P2 둘 · Q1–Q9"
date: 2026-12-31
updated: 2026-12-31
tags: [review, cascade, argyrodite, dopant, interface, thermodynamics, agy, reply, letter]
letter: HE
track: cascade
channel: agy
kind: reply
status: "수령 2026-12-31 17:18 (사용자가 붙여 넣음 · 증거 ZIP 30 파일 · SHA256SUMS 일치) · ⚑보조 · 우리 확인 kb/reviews/claude_HE_checks_2026_12_31/ · 대조표 kb/reviews/claude_HE_reconcile_cascade_neutral_recalc_claims_2026_12_31.md · 계산 0 건"
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_HE_prompt_cascade_neutral_recalc_claims_2026_12_30.md` · 증거 `kb/reviews/agy_HE_reply_evidence_2026_12_31/` (ZIP sha256 `ee3a98f05e0666d2…`) · 우리 확인 `kb/reviews/claude_HE_checks_2026_12_31/` · 대조표 `kb/reviews/claude_HE_reconcile_cascade_neutral_recalc_claims_2026_12_31.md`

> 아래는 증거 ZIP 의 `agy_HE_reply_cascade_neutral_recalc_2026_12_31.md` 원문 그대로다. 대상은 커밋 `eb3690640` 의 결과 기록과 요청서의 문장 A–E · 물음 Q1–Q9 이다.
> 상대 검토자의 회신은 보지 않았다고 적었다. 회신의 판정은 리뷰어의 권고이고, 고칠지는 사용자가 정한다. agy 의 판정은 ⚑보조다 — Codex 의 판정과 같은 무게로 확인된 것으로 다루지 않는다.

A: conditional GO · B: NO-GO (답 2를 연구 결과에서 철회하고 방법론 주의사항으로만 강등) · C: conditional GO · D: NO-GO · E: conditional GO

---

## 0. 감사 범위 · 기준 커밋 · 재현 및 원문 열람 고지

- **저장소 / 기준 커밋:** `yonghoon7153-source/Yonghoon-DEM-DFT` · `claude/friendly-meitner-lldvar` · `eb3690640cbe9e03f5fb667e866f60e24bbbc469` (`eb3690640`).
- **격리·안전 준수:** `kb/reviews/`에서는 허용된 `kb/reviews/claude_HE_repro_2026_12_30/`만 열람했고, DFT/MLIP 실행·잡 제출·저장소 수정은 0건입니다.
- **재현 범위 표기:** 모든 발견에 **`reproduced`**(독립 스크립트 직접 재현)와 **`read only`**(규칙·문헌 정독)를 구분 표기했습니다.
- **논문 원문 페이지 열람 고지:** 저장소 `litdb/papers/*.md` 정리본(`banik2022`, `han2026`, `wang2025`, `jang2023`, `yang2025`, `xu2026`, `sundar2025`, `lai2025`, `jung2026`, `shanbhag2026` 등)과 웹 검색 초록/서지(`Xu 2022`, `Sun 2021`, `Hwang 2024`, `Yang 2026` 등 `[web/abstract-only]`)만 확인했으며 **출판사 원문 PDF 페이지는 직접 열람하지 않았습니다.**
- **공식 재실행·체크섬·독립 LP 완전 일치 (`reproduced`):**
  - `SHA256SUMS` 확인: `claude_HE_repro_2026_12_30` `5/5 OK`, `mp_snapshot_2026_09_28` `4/4 OK`, `result` 원자료 `3/3 OK`, `estimand` 봉인 지문 `6/6`(존재 파일 기준) OK.
  - `neutral_recalc.py read` 출력은 `reading.json`(`73,680 B`)과 바이트 일치, `own.py`·`metal_part.py` 출력은 `own.out`·`metal_part.out`과 문자 단위 일치, `oxides.csv`(36행)·`designs.csv`(91행)·`result_2026_12_28.json` 간 수치 불일치 0건.
  - `neutral_recalc.py`·`own.py`·`pymatgen`을 전혀 임포트하지 않고 `mp_snapshot_2026_09_28` 원시 표에서 `scipy.optimize.linprog`로 149개 산화물 관련 조성 전체를 독립 재계산한 결과, 닫힌계 5종·열린계 8전압·r²SCAN·200회 흔들기(1×/2×) 모두 `values.json`과 `max |Δ| ≤ 5.0×10⁻⁷ eV/atom`(6자리 반올림 한계) 이내로 완전 일치했습니다.

---

## 1. 발견 사항 (P0–P2)

### P0 — 문장 사용 및 거버넌스 확정 전 필수 해결

1. **[P0-1 · 문장 D · `reproduced`] 문장 D(`"15 of 36 ... in the other 21"`)는 3a/문장 B 및 §5와 정면 모순되며 앞·뒤 절 모두 물리적으로 뒤집힘**
   - **위치:** 요청서 §5 문장 D, `kb/reviews/claude_HE_repro_2026_12_30/metal_part.py:31–44`, `db/properties/cascade_neutral_roster_2026_12_28.json`.
   - **재현된 실패 사례 (`probe_he_sentences.py`, `probe_he_3a_site.py`):**
     - `"36개 중 15개"`는 검증되지 않은 구(8월) 자리 배정(`Li` 자리 26개 중 `BaO, CaO, La₂O₃, Na₂O, SrO` 5개 + `P` 자리 10개 중 10개 전부)의 산물입니다. 전부를 `Li` 자리로 세면 **`5/36`**, 전부를 `P` 자리로 세면 **`36/36`**입니다. 게다가 구 표는 같은 `q=+4`에서 `ZrO₂`는 `P`(`+95.3`)·`HfO₂`는 `Li`(`−24.6`), 같은 `q=+6`에서 `MoO₃`는 `P`(`+54.7`)·`WO₃`는 `Li`(`−57.6`)로 갈라 동족 원소를 인위적으로 승자/패자로 나눕니다.
     - **앞 절 모순:** `P` 자리 "승자" 10개 중 **7개(`Sb₂O₅ −95.4`, `V₂O₅ −18.0`, `Nb₂O₅ −10.5`, `SnO₂ −7.9`, `MoO₃ −6.3`, `Ta₂O₅ −6.1`, `GeO₂ −5.2 meV/atom`)**에서는 `Li₂S/P₂S₅`를 고정한 금속 자신의 몫(`M_own`)이 이미 Li 금속 쪽에서 산소의 몫을 압도해 `O + M_own < 0`입니다. 이 7개가 `"15개"`에 들어간 유일한 이유는 3a가 폭로한 **`+61 ~ +169 meV/atom`의 `P₂S₅ → Li₂S` 화학량론 이동**입니다.
     - **뒤 절 모순:** 반대로 `Li` 자리 "패자" 21개 중 **`CrO₃`(`O + M_own = −1.1`)를 제외한 20개 전부**에서 `O + M_own`은 양수(`+1.7 ~ +64.4`, 예: `Al₂O₃ +31.8`, `MgO +18.2`, `Y₂O₃ +61.1`, `Nd₂O₃ +64.4 meV/atom`)이며, 산소를 압도한 것은 금속의 몫이 아니라 **`−(qn/2) Li₂S` Li 결핍 화학량론 불이익(`−20.1 ~ −65.0 meV/atom`)**입니다.
   - **최소 수정:** **문장 D를 삭제**하세요. 전체 도펀트를 언급해야 한다면 자리 배정 카운트 없이 `Li` 기준(`5/36`) 대 `P` 기준(`36/36`) 의존성과, `Li₂S/P₂S₅` 고정·질량희석 보정 후의 금속 고유 기여만 별도 서술하세요.

2. **[P0-2 · 답 2 / 문장 B / 거버넌스 · `reproduced`] 답 2(`V2_site`)는 36/36 전량 동일한 `Li₂S/P₂S₅` 교과서 항등식이며, 후속 150 GPU-h DFT 결정문이 아직 `V2_site`를 근거로 인용 중**
   - **위치:** `db/properties/cascade_neutral_recalc_result_2026_12_28.json:11`, `db/governance/decisions.json:20673, 20883, 20905`, `kb/reviews/claude_HE_repro_2026_12_30/{own.py, metal_part.py}`.
   - **재현된 수치 (`probe_he_3a_site.py`):** 36개 산화물 예외 없이 `(P 자리) − (Li 자리) = +5n Li − n P = +(5n/2) Li₂S − (n/2) P₂S₅ = +4n Li₂S − n Li₃PS₄`입니다. Li 금속 기준에서 `Li₂S`·`LiCl`은 완전 비활성(`0.00 meV/atom`), `Li₃PS₄`가 유일한 반응 상(`−710.7 meV/atom`, `P₂S₅ −1117.1`)입니다. `own.py`가 빠뜨린 `Li₂S` 결핍 기준선 곡률(`dB = B_shifted − B_host`)까지 반영하면 정확 항등식 `V2 = B_shifted + (M_P − M_Li)`(잔차 `2.8×10⁻¹⁴`)에서 **`B_shifted / V2`가 양극 `0.842–1.463`(중앙값 `1.095`), Li 금속 `1.019–1.403`(중앙값 `1.070`)**으로 순수 `Li₂S/P₂S₅` 치환이 답 2의 100%+를 설명합니다. 그럼에도 `result_2026_12_28.json:11` 제목과 활성 결정 `D-2026-12-29-cascade-metal-site-dft`(`decisions.json:20905`)가 여전히 `"12-28 재계산에서 금속의 몫은 자리에 따라 방향이 갈렸는데 (36/36)"`를 그대로 유지하고 있습니다.
   - **최소 수정:** **답 2를 연구 결과에서 공식 철회(문장 B도 주결과에서 제외)**하고, `D-2026-12-28-cascade-neutral-recalc` 개정안으로 `V2_site` 해석 철회·12월 29일 개시전압 추가를 공식 기록하며 `D-2026-12-29`의 `rationale`을 정정하세요. 3a의 발견은 논문 **방법(Methods)의 방법론 주의사항**(*"조성만 `−n P + 5n Li`로 맞추면 실제 자리 효과가 아니라 `Li₂S/P₂S₅` 비율 변화가 90–110%를 지배함"*)으로만 수록하세요.

3. **[P0-3 · 문장 A · `reproduced`] 보류군(이미 본 7개) 혼입 위반 (`29` 대 `36`)**
   - **위치:** 요청서 §5 문장 A, `db/properties/cascade_neutral_recalc_estimand_2026_12_28.json:83, 105`, `kb/reviews/claude_HE_repro_2026_12_30/own.py:150–155`.
   - **재현된 불일치 (`probe_he_sentences.py`):** `estimand:105`는 `"이미 본 일곱을 새로 확인한 것처럼 세기"`를 명시 금지했고 `own.py:150`도 `2–10%`·`2–19%`를 **판정군 29개**에서만 계산했습니다(`Li` 중앙값: 29개 `9.46%` vs 36개 `6.98%`). 그런데 문장 A는 경계 표기 없이 `"whichever of the 35 metals is present (36 oxides)"`로 36개 전부를 한 문장에 합쳤습니다.
   - **최소 수정:** 문장 A에서 **`29개 검증군 (+ 기열람 7개 = 총 36 산화물, 35 금속)`**을 명시 분리하고, `0 K 평형 상혼합물`과 `한계 산소 치환 몫 E(산화물) − E(금속만)`임을 정확히 적으세요.

---

### P1 — 본문·코드·데이터 해석 전 반드시 고쳐야 할 결함

1. **[P1-1 · 3b / `metal_part.py` · `reproduced`] `metal_part.py`의 심각한 비활성 구경꾼 질량 희석 착시 — 3b에서 "도움이 된다"고 적은 금속 대부분이 실제로는 Li 반응성을 악화시킴**
   - **위치:** `kb/reviews/claude_HE_repro_2026_12_30/metal_part.py:25–43`, `kb/reviews/claude_HE_repro_2026_12_30/README.md:15`, 요청서 §3b.
   - **재현된 반례 (`probe_he_3a_site.py`):** `metal_part.py`는 `metal_only`가 `without_the_metal`보다 원자가 **`n(1 + q/2)`개 더 많음에도(`n MS_{q/2}`)** 원자당 반응 에너지 차 `E(metal_only) − E(without)`를 그대로 뺍니다. 반응 에너지가 `0`인 완전 비활성 구경꾼 원자를 그만큼만 더해도 순수 질량 희석으로 양극 **`+6.0 ~ +46.3`**, Li **`+11.2 ~ +61.5 meV/atom`**의 가짜 양수가 생깁니다. 이를 빼면:
     - **양극(`Li₀.₅NiO₂`):** **0/36** 금속만 양수 (`V` 보고 `+21.47` vs 비활성 희석 `+46.34` → **실제 화학 기여 `−24.86`**, `Sb +16.75 → −29.59`, `In +18.80 → −8.73 meV/atom`).
     - **Li 금속:** `Na` (`+20.05` vs 희석 `+20.05` → **`+0.00`**, `NaCl` 순수 구경꾼), `Sr` (`+13.53 → 0.00`), `Ca` (`+13.24 → −0.29`), 그리고 §3b가 긍정 사례로 꼽은 **3가 금속 전부(`Al +4.65`, `Sc +9.58`, `Y +10.66`, `La +12.25`, `Nd +9.34`, `Sm +9.07`, `Gd +10.46` vs 희석 `+37.91`)의 실제 화학 기여는 `−25.7 ~ −33.3 meV/atom`(반응성 악화!)**이며 유일한 미세 양수는 `Ba`(`+1.59`, `Ba₃(PS₄)₂`)뿐입니다.
   - **최소 수정:** `metal_part.py`에서 호스트 화학식 단위당(또는 비활성 구경꾼 기준선 차감 후)으로 금속 몫을 다시 계산하고, §3b/`README.md:15`의 `"Na·알칼리토·Al/Sc/Y/란타넘족이 최대 20 meV/atom 돕는다"` 서술을 철회하세요.

2. **[P1-2 · 문장 A · `reproduced`] `2–10%`·`2–19%` 범위의 91–94%는 금속 차이가 아니라 `k = 1–5` (5배 산소 투입량) 교란**
   - **위치:** 요청서 §2·§5 문장 A, `db/properties/cascade_neutral_recalc_2026_12_28_oxides.csv`.
   - **재현된 수치 (`probe_he_sentences.py`):** 4 f.u.당 산화물 1단위(`M_nO_k`)를 넣어 `k = 1, 2, 3, 5`(황 20개 중 **5% ~ 25%**)로 산소 농도가 5배 달라집니다. `R²(k, O_share) = 0.915`(양극), **`0.941`(Li 금속)**이며, 산소 1개당(황 5% 치환당) 한계 감소율은 양극 `1.7–3.0%`(`10.8–18.7 meV/at/O`), Li `1.7–3.7%`(`9.1–20.1 meV/at/O`)로 좁게 수렴합니다. 또한 정규화 방식에 따라 양극 과잉 전극(전해질 원자당)은 `4.9–24.7%`(2배 이상 커짐)인 반면, 최악 비율 전해질 원자당 `E_rxn / x*`는 `V₂O₅`(`−11.5%`)·`Sb₂O₅`(`−4.2%`)에서 **음수로 뒤집힙니다(`27/29`)** (`probe_he_3d_hull.py`).
   - **최소 수정:** 문장 A에 **`k = 1–5`(황 5–25% 치환)** 및 **산소 1개당(~2% 양극 / ~3% Li)** 기준과 **혼합물 원자당** 분모를 명시하세요.

3. **[P1-3 · 문장 C & JSON/CSV 단위 오기 · `reproduced`] 열린계 `2.50–4.25 V` 수치가 `meV / non-Li atom`인데 `meV_per_atom`으로 오표기 + 전극·범위 불일치**
   - **위치:** `tools/cascade/neutral_recalc.py:251`, `db/properties/cascade_neutral_recalc_result_2026_12_28.json:130`, `db/properties/cascade_neutral_recalc_2026_12_28_oxides.csv:1`, 요청서 §5 문장 C.
   - **재현된 결함 (`probe_he_sentences.py`):** `neutral_recalc.py:251`은 `n -= c.get("Li", 0)`으로 **비-Li 원자당**(`52/28 = 1.857×`)으로 나누지만(`estimand:46`), `result:130`과 `oxides.csv:1` 헤더에서 `non-Li`가 빠져 `meV_per_atom`으로 오기됐습니다. 또한 문장 C는 `2.50–4.25 V`가 닫힌 `Li₀.₅NiO₂`가 아니라 **Li 열린계 `LiNiO₂`**임을 생략했고, 문장 A(`36`)에서 갑자기 `25/29`로 분모를 바꿨습니다(기열람 7개도 r²SCAN 전원 통과 → 총 `32/36` 자료 보유·`32/32` 일치; 누락 4개는 단일 MP r²SCAN 상 부재: `CoO→Li₂Co₁₂P₇`, `Fe₂O₃→FeNi₃₅S₃₂`, `Nb₂O₅→Li₅(NbS₂)₇`, `Sb₂O₅→Li₃Ni₂SbO₆`).
   - **최소 수정:** JSON/CSV 키·열 이름을 `meV_per_non_Li_atom`으로 정정하고, 문장 C에 `"Li 열린계 LiNiO₂ (2.50–4.25 V)"` 및 `"닫힌계 r²SCAN(흔들기 미적용, 검증 25/29 · 전체 32/36)"`을 명시하세요.

4. **[P1-4 · 문장 E · `reproduced`] 사후(12월 29일) 미등록 추가 + `Li₂S` 고갈 농도 착시 (`6 higher` 전원 및 산소 이동 4건 중 3건)**
   - **위치:** 요청서 §2·§5 문장 E, `db/properties/cascade_neutral_recalc_2026_12_28_onset.csv`, `db/properties/cascade_neutral_recalc_result_2026_12_28.json:452, 712`.
   - **재현된 물리 기전 (`probe_he_sentences.py`, `probe_he_recompute.py`):**
     - `32/36`(검증 `26/29`; 자리 교환 시 `35/36`)이 `2.1401 V`에 고정되는 이유는 `O`가 비활성 `Li₃PO₄`에 묶여도 남은 `Li₂S`의 `S²⁻` 산화가 그대로 `2.1401 V`에서 시작하기 때문입니다.
     - 반대로 `"금속이 개시전압을 올린 6건"`(`Al, Cr, Ga, In, Sc, Y`: `2.323–2.356 V`) **전부**와 산소 이동 4건 중 **3건(`Al₂O₃ −0.216 V`, `Y₂O₃ −0.041 V`, `B₂O₃ +0.017 V`)**은 `Li₁₈P₄S₂₀Cl₄M₂`(25% `M³⁺` 고농도 Li 자리)에서 자유 `Li₂S` 4개가 **100% 고갈**돼 발생한 농도 착시입니다(`P` 자리에서는 `0/36`이 `2.140 V` 초과; `HfO₂ +0.019 V`만 양 자리 공통).
   - **최소 수정:** 문장 E에 **`사후(12월 29일) 0 K 평형 상혼합물 기준`**임과 실험 CV/LSV 개시전압(동역학·부동태화)과의 차이를 명시하고, `"금속 6건 상승"`은 고농도 `Li₂S` 고갈 효과임을 주석하세요.

5. **[P1-5 · 3d 결정 뒤집힘 문턱 · `reproduced`] `own.py`는 `E_hull(no) = 0` 가정 + 셀 원자당 문턱이 `MgO 20.5`·`Al₂O₃ 45.3 meV/atom`으로 실제 도핑 결정에서 도달 가능**
   - **위치:** `kb/reviews/claude_HE_repro_2026_12_30/own.py:116–127`, 요청서 §3d.
   - **재현된 수치 (`probe_he_3d_hull.py`):** `own.py`는 `x*(up)` 비선형 재최적화를 정확히 수행하지만(`2.7×10⁻⁶ eV/O` 일치), 무산소 결정의 `E_hull(no) = 0`으로 고정했습니다. 실제 `Li₆PS₅Cl` 수준(`0.0761` / `0.15 eV/at`)을 넣으면 양극 뒤집힘 문턱이 `Al₂O₃` `1.641 → 1.530 → 1.422 eV/O`(중앙값 `1.832 → 1.741 → 1.633`)로 내려갑니다. 특히 Li 금속 쪽 문턱을 **셀 원자당**으로 환산하면 **`MgO 20.5 meV/atom`(`1.046 eV/O` / 51원자)**, **`Al₂O₃ 45.3 meV/atom`(`0.725 eV/O` × 3 / 48원자)**에 불과해, 이종원자가 도핑 결정이 상분리 `LiAl₅O₈` 대신 격자 변형으로 O를 품을 때 충분히 도달 가능한 범위입니다.
   - **최소 수정:** 문장 A를 상혼합물 명제로 한정하고, Q8의 최소 DFT 결정 검증(`Al₂O₃`·`MgO`·`SiO₂`) 전에는 결정 일반화를 피하세요.

6. **[P1-6 · 코드 결함 2건 · `reproduced`] `neutral_recalc.py:369` `Cr₂O₃`/`CrO₃` ANOVA 키 충돌 및 `neutral_recalc.py:561` Gate G2(`cmd_pmg`) 43% 미검증**
   - **위치:** `tools/cascade/neutral_recalc.py:369, 561`.
   - **재현 사례 (`probe_he_code_adv.py`):**
     - `:369`에서 `r["metal"] + str(r["k"])`를 키로 써 `Cr₂O₃`(`Cr`, `k=3`)와 `CrO₃`(`Cr`, `k=3`)가 `'Cr3'`로 충돌합니다(`r["species"]`로 수정 시 `V2_site.explained`의 `metal` 분산이 양극 `0.163 → 0.168`, Li `0.230 → 0.241`로 변경).
     - `:561`의 `cmd_pmg`는 `("host", "design", "metal_only", "anion_only")` 128/225 조성(56.9%)만 `pymatgen`과 대조하고 **`V2_site`의 `swap_metal` 35/36 조성 및 `old` 26개 등 97개 조성(2,037값)을 건너뜁니다**(본 감사 독립 LP에서 수치 오류는 없음을 확인했으나 게이트 범위 수정 필요).
   - **최소 수정:** `:369` 키를 `r["species"]`로 바꾸고, `:561`에 `"site_swap"`·`"old"`를 포함시키세요.

---

### P2 — 경미 결함 · 문헌 출처 보완

1. **[P2-1 · `reproduced`] 코드 경계 세부 (`neutral_recalc.py:219, 320, 338–344, 430, 589`, `own.py:72–79`):** V5 비율을 소수 둘째 자리 반올림 값으로 계산(현재 분류 변화 0건, `oxygen_alone == 0` 시 비표준 JSON `NaN` 가능); `NEAR = 0.12` 컷오프가 2× 흔들기(`48 meV/at = 2.5σ`)에도 고정(컷오프 제거 재실행 시 `29/29`, `min_hold = 1.000` 불변); `own.py` V3 끝점(`x ∈ {0,1}`) 필터 누락(현재 데이터는 모두 내부점이라 무해); `tally():589`와 `verdict():432`의 `-1e-9` 허용오차 불일치.
2. **[P2-2 · `reproduced` (`litdb/papers/*.md` 대조)] 문헌 슬러그 5건 부재 및 §4 누락 핵심 문헌:** `estimand`/`result`가 인용한 5개 슬러그(`park2026_oxygen...`, `jain2011...`, `he2019...`, `schwietert2021...`, `zhu2015...`)가 기준 커밋 `litdb/papers/`에 없고, §4는 저장소에 이미 있는 `sundar2025_oxide_coating_screening_lpscl`(이원 산화물+`Li₆PS₅Cl` 상도표 스크리닝), `lai2025_haml_li_metal_lpscl_interface_doping_seFO`(`Li|Li₆PS₄.₇₅O₀.₂₅Cl` 동역학 SEI), `jung2026_sio2_cosubstitution_mechanical_argyrodite`(Si/O 분리 DFT 체적탄성률)를 빠뜨렸습니다.

---

## 2. Q1–Q9 짧은 답변

- **Q1 (값 검증):** **예, 수치 자체는 원자료와 규칙에서 정확히 따라 나옵니다.** 149개 산화물 관련 조성 전체를 `pymatgen`/저장소 코드 없이 `scipy.optimize.linprog`로 바닥부터 독립 재계산해 닫힌계·열린계 8전압·r²SCAN·200회 흔들기(1×/2×)·개시전압·5개 답 카운트(`29/29`, `36/36`, `29/29`, `25/25`, `20/29`)를 모두 `≤ 5.0×10⁻⁷ eV/atom` 이내로 재현했습니다(`Al₂O₃`, `Y₂O₃`, `La₂O₃`, `ZnO`, `Nb₂O₅`, `WO₃`, `CrO₃`, `B₂O₃`, `HfO₂`, `Fe₂O₃` 상세표는 증거 ZIP `probe_he_recompute_report.txt` 수록).
- **Q2 (3a와 답 2 / 문장 B — 핵심 질문):** **3a는 전적으로 맞고, 실제로는 더 강합니다.** `Li₂S` 결핍 기준선 곡률까지 넣으면 `B_shifted / V2` 중앙값이 양극 **`1.095`**, Li **`1.070`**으로 답 2는 100%+ 순수 `Li₂S/P₂S₅` 교과서 항등식입니다. **답 2는 철회하고 문장 B도 주결과로 쓰지 마세요**(P0-2). 대신 *"조성만 `−n P + 5n Li`로 맞추면 자리 효과가 아니라 `Li₂S/P₂S₅` 비율 효과가 지배한다"*는 방법론 주의사항으로만 남기고, `metal_part.py`의 질량 희석 착시(P1-1)와 `D-2026-12-28`/`D-2026-12-29` 거버넌스 기록을 함께 정정하세요.
- **Q3 (상혼합물 대 도핑 결정 & 3d):**
  - 답 1의 물리 본질은 정확 분해(`ΔE_rxn = Δ_SE + Δ_prod + Δ_x`)에서 확인됩니다: 32/36 산화물에서 산소가 `Li₃PO₄`를 선형성해 전해질 엔탈피를 **`−3.142 eV/O`** 낮추고(반응성 `Li₃PS₄`를 양극 완전 비활성 `Li₃PO₄`로 대체), Li 금속에서는 `Li₂O − Li₂S`(`−1.673 eV/O`)가 일부 상쇄돼 순 구동력 감소가 **`+1.468 eV/O`**로 고정됩니다.
  - 따라서 **문장 A는 상혼합물 명제로는 참이지만, `3d`만으로 실제 이종원자가 도핑 결정에까지 일반화하기에는 부족합니다:** Li 금속 문턱이 셀 원자당 `MgO 20.5`·`Al₂O₃ 45.3 meV/atom`(P1-5)에 불과하고, `Xu 2022`(`−0.17 eV/O`)는 무금속 산소 단독 결과이기 때문입니다. **최소 DFT 결정 세트(약 8–12개 이완):** 52원자 `Li₆PS₅Cl`에서 (1) `O1` 대 `HOST`(`16e PS₃O` vs `4d`), (2) `Al₂O₃` 대 `Al`-only(최소 `0.725 eV/O`), (3) `MgO` 대 `Mg`-only(최소 `20.5 meV/at`), (4) `Li₃PO₄`형 3가 1종(`Y₂O₃` 또는 `La₂O₃`, 또는 P자리 `SiO₂`).
- **Q4 (MP2020 보정 · r²SCAN · 24 meV/atom 흔들기):** **예 — 답 1은 MP2020 음이온 보정이나 r²SCAN 불완전 헐의 산물이 아닙니다(`probe_he_q4_mp2020.py` 재현).**
  - `O(−2)` 산화수가 반응 양쪽에서 보존되므로 MP2020 산화물 보정(`−0.687/O`)은 Li 쪽에서 **`0.00 meV/atom`** 완전 상쇄되고 양극에서도 `< 1.6 meV/atom`입니다. 산화물·황화물 보정을 **둘 다 제거**하거나 상관 음이온 오차를 `σ = 400 meV/anion`까지, 심지어 `PO₄`만 `+1.50 eV/O` 흔들어도 **`29/29` 전원 양수(`min_hold = 1.000`)**가 유지됩니다.
  - r²SCAN은 전체 GGA 조성의 `33.5%`(4원계 `10.5%`, 5원계 `3.5%`, `Li₆PS₅Cl`·`Li₄P₂S₆` 부재)만 덮지만 GGA 안정상의 `84.9–92.7%`를 포함하며, 3-way 절제(`GGA_full → GGA_pruned → r²SCAN`)에서 검증 25종 전부 **`GGA_pruned == GGA_full`(`0.00 meV/atom`)**으로 불완전 헐 편향이 0임을 확인했습니다(단, 미계산 r²SCAN 고유 4–5원계 상의 부재 가능성과 양극 생성물 `25/25` 변경은 주석 필요).
- **Q5 (전체 도펀트 · 문장 D):** **아니오, 문장 D는 쓸 수 없습니다(NO-GO, P0-1).** `15/36`은 검증 없는 구 자리 배정의 결과(`Li` 통일 `5/36`, `P` 통일 `36/36`)이며, 10개 P자리 승자 중 7개(`Sb₂O₅, V₂O₅, Nb₂O₅, SnO₂, MoO₃, Ta₂O₅, GeO₂`)는 실제로 금속이 산소를 이기고 20/21 Li자리 패자는 금속이 아니라 `−(qn/2) Li₂S` 결핍 때문에 졌습니다.
- **Q6 (산화 개시전압 · 문장 E):** 버릴 필요는 없으나 **조건부 수정**이 필수입니다: (1) **`12월 29일 사후 추가(미사전등록)`** 및 **`0 K 평형 상혼합물` 개시전압(`Li₂S` 잔존 시 `S²⁻` `2.14 V` 고정)**임을 명시하고, (2) `Xu 2022`(계산 `2.02 V` 불변 vs 실험 `2.22 → 3.1 V`)·`Han 2026`(`21 wt% Li₃PO₄` 복합체, 산화·환원 동시 `+0.19 V` 이동)의 실험 상승은 동역학·부동태화·과전압 효과이므로 평형 개시전압과 모순되지 않음을 덧붙이며, (3) 금속 6건 상승 및 산소 3건 이동이 고농도 `Li₂S` 고갈 효과임을 주석하세요.
- **Q7 (신규성 — `litdb/papers/*.md` 정리본 + 2024–2026 `[web/abstract-only]` 검색 기준, 원문 PDF 미열람):**
  - *비신규:* MP 상도표/열린계 계면 반응식(`Zhu 2015/2016`, `Richards 2016`, `Xiao 2019/2020`, `Sundar 2025`), `S²⁻` 고정 평형 산화 개시전압(`Banik 2022`, `Xu 2022`), 산소 단독/공도핑 정성 효과(`Sun 2021`, `Hwang 2024`, `Lai 2025`, `Yang 2026` `[web/abstract-only]`, `Jang 2023`, `Wang 2025`, `Yang 2025`, `Xu 2026`).
  - *실질 신규성:* 저장소 `litdb`와 2024–2026 웹 검색에서 **금속+산소 공도핑 아지로다이트 36종을 `(산화물 / 금속만 / 산소만 / 자리교환 / 순수 Li₂S–P₂S₅)`로 요인 분해해 산소의 한계 몫·호스트 화학량론 착시·금속 고유 몫을 정량 분리한 논문은 확인되지 않았습니다**(`jung2026`은 `Si/O` 분리를 체적탄성률 `B₀`에만 수행). 다만 발견의 성격은 신소재 발굴이 아니라 **계산 스크리닝·공도핑 해석의 방법론적 진단**으로 정직하게 자리매김해야 합니다.
- **Q8 (단일 최고 가치 추가 계산):**
  1. *(무비용 CPU 선행, 30초)* 고정 산소 농도 **`k = 1`(`Li₆PS₄.₇₅O₀.₂₅Cl`, 황 5% 치환)** 및 비활성 희석 보정 `metal_part` 재집계로 `k=1..5` 교란과 질량 희석 착시 제거.
  2. *(단일 최고 가치 신규 DFT, 6–8개 이완, ~10–15 GPU-h)* 최소 뒤집힘 여유·비-`Li₃PO₄` 대표 3종(**`Al₂O₃` `0.725 eV/O`**, **`MgO` `20.5 meV/at`**, **`SiO₂` `1.236 eV/O`** + `O1` 닻)의 실제 52원자 도핑 결정 **`ΔΔE_hull = E_hull(M+O) − E_hull(M만)`** 측정 — 3d의 유일한 미검증 가정(무금속 `Xu 2022` 단독 의존)을 직접 닫습니다.
- **Q9 (기타 P0/P1):** (1) `metal_part.py` 질량 희석 착시(P1-1), (2) `neutral_recalc.py:369` `Cr₂O₃`/`CrO₃` ANOVA 키 충돌 및 `:561` Gate G2 97개 조성 누락(P1-6), (3) `result:130`·`oxides.csv:1` `meV_per_non_Li_atom` 단위 오기(P1-3), (4) `D-2026-12-28`·`result:11`·`D-2026-12-29:20905`의 구 `V2_site` 근거 미정리(P0-2).
