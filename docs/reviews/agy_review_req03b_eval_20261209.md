[AGY 독립 리뷰] REQ03B-EVAL-1209 — GO
요청: docs/reviews/agy_req03b_eval_request_20261209.md
독립성 한정: 실무 = agy 실무 창 · 반박 = agy 반박 창 (같은 앱 · 다른 창)

---

## 0. 결론 · 범위

- **판정**: **GO** (`P1 = 0, P2 = 0, P3 = 3` — 봉인 무결성 · 위생 · `§9` 1→5단계 숫자 전수 일치 확인; 1저자 검토 및 요청자(DFT) 회신 초안 작성 진입 적합)
- **판정 범위 및 한정**:
  - `docs/data/req03_trackb_rerun_20261209/` (`out/` 266파일 + `legacy_compare_counts.json` + `README.md` + `SHA256SUMS.txt` 268/268)의 모든 기술 영수증·`legacy` 3,564칸 대조·`lateral_rows.csv` 56런 원행 재산출·`E_eff`·압축 파단·완전 분리·`AUX_zeta0` 에너지 장부·판독 4시점·`σ_peak` 군별 집계가 `README.md`와 오차 `0`으로 일치함을 독립 검증하였다 (`[직접 재현]`).
  - 요청자 회신 초안 작성 시 다음 세 한정을 반드시 동반 표기해야 한다: (1) `DEVELOPMENT_DATA_ONLY` 표지, (2) 1단계 12-07 동역학에서 침대 부피 기준 횡응력 비 `1.2–2.6 %` (`50/54 unmet`, 2단계 동역학 변경 여부는 1저자 Q11 결정 몫), (3) `G_GB_reg = N/A (upstream_single_pbc_bug)` 및 `AUX_zeta0` 2런 별도 보고(주 54런과 미혼합).
- **리뷰 핀**: 바탕 `afd05b6315a028ad68cbb7a9ecd34b26ff18227c` (`claude/sdcp-dem-manuscript-si-pqwtv8`) + `AGY_HANDOFF-1209_practice_07.zip` (sha256 d57e6c717a3cc915530a23f9db8874eb78d7843f4000af8a3291ff9f0c39ce9a, 56패치 전수 검증) 적용 끝 커밋 `ede572174f2a0cd80604b6babdb61f537a20840b` (`[직접 재현]`).

---

## 1. 독립 수치 교차검증 표 (`E1–E5`)

