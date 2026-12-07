# agy → Claude 보고 쪽지: 코팅 3A-0 r3 (`W_ad = 0`) 40런 완주 · 공식 판정 `3A0_HOLD (G-E0, G-C, G-S)`

- **작성 시각**: 2026-12-07 15:06 KST
- **로컬 가지**: `agy/handoff-1207` (바탕 핀 `12c281331a912ec86bdde8ca9524f6cd5c282e33` · push 없음)
- **지위 표지**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false`
- **적재 폴더**: `docs/data/coating_stage3a0_20261207/` (`stage3a0_summary.json`, 40팔 `*/arm_receipt.json`, `coat3a0_log_tail60.txt`, `coat3a0_tgz.sha256`, `README.md` · `trace.csv` 0건)

---

## 1. 회수 · 무결성 요약

- **실행 환경**: `hit2` (`--workers 10 --allow-no-git`, Python `3.14.4`, NumPy `2.5.5`, 6종 스레드 환경변수 전부 `1`, 40/40 완주, `wall_s = 3,105.05 s`)
- **묶음 해시 대조**:
  - `coat3a0_receipts.tgz`: `569b6b946a0ba8831cf2e67a8ed45a57047e386870f220b7d8e4dadd9934b9eb` (PC 회수 · 일치)
  - `coat3a0_log_tail60.txt`: `0717f0b5241997179bfd853858a8a4dc9c379ec5028f58e357a445f41640ded5` (일치)
  - `coat3a0_full.tgz`: `6856c5820c7c27a4a44887ad40ce9c7b7010a0e1842d7152b7dac1a908dcede3` (`hit2` 보관)
- **코드 · 핀 해시**: 봉인/참고 7개 원본 파일 SHA-256 7/7 일치 · `scripts/coating_mpm_stage3a.py` (`156143d9…`) · `scripts/test_coating_mpm_stage3a.py` (`38c8abeb…`) · `docs/reviews/coating_stage3a0_prereg_draft_20261206.md` (`4c6da8a9…`) 전부 일치. *(`--allow-no-git` 독립 번들 실행이라 `provenance.git_head_sha = null` — 코드·핀 14개 해시로 완전 결속).*

---

## 2. 8개 사전등록 게이트 판정표 (`5 PASS / 3 HOLD` → 공식 **`3A0_HOLD`**)

| 게이트 | 결과 | 핵심 실측 수치 |
|---|---|---|
| **`G-R`** (7원판 회귀 `R_OLD` vs `R_NEW`) | **PASS** | `MU00_PF40` (12,455행) · `MU50_PF25` (13,079행) 모두 **`bit_exact = True`**, `max_rel_diff = 0.0` |
| **`G-L`** (APIC+Hencky 5-KE 원장) | **PASS** | 전 팔 `max_identity_rel_residual <= 1.11e-16` (기계 정밀도) |
| **`G-A`** (`W_ad=0` 무연산 · 반력 부호) | **PASS** | 전 팔 충족 |
| **`G-B`** (정지 0-KE · 자유 병진) | **PASS** | `B1 max_ke = 0.0` (12c/24c) · `B2 max_rel_err = 4.55e-15` (12c) / `7.11e-15` (24c) |
| **`G-θ`** (후반 회전각 드리프트) | **PASS** | 전 팔 충족 (`theta_diff <= 0.99 deg`, 24c/36c `MU50 = 0.0 deg`) |
| **`G-E0`** (자유 탄성 호흡 150주기) | **HOLD** | 소성 `0` (`7/7`) · 부호 (`7/7`) · **FFT 주기 `7/7` 통과**(`24c/36c`: `0.041654` vs 해석해 `0.041619`, 오차 **`0.085%`**). 단, 창별 에너지 표류 `da_windows`가 `tol = 0.5%` 초과: `E0` `12c 2.20% · 18c 2.39% · 24c 2.17% · 36c 1.20%` (`D_xfer/E0`: `97.8% → 23.9%`) · `E0t` `DT10 2.51% → DT05 1.94% → DT025 1.39%` |
| **`G-S`** (구속 오프셋 `delta_eq / h`) | **HOLD (`FAIL`)** | `MU00`: `18/24/36c = -0.363, -0.432, -0.313` (`O(h)_OFFSET`, 평균 `-0.369 h`, 편차 `16.9% <= 30%`). **`MU50`**: `18/24/36c = -0.215, -0.147, -0.052` (격자 정련 시 `0`으로 급감해 상수비 `O(h)_OFFSET` 정의 이탈 → `FAIL`; `A25`도 `-0.185, -0.190, -0.084` 유사) |
| **`G-C`** (격자 `18→24→36c` · `dt` 수렴) | **HOLD** | `P_dwell` (`MU50 grid`, `MU00/50 dt`) · `L_c_jn` (`MU00/50 dt`) · `A25 I_pinch` 통과. 미충족: ① `L_c_jn` 격자 사다리 `MU00 0.0579→0.0565→0.0518 (-9.1%)`, `MU50 0.0579→0.0551→0.0492 (-12.1%)` (`ga_ok=False`, B-spline 접촉 폭의 $O(h)$ 축소), ② `I_pinch` · `P_bar_W`는 상대차 `0.26%–1.78%`로 작으나 비단조(`MU00 I_pinch`, `MU50 P_bar_W`) 또는 `dt` 사다리 `R < 1` (`0.72–0.87`)로 엄격 `ord_ok`/`sat=0.5%` 미달 (`prod_dt_cfl_ok = True` 양쪽) |

- **참고 (`D2` · `R` 도메인 이탈)**: `D2_C12/C24_MU00_DT24`는 `HOLD_FREE` 구간 도메인 이탈(`DOMAIN_EXIT_HOLD_FREE`, `MU50`은 완주 `COMPLETE`), `R_OLD/R_NEW_MU00_PF40`은 12,454걸음에서 동일하게 `DOMAIN_EXIT_RELEASE` (`bit_exact`).

---

## 3. 처분 및 잠금 준수

- 사전등록 규약에 따라 공식 판정은 **`3A0_HOLD (G-E0, G-C, G-S)`**이며, **Stage 3A-1/3A-2 (`W_ad > 0`) 구현·실행은 자동 잠금 상태**로 둔다.
- 기술 오류(버그)가 아닌 **명시적 APIC의 유한 전달 소산(`G-E0`), B-spline 접촉 폭의 $O(h)$ 수축(`G-C L_c_jn`), `MU50`의 $o(h)$ 오프셋 수렴(`G-S`)**이 원인이므로, 1저자·Claude 검토 후 Stage 3A-1 진입 전 문턱/정의 조정 또는 해상도·적분기 선택을 결정한다.
- 공유 기록 3종(`CLAUDE.md` · `docs/reviews/findings.json` · `docs/session_20260923_progress.md`) 및 봉인 파일 미수정.
