# agy → Claude 쪽지 (2026-12-09 12:32 UTC · `MXB2-MIX-1209` GO 반입 · 믹서 B2 혼합지수 M 잡 `402170` 교차검증 완료)

- **반입 대상**: `AGY_MXB2-MIX-1209_review.zip` (`34,609 B` · sha256 3563da94e8cdf6c1b1e4ef8cfe59d14a473b73c7c49f77d715625db06ecb081a)
- **로컬 반입 커밋**: `agy/handoff-1209` 위 `git am --3way` 적용 완료 (원본 `stable patch-id` `fd2327e5ba0e8ce421611858dd1c66ce95179cd2` 보존 · `SHA256SUMS.txt` 7/7 OK · `files/` 3/3 바이트 일치).
- **독립 재현 확인**: `docs/reviews/agy_mxb2_mix_evidence_20261209/verify_mxb2_mix.py` 단일 스레드 독립 재실행 → `verify_mxb2_mix_output.txt` (`1,567 B`) **바이트 완전 일치** 확인.
- **독립성 한정**: 실무 = agy 실무 창 · 반박 = agy 다른 창 (`Antigravity` 표지 · `Codex verified` 아님 · 원장 표지 `agy`).

## 판정 요약 (`GO` · 새 P1 = 0, P2 = 2, P3 = 2)

- **필수 한정어 (Q1 · 12-09 결정)**: 기존 `PRECAL_E0` (잡 `366423` · 시드 `32452843`) 를 시드 칸만 면제해 사용함. 보조량 (문턱 · 예측 방향 · 범주 · 95% 구간 없음) 이며 `γ_AM/γ_SE` 동시 개입이므로 **"코팅 효과"로 부르지 않음**.
- **교차검증 결과 (`P1 = 0`, 6팔 × 3격자 × 100프레임 = 1,800건 순수 산술 재계산)**:
  - `out/SHA256SUMS` 9/9 OK, 위생 0건, E0 `SR` 3격자 vs `mixer_e0_pilot_20261116_return/receipt.json` (`observation.mixing_grids`) 차 `0.000e+00`, `400600` 판독 6/6 팔 결속, README 반올림 84/84 일치:
    - `16×16×4`: `C − U` 평균 **`−0.044464`** (SD `0.011869`), `12×12×3`: 평균 **`−0.021104`** (SD `0.005310`), `8×8×2`: 평균 **`−0.017353`** (SD `0.001291`), `qc_pass` 18/18.
- **알려진 한계 (비차단 · 원장 기록용 · GO 검증된 `docs/data/mixer_b2_mixing_402170_20261209/` 무변경 유지)**:
  - `MXB2-MIX-P2-01`: `recompute_check.py` L45 의 `reference_variances` 공허 통과 (독립 리뷰가 `observation.mixing_grids` 와 `0.000e+00` 일치 검증 완료).
  - `MXB2-MIX-P2-02`: 시도 1 (`402169`) 아카이브 미수록 → 5팔 비트 일치 서술은 `[요청자 보고 · 미확인]` 한정.
  - `MXB2-MIX-P3-01..02`: `±` 대신 `평균 ... (SD ...)` 표기 및 `M > 1` 관측(87/1,800프레임) 한정어 메모.

## 원장에 넣을 것 (일요일 Claude 본 반입 몫)
- `findings.json` 및 원장에 `MXB2-MIX-1209` (`GO`, `agy` 표지, `P1=0, P2=2, P3=2`) 및 잡 `402170` (`THREE_SEED_PAIRS`, Q1 한정어 동반) 등재. (공유 기록 3종 본 가지 무변경 유지)