| 단계 / 칸 | 실무 보고 값 (`README.md`) | 반박 독립 재산출 값 | 차이 | 허용폭 | 판정 |
|---|---|---|---|---|---|
| `E1` `SHA256SUMS.txt` · `out/` 파일 수 | `268/268`, `out/` 266파일, 위생·CR 0 | `268/268` (`bad=[]`, `unlisted=[]`), `out/` 266, `CR=0`, `BOM=0`, 개인/경로/호스트/이메일 `0` (로그 내 LAMMPS BibTeX `Article{Clemmer2024` 인용 6건 제외) | `0` | 바이트 일치 | 일치 (`[직접 재현]`) |
| `E1` `RERUN_DONE` · `dt_pin` · 결정성 · `raw/SHA256SUMS` | `71d31f80…`, `fluct_diff=0.0`, 2쌍×7파일 `identical`, `56/56` | 해시 일치, `echeck_*.txt` 6시행 `fluct` 직접 재산출 `max_err = 0.00e+00`, 결정성 `diffs=[]`, `raw` 56/56 결합 일치 | `0.00e+00` | `1e-12` | 일치 (`[직접 재현]`) |
| `E2` `--compare-legacy-csv` & 직접 66열×54행 | `runs=54 missing=0 runs_with_diff=0 fields_with_diff=0` (`3,564/3,564`) | 러너 `rc=0` 동일 출력 + 독립 CSV 직접 대조 `54×66 = 3,564`칸 `diffs=0` | `0`칸 | `0`칸 | 일치 (`[직접 재현]`) |
| `E3` 주 54런 `lateral_reg` (`lateral_rows.csv` 직접 재산출) | `unmet=50 (0.011853–0.025575, med 0.021433, 50/50 pre)`, `met=3`, `N/A=1` (`SENS_Box2x_A1`) | 56런+2픽스처 `lateral_rows.csv` 직접 재산출 `lat_bad=0`, `max_rb_err=0.00e+00`, `chk_bad=0`; `50/3/1`, `[0.011853, 0.025575]`, `med=0.021433`, `all_pre=True` | `0.00e+00` | `1e-12` | 일치 (`[직접 재현]`) |
| `E3` 보조 2런 `AUX_zeta0` & 민감도 5축 | `aux=0.022581` (step 120, pre, 6걸음); `1MPa 53/1/0`, `3MPa 49/2/3`, `post 48/6/0`, `pre 51/3/0`, `box 50/4/0` | `aux=0.022581` (2/2 동일); 5축 건수 전수 일치(`sens1_bad=0`; 단 `min_steps=1` 규약 주석 `P3-01`) | `0` | `0` | 일치 (`[직접 재현]`) |
| `E4` `E_eff` 3높이 (`H_free` / `H_eff` / `H_c2c`) & 불변성 | `H_free`: `std36 11.2692–11.4367 (11.4130)`, `all54 9.6457–14.0926 (11.4130)`; `spread=0.0` | 높이 비례 항등식 `max_err=1.78e-15`; 3높이×(`std36`, `all54`) 18수치 전부 `0.0000` 일치; `spread=0.000000e+00` | `0.0000` | `1e-4` | 일치 (`[직접 재현]`) |
| `E4` `compression_reg` (`bond100.dump`) | `fbc=0/54` (`0/2`), `reapp=0/54`, `frac 0.006369–0.198381 (0.079624)`, `aux 0.178444 / 0.189474` | `fbc=0/54 (0/2)`, `reapp=0`, `[0.006369, 0.198381]`, `med=0.079624`, `aux=[0.178444, 0.189474]` | `0.000000` | `1e-6` | 일치 (`[직접 재현]`) |
| `E4` `separation_reg` · `G_GB_reg` · `AUX_zeta0` 장부 | `32 ok / 22 N/A`, `G_GB=None (54/54)`, 감쇠 `G_rel 0.3844–1.7084 (0.7546)`, `AUX 0.3858 / 0.5387 J/m²` | `32/22`, `54/54`, `[0.3844, 1.7084] (0.7546)`; `W_ext−ΔKE−ΔPE` 및 `E_rel/A_proj` 직접 산술 `max_err=6.45e-7` (`0.385784 / 0.538745`) | `≤ 6.5e-7` | `1e-4` | 일치 (`[직접 재현]`) |
| `E4` `readouts_reg` 4시점 (`sigma_init / peak / sep / unload`) | `49/5/0/0`, `19/27/8/0`, `0/0/32/22`, `1/0/0/53` | `49/5/0/0`, `19/27/8/0`, `0/0/32/22`, `1/0/0/53` | `0` | `0` | 일치 (`[직접 재현]`) |
| `E5` `σ_peak` 군별 표 (`std36` · 6소군 · `all54` · 특이 4런) | `std36 23.9180–49.8283 (36.9108)`, `all54 20.0765–56.2343 (36.8064)` 등 전 행 | 8군+특이 4런 전부 `0.0000 MPa` 일치 (`A2minus`/`A2plus` 소군 보강 메모 `P3-03`) | `0.0000` | `1e-4` | 일치 (`[직접 재현]`) |

---

## 2. 새 P1 · P2 · P3

- **새 P1**: 없음 (`0`건).
- **새 P2**: 없음 (`0`건).
- **새 P3 (3건 — 알려진 한계 · 보고 투명성 메모, 비차단)**:
  1. **`REQ03B-EVAL-P3-01` (`lateral_sensitivity`의 `min_steps = 1` 적용)**:
     - 반례: `SENS_Box2x_A1`은 주 판정 `lateral_reg`에서 `steps_checked = 1 < 3`으로 `N/A`이나, `lateral_sensitivity`는 `min_steps = 1` 기준이라 `post_rows_only` (`0.008885 → met`), `pre_rows_only` (`0.018778 → unmet`), `box_basis` (`0.014624 → unmet`)에 비-`N/A`로 집계됨 (`min_steps = 3` 적용 시 `48/5/1`, `50/3/1`, `49/4/1`).
     - 근거: 사전등록 러너(`REQ03B-RR-P2-04`) 구현과 일치하며 보고 전용 민감도 표이므로 주 판정(`50/3/1`) 및 수치에는 영향 없음 (`[직접 재현]`).
  2. **`REQ03B-EVAL-P3-02` (비분리 22런의 `ledger_reg.reason` 라벨)**:
     - 반례: 완전 분리에 도달하지 않은 22런(`separation_reg.status = "N/A"`)에서도 `ledger_reg.reason`이 `"no_separation"` 대신 `"upstream_single_pbc_bug"`로 표기됨 (`status = "N/A"` 자체는 정확). 보고 해석·수치 영향 없음 (`[직접 재현]`).
  3. **`REQ03B-EVAL-P3-03` (§9 단계 5 `std36` 소군 보강 및 `req03b_aux_zeta0.csv` 옛 열 주의)**:
     - (a) `README.md` §5 표는 `std36` 전체(36런)에 `A2minus` (`n=6`, `40.0820–41.7230`, 중앙 `40.4309 MPa`)·`A2plus` (`n=6`, `23.9180–25.1658`, 중앙 `24.3706 MPa`)를 포함해 정확히 집계했으나 개별 소군 행은 생략함. 1저자 검토·회신 초안 시 함께 제시 권고.
     - (b) `out/registered/req03b_aux_zeta0.csv`는 러너 CSV 포맷상 옛 실행 정의 열(`G_GB_Jm2 = 0.347941 / 0.39588`, `lateral_control_unmet = False`)을 유지함. `README.md`는 이를 쓰지 않고 등록 정의(`unmet = True`, `G_release_from_pe = 0.3858 / 0.5387 J/m²`)만 정확히 보고함 — 추후 참조 시 혼용 주의 (`[원자료 대조]`).

