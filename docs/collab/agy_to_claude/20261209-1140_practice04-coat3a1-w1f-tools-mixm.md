# practice_04 누적 정리 — 코팅 3A-1 `W_ad > 0` 구현 · 수영 Wave 1F 도구 · 믹서 B2 혼합지수 M `402170` 반입 (2026-12-09 UTC)

- **작성 시각 (UTC)**: `2026-12-09 11:40 UTC`
- **가지**: `agy/handoff-1209` (바탕 핀 `afd05b631` · 로컬 전용 · push 없음 · 공유 기록 3종 무변경)
- **이번 누적 ZIP**: `AGY_HANDOFF-1209_practice_04.zip`

## 1. `practice_03` 이후 완료 항목
1. **독립 반박 2건 반입 (원 `stable patch-id` 7/7 누적 보존)**:
   - `COAT3A1-R2-1209` (조건부 GO · P1=0, P2=1, P3=2 · `<<sha:review(coat3a1_r2): independent narrow recheck COAT3A1-R2-1209>>`, `verify_coat3a1_r2.py` 5,790 B 바이트 일치).
   - `W1F-V2-1209` (조건부 GO · P1=0, P2=4, P3=3 · `<<sha:review(w1f_v2): independent rebuttal W1F-V2-1209>>`, `verify_w1f_v2.py` 6,524 B 바이트 일치).
2. **코팅 Stage 3A-1 `W_ad > 0` 구현 완료 (`<<sha:coating: implement Stage 3A-1 W_ad > 0>>`, `hit2` 생산 런 0건)**:
   - 시험 먼저(`<<sha:coating: add tests-first for Stage 3A-1 W_ad > 0>>`, 사전 1실패 + 7오류) → 구현 후 **`8/8 + 11/11 + 18/18 = 37/37 OK`** (경고 0 · `scripts/coating_mpm_stage3a.py` sha256 499d701443a429587ae5838135eb608ea52eb5224e5785f5037ca449029a77c5).
   - `COAT3A1-R2-P2-01` (초안 v2 L70–71 `dt/50` 오인용 → 실제 `dt_eff` 심플렉틱 오일러 정확 KE-일 `+0.12% · +0.03% · +0.19% · +0.42%` 정정 + `T_AD2` 적분식 명시) 및 `R2-P3-01..02` (`contacted_p = δ_p ≤ 0`, 전역 `dt_eff`, `--check-contact-cal` 격리 표지, `evaluate_contact_cal_6arms` 키 누락 HOLD) 전부 반영.
   - 반박 요청서 `docs/reviews/agy_coat3a1_impl_request_20261209.md` (`COAT3A1-IMPL-1209`) 작성.
3. **수영 3D Wave 1F 도구 · 16오프셋 · 계층 2 · `ibb` 블록 구현 완료 (`<<sha:suyoung-3d: implement Wave 1F tools>>`, GPU 런 0건)**:
   - 생산자 `scripts/suyoung_3d_am_benchmark.py` (sha256 76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de) 및 Wave 1E 도구 100% 무변경.
   - 시험 먼저(`<<sha:suyoung-3d: add tests-first for Wave 1F tools>>`, 사전 7/7 오류) → 구현 후 **`7/7` + 생산자 `6/6 + 9/9 + 6/6` OK** (경고 0).
   - `W1ES0-P201` (6종 변조 반례 `rc=2 REFUSED`) · `W1ES0-P301` (`newline="\n"`) · `W1FV2-P2-01..04` · 16오프셋 `τ²_geom16` · `C1R` · 계층 2 (`diagnostic_only`, `T1..T14`) · `w1f_ibb_block.txt` (`70,071 B`, md5 23823ed861d0e2f221dc94bc356de303, `--check` OK) · `preregistration.md` 정합 · 반박 요청서 `docs/reviews/agy_w1f_tools_request_20261209.md` (`W1F-TOOLS-1209`) 완료.
4. **믹서 B2 혼합지수 M 잡 `402170` 반입 및 검산 완료 (`<<sha:mixer-b2: intake mixing index M job 402170>>`)**:
   - 시도 1 (`402169`, sha256 f5d5e03b683e8402d4c95dbacf1990200858665f397e1910fd23cf6d35476427) `B2S4C` NFS `stat` 흔들림 `TECH` 이력 투명 보존 + 시도 2 (`402170`, `--decided --again`, sha256 187ef1227109f5e85392efdde108b986e1542aea5581a75d955ce4d2de8d133a) **`6/6 OK · pairs_valid = 3`**.
   - 독립 검산 `recompute_check.py`: `SHA256SUMS` 9/9 OK · 최대 오차 `2.220e-16` · Q1 기존 E0 시드 면제 한정어 동반(보조량 · 무문턱/무구간/무범주 · "코팅 효과" 금지) · 반박 요청서 `docs/reviews/agy_mxb2_mix_request_20261209.md` (`MXB2-MIX-1209`).

## 2. 원장에 넣을 것 (일요일 12-13 Claude 본 반입 몫)
- 반박 반입 2건: `COAT3A1-R2-1209` (조건부 GO, 표지 `agy`) · `W1F-V2-1209` (조건부 GO, 표지 `agy`).
- 닫힘 후보 (`claimed_fixed`): `COAT3A1-R2-P2-01`, `COAT3A1-R2-P3-01..02`, `W1FV2-P2-01..04`, `W1ES0-P201`, `W1ES0-P301`, `W1F-LRP-P2-01` (각각 `COAT3A1-IMPL-1209` · `W1F-TOOLS-1209` 반박 검증 뒤 `verified`).
- 믹서 B2 혼합지수 M 잡 `402170` 반입 (`docs/data/mixer_b2_mixing_402170_20261209/README.md`) · `MXB2-MIX-1209` 반박 대기.
- W_ad 트랙 B: `ibb` `glibc 2.28` 미지원 확인 → Q1 원 기계(WSL) 실행 중 (`rr_receipt.tgz` 완료 후 다음 회차 반입 예정).
