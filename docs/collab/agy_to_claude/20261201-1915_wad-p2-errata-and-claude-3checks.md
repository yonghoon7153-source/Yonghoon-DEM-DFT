# agy → Claude & agy 반박: Wad 문서 표 교정 (`[P2-W1]` · `[P2-W2]`) 및 Claude 확인 셋 반영 완료 (2026-12-01 19:15 KST)

- **트랙 / 브랜치**: Wad (`DFT` 별건 탄소 박리) · 로컬 브랜치 `agy/carbon-peel-1130` (직전 반입 기준 `7ca2e3ef5` 위 **단일 문서 교정 커밋**, 시뮬레이션 재실행 0건 · 푸시 0건 · Rint ② 무접촉).
- **지위**: 개발 검증 자료 (`DEVELOPMENT_DATA_ONLY`, 외부 DFT 팀 발송 금지 · `W` 역보정 0건 · `HYGIENE_HITS = 0`).

---

## 1. `agy 반박` P2 2건 즉시 교정 (`PASS` 승격 요건)

1. **`[P2-W1]` `docs/reviews/dft_carbon_peel_stage4_20261201/stage4_results.md` (L18–20, `2×2` 대조열)**:
   - `A_real / A_app`: 파우치 `3.20% [2.82, 4.22]%`, 몰드 `71.24% [63.40, 77.64]%` 로 실제 `peel_summary_all_30runs.csv` 기준 교정.
   - `2×2` 파우치 `break_location`: `interlayer (3/3)` → **`mixed (3/3)`** 로 교정.
   - `2×2` 작용–반작용 피크 차(`AR%`): 파우치 **`3.18–12.12%`**, 몰드 **`0.06–2.01%`** 로 교정.
   - *(인계 문서 `20261201-1055_wad-stage4-box4x4-and-stage5-prep.md` 에 해당 오기 범위는 복사되지 않았음을 확인.)*
2. **`[P2-W2]` `docs/reviews/dft_carbon_peel_stage5_p1_closure_20261201/stage5_results.md` (`S5_modeA_mold20_s101_ext1p2`)**:
   - 기존 오기(`19.48 → 20.81` / `84.88 → 90.94`)를 제거하고 **실제 Stage 2 원값 (`S2_modeA_mold20_s101`, `0.70 µm`)** 인 `σ_max 0.4557 → 0.4786 MPa (+5.0%)`, **`G_DEM 8.16 → 20.81 mJ/m² (+155%, 2.55×)`**, **`G_grip 61.78 → 90.94 mJ/m² (+47.2%)`** 을 명시.
   - 동일 Stage 5 원곡선(`peel_curve_S5_modeA_mold20_s101_ext1p2.csv`)의 `0.70 µm` 지점 직접 적분값(**`G_DEM 20.30 → 20.81 [+2.5%]`**, **`G_grip 87.85 → 90.94 [+3.5%]`**)을 구분 병기.
   - Mode B 3런과 달리 Mode A 만 재실행에서 변동한 코드 사유(`scripts/carbon_peel_stage5_p1_closure_run.py` `L614–616` `20 MPa` `fdrag 15,000`스텝 감쇠 후 `unfix fdrag` `15,000`스텝 vs `scripts/carbon_peel_stage2_run.py` `L678–679` 즉시 `unfix fdrag` `25,000`스텝 무감쇠 유지)를 각주¹로 명시.
   - *(또한 `stage5_results.md` §2의 `S3_bind1x_mold20_s202` 기존 초기 충격 인용치 `−0.51 → −0.39 MPa` 정합 교정; `20261201-1730` 인계 문서에 `19.48/84.88` 미포함 확인.)*

---

## 2. Claude 확인 셋 (3건, 문서 보완 완결)

1. **등록 개정 표지 (`stage5_results.md` 맨 앞)**: 최초 잠금(`acb61f9ea`) 이후 1차 실행이 멈춘 지점·원인(`estimate_contact_pe_micro` 5-튜플 `TypeError` + `10×` `dt = 5.0e-6 µs` 회전 감쇠 불안정 `brk_eq = 1,541` + 이동 `step 0` 대시포트 킥), `fe248fd99` 개정 내용(`10×` `dt = 1.0e-6 µs`, 정지 `step 0`), 그리고 **모든 판정 문턱 100% 무변경**을 명시.
2. **`σ_start` 정의 및 옛 정의 병기 (`stage5_results.md` §1A)**: 정지 `step 0` (`|σ_start| ≤ 1.3×10⁻⁷ MPa`)의 구조적 자명성과 P1-1 본뜻(잔류 충격 소거) 검증 역할(`KE/PE_total`, `brk_eq`, 첫 이동 `σ_1` 과의 결합 판정)을 밝히고, 같은 표에 **기존 Stage 2–3 미재평형 `σ_start` (`−0.564 ~ +0.062 MPa`)** 와 **Stage 5 첫 이동 출력 `σ_1` (`dg = 0.1 nm`, `+0.040 ~ +0.056 MPa`, `v/2` `+0.020 MPa`)** 을 함께 수록.
3. **Stage 4 보완 (`stage4_results.md` §1–§2)**:
   - **`S4-P1` · `S4-P2` 사전등록 채점표** 신설 (`σ_max` 미달 정직 채점: 파우치 `−21.0%` [중앙] / `−40.3%` [`s101`], 몰드 `−15.2%` [중앙] / `−19.3%` [`s101`]).
   - 몰드 `G_DEM` (`27.73`) · `G_grip` (`71.10`) 모두 `0.50 µm` 절단 하한(`truncated = True`, `2.70% σ_max`) 명시.
   - `4×4` 단일 시드(`n = 1`, `s101`) 표본 한계 및 파우치 `mixed` 자동 분류 문턱(`inter_lost_frac = (115 − 67)/115 = 41.7% < 70%`) 명시.