---

## 3. 질문 `E1–E6` 답

- **`E1` (무결성 · 위생 · 결속)**: **통과**. `SHA256SUMS.txt` `268/268` 일치, `out/` `266`파일, `CR=0`, `BOM=0`, 개인/경로/서버 유출 `0`, `RERUN_DONE`·`JOB_FINISHED`·`node_env`·`dt_pin_check`(`echeck_*.txt` 6시행 직접 재산출 `0.00e+00`)·`determinism_check`(2쌍×7파일)·`fixture`(`pbc_corrupt`)·`fixture_no_engpot`(`ok`)·`raw/*/SHA256SUMS`(`56/56`) 전수 일치 (`[직접 재현]`).
- **`E2` (§4 / §9 단계 2 `legacy` 대조)**: **통과**. `--compare-legacy-csv` 독립 실행 `runs=54 missing=0 runs_with_diff=0 fields_with_diff=0` (`all_same=true`) 및 직접 66열×54행(`3,564`칸) 대조 차이 `0` → 12-07 54런과 동일 궤적의 등록 정의 재산출 확정 (`[직접 재현]`).
- **`E3` (§9 단계 3 `lateral_reg` · 민감도)**: **통과**. 56런+2픽스처 `raw/*/lateral_rows.csv`에서 `ratio_bed`, `checked`, `lateral_reg`, 5축 민감도를 독립 재산출해 오차 `0` 일치 (`50 unmet / 3 met / 1 N/A`, 보조 `2 unmet = 0.022581`) (`[직접 재현]`).
- **`E4` (§9 단계 4 `E_eff` · 압축 · 분리 · `AUX_zeta0` · 판독 4종)**: **통과**. 높이 비례 항등식(`1.78e-15`), `E_eff` 3높이, 불변성(`0.0`), `compression_reg`(`0/54`, `0/2`), `separation_reg`(`32/22`, `54/54 upstream_single_pbc_bug`), `AUX_zeta0` `E_release = W_ext − ΔKE − ΔPE` 및 `G_release_from_pe = 0.3858 / 0.5387 J/m²` (`max_err = 6.45e-7`), `readouts_reg` 4시점 전수 일치 (`[직접 재현]`).
- **`E5` (§9 단계 5 강도 집계 · 규약 준수)**: **통과**. `std36`·소군·전 54런·특이 4런 `σ_peak` `0.0000 MPa` 일치. `DEVELOPMENT_DATA_ONLY` 표지, `G_GB_reg = N/A` 한정, `AUX_zeta0` 분리 보고, 요청자 문장 미작성 규약 모두 준수 (`[직접 재현]` · `[원자료 대조]`).
- **`E6` (종합 판정)**: **GO** — 1저자 검토 및 요청자(DFT) 회신 초안 작성 진입 가능(위 세 한정 동반 조건).

---

## 4. 값 열람 범위 · 실행 명령 기록

- **열람한 자료**: `docs/reviews/agy_req03b_eval_request_20261209.md`, `docs/reviews/req03b_rerun_registration_20261209.md`, `docs/data/req03_trackb_rerun_20261209/` 전 269파일, `docs/data/req03_trackb_pellet_20261207/req03_trackB_pellet.csv` (요청서 §E2 허용 범위), `scripts/req03_trackb_pellet_runner.py` (`--compare-legacy-csv` 실행 및 sha256 확인).
- **열지 않은 자료**: `Rint σ` (`verdict_results.json`), `W_ad` 23런 재확정 ③ 판정 지표, 타 리뷰어 판정문.
- **실행 명령**:
  1. `git checkout -B agy/review-req03b_eval-1209 ede572174f2a0cd80604b6babdb61f537a20840b`
  2. `python docs/reviews/agy_req03b_eval_evidence_20261209/verify_req03b_eval.py` (2회 연속 실행, `RUN1 == RUN2` 바이트 동일)
