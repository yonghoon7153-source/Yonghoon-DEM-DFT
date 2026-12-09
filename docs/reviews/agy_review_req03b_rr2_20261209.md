[AGY 독립 리뷰] REQ03B-RR2-1209 — GO
요청: docs/reviews/agy_req03b_rr2_request_20261209.md
독립성 한정: 이번 고침(시험 먼저 · 러너 · 블록 · 등록 v2) 은 agy 실무 창이 작성했고, 앞선 HOLD 판정(REQ03B-RR-1209) 과 본 좁은 재확인은 agy 다른 창(반박 창)이 수행했다(같은 앱 · 서로 다른 창 · 판정 표지 Antigravity · Codex verified 아님 · 원장 표지 agy · 최종 실행 GO 는 1저자 몫).

---

## 1. 결론과 범위

- **판정**: **GO** — **1 단계 `ibb cpu-60` 54+2 재실행 `start` 승인 가능** (최종 발사 GO 는 1저자 몫 · 새 **P1 0건** · **P2 0건** · **P3 3건**; `HOLD` 기준 = 보고 숫자나 주장을 뒤집는 새 P1 만, P3 는 알려진 한계 · 문서 정밀화로 기록).
- **범위 (좁은 재확인 · R1–R8)**: 앞선 HOLD 판정 `REQ03B-RR-1209` (`docs/reviews/agy_review_req03b_rr_20261209.md`) 에서 열린 P1 1건(`REQ03B-RR-P1-01` 안 A) · P2 4건(`P2-01`..`P2-04`) · P3 4건(`P3-01`..`P3-04`) · `SELF-229` · `SELF-230` 의 처분, 그리고 기존 통과 항목(Q1 54/54 기본 모드 바이트 일치 · Q2 동역학 불변 · Q4 횡 QC · Q6 일 · Q8 `dt` 핀) 비회귀 여부 확인. 결과 0건 사전 확인(54+2 본 런 0 · 원격 서버 접속 0).
- **리뷰 핀 및 추론 강도**:
  - **추론 강도**: `xhigh` (1저자 지정).
  - **바탕 핀**: `claude/sdcp-dem-manuscript-si-pqwtv8` @ `afd05b6315a028ad68cbb7a9ecd34b26ff18227c`.
  - **반입한 실무 누적 묶음**: `AGY_HANDOFF-1209_practice_02.zip` (683,797 B · sha256 e9e7cecc1223fe1c01eb5be37f99460763444cbb8edb9a48edf6a206372aecd5 · `SHA256SUMS.txt` 50/50 일치 · 14 패치 `git am --3way` 반입 · `PATCH_IDS.txt` 14/14 전후 일치 · `files/` 34/34 바이트 일치) → 리뷰 핀 끝 커밋 **`a3f579e473052a64c5f76231ee3388f849fa2472`** (`wad-b` 고침 범위 = 패치 0006–0009 `a7a9c6fdd..80badbc0c` 9파일; 패치 0010–0014 는 `wad-b` 파일 무변경 `[직접 재현]`).
- **핵심 확인 요약**:
  - 앞선 P1 (`REQ03B-RR-P1-01` · 상류 `BondBPMRotational::single()` 주기 경계 `minimum_image` 누락) 에 대한 1저자 비준 **안 A** 가 실 고정 `lmp_serial` (sha256 228499ff3f0e7efa6c12d0d0a7026bcd087cb0adb643d4549e89235969e6bb67) 245구 문법 점검 (`with_engpot=True` → `engpot_pbc_corrupt` 차단, `with_engpot=False` → `status="ok"` · `eeff_window="ok"` · `lateral_reg="ok"`), 4입자 주기 경계 `zeta=0` 파단, 245구 `zeta=0` 파단 모두에서 정확히 작동함을 직접 재현했다 (`[직접 재현]`).
  - `REQ03B-RR-P2-01`..`P2-04` · `SELF-229` · `SELF-230` · `P3-01` · `P3-02` · `P3-04` 는 모두 닫혔고, `P3-03` 은 코드·등록이 닫혔으며 `findings.json` 죽은 해시 정정만 공유 기록 규칙에 따라 일요일 Claude 본 반입 몫으로 정상 이월되었다 (`[직접 재현 · 원자료 대조]`).
  - 54/54 기본 모드 `d94c55861` 바이트 일치, 54/54 재실행 모드 5줄 추가 일치, 실 `lmp_serial` 245구 `with_engpot=False` 동역학 3/3 바이트 일치, 실 `lmp_serial` `dt_pin_check` 2종 비트 일치(`fluct_diff = 0.0`)가 모두 비회귀 통과했다 (`[직접 재현]`).

---

## 2. 새 P1 · P2 · P3 목록

> 새 **P1 0건 · P2 0건 · P3 3건**. 아래 P3 3건은 보고 숫자 · 실행 안전 · 맹검 · 비회귀 판정에 영향이 없는 문서 정밀화 및 미세 경계 한계로, `GO` 를 막지 않는다.

| ID | 등급 | 요약 | 근거 표지 |
|---|---|---|---|
| `REQ03B-RR2-P3-01` | **P3** | `pbc_corrupt` 0걸음 판정 문턱의 문서–코드 불일치: 등록 v2 §3-4 L104 · 쪽지 L16 은 `max(engpot) > 1e-6 fJ` · `max(1e-3, 0.05 \|trace_pe\|)` 로 적었으나, 실제 코드(`scripts/req03_trackb_pellet_runner.py:1414-1415`) 는 `> 1e-9` · `max(1e-6, 1e-3 * \|trace_pe\|)` (`1000×`/`50×` 엄격) 사용 | `[직접 재현 · 원자료 대조]` (`S6`) |
| `REQ03B-RR2-P3-02` | **P3** | 등록 v2 §14 L255–261 에 인용된 `test_*` 메서드명 7건이 실제 시험 파일 메서드명과 불일치(실제 대응 시험 6건은 다른 이름으로 존재해 `39/39 OK`), §1 L27–28 의 `engpot` 줄에 Option A 인라인 표지 부재, §11 L208 이 러너 시험 항목(경로 마스킹)을 블록 시험 관찰 줄에 병기 | `[직접 재현 · 원자료 대조]` (`S6`) |
| `REQ03B-RR2-P3-03` | **P3** | 미세 경계 한계 3건: (a) `_sanitize_error` (`L617-624`) 가 `$HOME` 밖 2-세그먼트 POSIX 경로(예: 2단계 경로)를 그대로 남김; (b) 최종 요약 JSON 2건(`req03_trackB_pellet_summary.json` L2045 · `legacy_compare_counts.json` L2116) 은 `.write_text()` 유지; (c) `ibb_block.txt` `watch -n 30` 출력 줄에서 `\"` 미이스케이프로 `$USER` 내부 쌍따옴표 탈락 | `[직접 재현 · 원자료 대조]` (`S3`, `S5`) |

### `REQ03B-RR2-P3-01` — `pbc_corrupt` 0걸음 문턱 문서–코드 불일치
- **위치**: `docs/reviews/req03b_rerun_registration_20261209.md:104`, `docs/collab/agy_to_claude/20261209-0730_req03b-rr-p1-fix-and-v2-block.md:16` vs `scripts/req03_trackb_pellet_runner.py:1414-1415`
- **반례**: 문서 L104 는 `0 걸음 max(engpot) > 1e-6 fJ 또는 |sum(engpot) − trace_pe| > max(1e-3, 0.05 |trace_pe|)` 로 기술하나, 코드는 `step0_max_engpot > 1e-9` 및 `pe_tol = max(1e-6, 1e-3 * abs(trace_pe_step0))` 를 적용한다 (`[직접 재현 · 원자료 대조]`). 가령 0걸음 `max(engpot) = 1e-8 fJ` 인 경우 문서는 정상, 코드는 `pbc_corrupt` 로 판정한다.
- **재현 명령**: `python3 docs/reviews/agy_req03b_rr2_evidence_20261209/verify_req03b_rr2.py` (`[S6]`)
- **기대값 vs 실제값**: 기대 = 문서와 코드 문턱 1:1 일치; 실제 = 코드 `1e-9 / max(1e-6, 1e-3*|pe|)` vs 문서 `1e-6 / max(1e-3, 0.05*|pe|)`.
- **P3 판정 사유**: 실 `lmp_serial` 0걸음 정상값은 `0.0 fJ`, PBC 폭발값은 `1.353e9 fJ` (4입자 `3.191e8 fJ`) 이라 양 문턱 모두 `10^15–10^18` 배 여유로 동일 판정이며, 1단계 54+2 런은 `with_engpot=False` 로 폴백되므로 보고 숫자 · 실행 결과에 영향 없다.

### `REQ03B-RR2-P3-02` — 등록 v2 §14 시험 메서드명 7건 오기 및 §1/§11 세부 문구 불일치
- **위치**: `docs/reviews/req03b_rerun_registration_20261209.md:27-28, 208, 255-261` vs `scripts/test_req03b_rerun_runner.py`, `scripts/test_req03b_rerun_ibb_block.py`
- **반례**: 등록 v2 에 인용된 12개 `test_*` 이름 중 7건이 실제 시험 파일에 존재하지 않는다 (`[직접 재현 · 원자료 대조]`, `S6`):
  - 문서 `test_fixture_rejects_all_zero_and_pbc_corrupt` → 실제 `test_fixture_rejects_pbc_corrupt_and_all_zero_and_exercises_eeff`
  - 문서 `test_failed_fixture_and_run_do_not_leak_abs_paths` → 실제 `test_failed_fixture_and_run_sanitize_abs_paths`
  - 문서 `test_resume_mode_mismatch_stops_closed`, `test_truncated_json_is_not_done_and_reruns` → 실제 `test_mixed_engpot_resume_refused_and_truncated_json_reruns`
  - 문서 `test_lateral_sensitivity_populated_even_on_na` → 실제 `test_na_lateral_still_populates_sensitivity`
  - 문서 `test_separation_reg_ignores_unload_phase` → 실제 `test_separation_reg_restricted_to_load_phase`
  - 문서 `test_dt_pin_check_reports_fluct_diff` → 실제 `test_dt_pin_check_records_fluct_comparison`
  - 덧붙여 §1 L27–28 은 v1 의 `compute bl2 all bond/local dist engpot` 만 남아 있고 Option A `with_engpot=False` (`dist` 단독) 인라인 참조가 없으며, §11 L208 은 블록 시험 관찰 줄에 *"실패 시 절대경로 마스킹 확인"* 을 함께 적었으나 해당 시험은 러너 시험 파일에 있다.
- **재현 명령**: `python3 docs/reviews/agy_req03b_rr2_evidence_20261209/verify_req03b_rr2.py` (`[S6]`)
- **P3 판정 사유**: 실제 대응 시험 6건은 모두 존재해 `39/39 OK` 로 통과하며, 문서 추적성 표기만 맞추면 닫힌다.

### `REQ03B-RR2-P3-03` — `_sanitize_error` 2-세그먼트 경로 · 최종 요약 2건 비원자적 쓰기 · `watch` 쌍따옴표 탈락
- **위치**: `scripts/req03_trackb_pellet_runner.py:617-624, 2045, 2116` · `scripts/make_req03b_rerun_ibb_block.py:197, 276`
- **반례**: (a) `_sanitize_error` 는 `$HOME` · `extra_roots` · Windows 드라이브 역슬래시 경로 · 3-세그먼트 이상 POSIX 경로(`/(?:[^/]+/){2,}`)를 치환하지만, `$HOME` 밖의 2-세그먼트 POSIX 경로는 남긴다 (`p3_03_twoseg_outside_home_remains=True`, `[직접 재현]`, `S3`); (b) `req03_trackB_pellet_summary.json` (L2045) 과 `legacy_compare_counts.json` (L2116) 은 `_write_json_atomic` 대신 `.write_text()` 를 유지한다 (`RERUN_DONE.json` 직전/별도 CLI 라 재개 크래시 위험 없음 · `[원자료 대조]`); (c) `ibb_block.txt` `watch -n 30` 줄의 실제 bash `echo` 출력은 `감시 (30초 간격) = watch -n 30 'squeue -u $USER; bash ~/req03b_rerun_20261209/rr_job.sh status'` 로 `$USER` 주변 쌍따옴표가 빠지나 표준 POSIX 계정명에서 정상 동작한다 (`[직접 재현]`, `S5`).
- **재현 명령**: `python3 docs/reviews/agy_req03b_rr2_evidence_20261209/verify_req03b_rr2.py` (`[S3]`, `[S5]`)

---

## 3. 독립 숫자 교차검증 표 (R1 · R2 · R5 · R6 · R7)

- **방법**: `docs/reviews/agy_req03b_rr2_evidence_20261209/verify_req03b_rr2.py` (리포 단독 `[S1]`–`[S6]` 및 전체 모드 `[S1]`–`[S8]`, 2회 반복 실행 바이트 동일성 확인 · `[직접 재현]`). `E_eff_H_eff` · `lateral_reg` · `E_release_from_pe_fJ` · `G_release_from_pe_Jm2` 는 원 `trace.txt` 와 등록 산술에서 독립 재산출했다.
- **허용폭**: 해시 · 개수 · 논리 · 바이트 일치 = **차이 `0`**; 부동소수 선형 맞춤(`polyfit`) 및 산술 = **`1e-12`**; 요청서 반올림 표기(`1.353e9` · `9.470e10` · `12.235`) = 표시 끝자리 **`±0.5 ULP`**.

| 칸 | 실무 값 (`agy_req03b_rr2_request` / 러너) | 네 값 (`verify_req03b_rr2.py` / 독립 재산출) | 차이 | 허용폭 | 판정 |
|---|---|---|---|---|---|
| `req03_trackb_pellet_runner.py` sha256 | e28abed0f3db94354dd0bd57ee64b8032a8c6a43c3ca2f3ea3bad3e0f5c7a2f4 | e28abed0f3db94354dd0bd57ee64b8032a8c6a43c3ca2f3ea3bad3e0f5c7a2f4 | `0` | `0` | 일치 `[직접 재현]` |
| `make_req03b_rerun_ibb_block.py` sha256 | 804f74828b7dfbac0ac40b046fdc06c45d67e0db4aced9796ea54efc168a1100 | 804f74828b7dfbac0ac40b046fdc06c45d67e0db4aced9796ea54efc168a1100 | `0` | `0` | 일치 `[직접 재현]` |
| `ibb_block.txt` (bytes · md5 · sha256) | `183,444 B` · `f58564667b79148cee689900247f5b54` · 14f0d3ccb2ae56f9042cc8e68d6da2f6887b3e7bba117597c2294f31d8141d0f | 동일 (`183,444 B` · `f5856466...` · `14f0d3cc...`) | `0` | `0` | 일치 `[직접 재현]` |
| `--check` (Windows / WSL) · 시험 3종 (`-W default`) | Win/WSL OK · `39/39` · `11/11` · `6/6` · 경고 `0` (고치기 전 `7` · `4` 실패) | Win `RC=0` · WSL `RC=0` · `39/39` · `11/11` · `6/6` · 경고 `0` (`5969102b1` `7` · `4` 실패) | `0` | `0` | 일치 `[직접 재현]` |
| 실 `lmp_serial` 245구 `with_engpot=True` | `technical_failure` · `engpot_pbc_corrupt` · `step0_max 1.353e9` · `sum 9.470e10` · `pe0 0.0` · `eeff/lat ok` | `technical_failure` · `engpot_pbc_corrupt` · `1.352878448e9` · `9.470149139e10` · `0.0` · `eeff/lat ok` | `0` (4자리 반올림 일치) | `±0.5 ULP` | 일치 `[직접 재현]` |
| 실 `lmp_serial` 245구 `with_engpot=False` (`eeff` · `lat`) | `status=ok` · `n_points=8` · `E_eff_H_eff=12.235 GPa` · `steps_checked=4` · `sens 5/5` | `status=ok` · `n_points=8` · 러너 `12.234725848` · 독립 `12.234725848` (`diff 1.78e-15`) · `steps_checked=4` · `5/5` | `1.78e-15` | `1e-12` / `±0.0005` | 일치 `[직접 재현]` |
| 실 `lmp_serial` 245구 `with_engpot=False` 동역학 대조 | `trace.txt` · `bond.dump` · `pos.dump` `3/3` 바이트 일치 | `trace.txt` (`28,531 B`) · `bond.dump` (`56,289 B`) · `pos.dump` (`9,653 B`) `3/3` 바이트 일치 | `0` | `0` | 일치 `[직접 재현]` |
| 실 `lmp_serial` 4입자 주기 경계 `zeta=0` (`on` vs `off`) | `pe_release_only` · `E_release_from_pe_fJ = W_ext − ΔKE − ΔPE` | `sep=3200` · `on/off` 둘 다 `85.755780355 fJ` (`bitwise_eq=True`, 파단 직전 `trace_pe(3160)=83.655937 fJ` 대비 `+2.51%`) | `0.0` | `0` | 일치 `[직접 재현]` |
| 실 `lmp_serial` 245구 `zeta=0` 완전 파단 (`with_engpot=False`) | `pe_release_only` · `upstream_single_pbc_bug` | `sep=200` · `E_rel=7388.708110 fJ` · `G_rel=0.186160 J/m²` · `W_ext−ΔKE−ΔPE` 대조 `diff=0.0` | `0.0` | `1e-12` | 일치 `[직접 재현]` |
| 실 `lmp_serial` L12 `dt_pin_check` (`flat_punch` · `bpm_E_over_d`) | `dt_us` 비트 일치 · `fluct_diff` / `fluct_bitwise_equal` 기록 | `flat_punch`: `dt_same=True`, `fluct=4.691046e-4`, `diff=0.0`, `exact=True`, `leaks=[]`; `bpm_E_over_d`: `dt_same=True`, `fluct=4.603193e-4`, `diff=0.0`, `exact=True`, `leaks=[]` | `0.0` | `0` | 일치 `[직접 재현]` |
| 54런 기본 모드 vs `d94c55861` (ZIP 실 기하 4종만) | `deck=54/54` · `data=54/54` · `argv=54/54` | `deck=54/54` · `data=54/54` · `argv=54/54` | `0` | `0` | 일치 `[직접 재현]` |
| 54런 재실행 모드 (`with_engpot=True/False`) 5줄 대조 | `54/54` 5줄 + `-log log.lammps` + `-in in.pellet` 만 차이 | `rr_on=54/54` · `rr_off=54/54` | `0` | `0` | 일치 `[직접 재현]` |

---

## 4. 질문 R1–R8 항목별 답

### R1. `REQ03B-RR-P1-01` 안 A · 실 `lmp_serial` 재현
- **실 `lmp_serial` 245구 문법 점검**: `with_engpot=True` 는 0걸음 `engpot_step0_max_fJ = 1.352878e9 fJ`, `engpot_step0_sum_fJ = 9.470149e10 fJ`, `trace_pe_step0_fJ = 0.0` 을 검출해 **`status = "technical_failure"`, `reason = "engpot_pbc_corrupt"`, `engpot_status = "pbc_corrupt"`** 로 fail-closed 차단한다 (`eeff_window_status = "ok"`, `lateral_reg_status = "ok"`). 이어 `with_engpot=False` (`fixture_no_engpot`) 는 **`status = "ok"`, `engpot_status = "missing"`, `eeff_window_status = "ok"` (`n_points = 8`, `E_eff_H_eff = 12.234725848 GPa`, 원 `trace.txt` 독립 재산출 차 `1.776e-15`), `lateral_reg_status = "ok"` (`steps_checked = 4`), `lateral_sensitivity` 5키 채움** 으로 통과한다 (`[직접 재현]`, `S8`).
- **`_main_rerun` Q3 자동 폴백 및 `ledger_reg` (`pe_release_only`)**: `_main_rerun` (L1919–1932) 이 `fx.get("engpot_status") == "pbc_corrupt"` 시 `fixture_no_engpot` 통과 후 `with_engpot = False`, `engpot_omitted_reason = "upstream_single_pbc_bug"` 를 54+2 전 스펙과 `RERUN_DONE.json` 에 전달함을 확인했다 (`[직접 재현 · 원자료 대조]`, `S1`). 실 `lmp_serial` 4입자 2결합(내부 + x-PBC, `zeta=0`) 파단에서는 `with_engpot=True` (`pbc_corrupt`) 와 `with_engpot=False` (`upstream_single_pbc_bug`) 모두 `G_GB_reg_Jm2 = None`, `ledger_reg.status = "pe_release_only"` 로 **`E_release_from_pe_fJ = 85.755780355 fJ` (양쪽 비트 동일, 파단 직전 20걸음 `trace_pe(3160) = 83.655937 fJ` 대비 `+2.51%`, `10^8 fJ` PBC 폭발 완전 차단)** 를 산출했고, 245구 `zeta=0` 완전 파단에서도 `sep = 200`, `E_release_from_pe_fJ = 7388.708110 fJ`, `G_release_from_pe_Jm2 = 0.186160 J/m²` (`W_ext − ΔKE − ΔPE` 독립 대조 차 `0.0`) 를 확인했다 (`[직접 재현]`, `S8`).

### R2. `REQ03B-RR-P2-01` · `SELF-229` · 변이 `M6`
- `run_grammar_fixture` (L1810–1817) 에 대해 독립 합성 가짜 LAMMPS 로 6종 실패 모드(`all_zero`, `pbc_corrupt`, `nonfinite`, `missing`, `eeff_window_na`, `lateral_reg_na`) 를 모두 직접 주입한 결과 **6/6 전부 `status = "technical_failure"`** (`engpot_all_zero`, `engpot_pbc_corrupt`, `engpot_nonfinite`, `engpot_missing`, `eeff_window_N/A`, `lateral_reg_N/A`) 로 거부된다 (`[직접 재현]`, `S2`).
- 변이 **`M6`** (`elif with_engpot and res["engpot_status"] != "ok":` 를 구 코드 `in ("missing", "nonfinite")` 로 되돌림) 을 임시 사본에서 실행한 결과 `test_req03b_rerun_runner.py --selftest` 가 **`rc = 1, FAILED (failures=1)`** 로 실패해 `M6` 가 이제 시험에서 확실히 잡힌다 (`[직접 재현]`, `S2`).

### R3. `REQ03B-RR-P2-02` 경로 유출 차단
- `run_single_pellet_arm` (L1009–1010) 과 `run_dt_energy_precheck` (L514–516) 가 재실행/`keep_dir` 모드에서 상대경로 `-in in.pellet` / `-in in_dt_{div}.lmp` 를 사용하고, 실패 시 `_sanitize_error` (L617–624) 가 `grammar_fixture_result.json` 및 `*.failed.json` 의 `$HOME` · `out_dir` · 3-세그먼트 이상 POSIX 절대경로를 `<PATH>` 로 치환함을 확인했다 (`[직접 재현]`, `S1`, `S3`). 실 `lmp_serial` `run_dt_energy_precheck` (`_dt_precheck_flat_punch`, `_dt_precheck_bpm_E_over_d`, `_dt_precheck_fixture`) 의 모든 생성 파일에서도 절대경로 유출이 **0건** 이다 (`[직접 재현]`, `S8`).
- `do_bundle` (`make_req03b_rerun_ibb_block.py:288-294`) 이 `fixture*/raw` 원 로그·덤프를 제외하고 `grammar_fixture_result.json` · `registered/*.json` · `SHA256SUMS` · `lateral_rows.csv` 만 묶음을 확인했다 (`[직접 재현]`, `S1`, `S5`). (`$HOME` 밖 2-세그먼트 경로의 미세 한계만 `REQ03B-RR2-P3-03` 으로 기록.)

### R4. `REQ03B-RR-P2-03` 재개 안전 · 원자적 쓰기
- 부분 완료된 결과 폴더에서 **`engpot` (`--no-engpot`) · `vz_lin_height` (`H_free`) · `ctrl_volume` (`bed`)** 세 축 각각을 바꿔 재개한 결과 **3/3 모두 `rc = 2`, `RERUN STOP code=resume_mode_mismatch`** 로 fail-closed 중단했다 (`[직접 재현]`, `S3`).
- 주 `<rid>.json` 과 `registered/<rid>.json` 을 동시에 반쯤 잘린 문자열(`{truncated`)로 훼손한 뒤 동일 모드로 재개한 결과 `_done()` 이 둘 다 거부하고 재실행해 `rc = 0, n_main_done = 5` 로 정상 복구했으며, `_write_json_atomic` 임시 파일 잔존도 **0건** 이다 (`[직접 재현]`, `S3`). (최종 요약 JSON 2건의 `.write_text()` 유지는 `REQ03B-RR2-P3-03` 에 기록.)

### R5. `REQ03B-RR-P2-04` · `P3-02` · `P3-03`
- `registered_lateral_qc` (L711–741) 가 `steps_checked < min_steps` 및 `nonfinite_ratio` 로 주 판정이 `N/A` 일 때도 **`lateral_sensitivity` 5키 (`box_basis`, `floor_1MPa`, `floor_3MPa`, `post_rows_only`, `pre_rows_only`)** 를 모두 채워 반환함을 확인했다 (`eeff_window_na` 시 `{}` 는 창 미정의라 정상 · `[직접 재현]`, `S4`).
- `separation_reg` (L1424) 에 `step <= n_steps` 가드가 들어가 제하 구간 분리를 배제함이 코드와 단위 시험(`test_separation_reg_restricted_to_load_phase`)으로 확인됐다 (`[직접 재현 · 원자료 대조]`, `S1`).
- `dt_pin_check.json` (L1907–1915) 에 `fluct_diff` · `fluct_bitwise_equal` (보고 전용) 이 추가됐고, 실 `lmp_serial` + `go_s101_L12.json` 에서 `flat_punch` · `bpm_E_over_d` 모두 `dt_same = True`, `fluct_diff = 0.0`, `exact = True` 로 확인됐다 (`[직접 재현]`, `S1`).

### R6. `REQ03B-RR-P3-01` · `SELF-230` · `ibb_block.txt`
- `ibb_block.txt` (183,444 B · md5 `f58564667b79148cee689900247f5b54` · sha256 14f0d3ccb2ae56f9042cc8e68d6da2f6887b3e7bba117597c2294f31d8141d0f) 에서 `sinfo -p cpu` fail-closed · `watch -n 30` 감시 줄 · `do_bundle` 의 `fixture_no_engpot/` 포함 및 원 로그/덤프 제외 · `do_status` 의 §8 항목(`dt_pin_check`, `fixture`/`fixture_no_engpot`, `SHA256SUMS` 수, `legacy_compare_counts`) 요약 · `do_job` 의 `chk_code` / `-h` BPM / `node_env.json` (실 `lmp_serial` `ldd` 6개 soname 전부 `any_slash = False`) · Windows 및 WSL Linux 양쪽 `--check` (`RC = 0`, 경고 0) 이 모두 정상 확인됐다 (`[직접 재현]`, `S1`, `S5`, `S7`). (`watch` 내 `$USER` 쌍따옴표 탈락만 `REQ03B-RR2-P3-03` 기록.)

### R7. 비회귀 — 54/54 기본 모드 & 동역학 불변
- `AGY_REQ03B-TRACES-1208.zip` 의 실 기하 캐시 4종만 사용해(12-07 값 열람 0) 54런 전체를 `d94c55861` 과 대조한 결과, 기본 모드 **`deck = 54/54`, `data = 54/54`, `argv = 54/54` 바이트 완전 일치**, 재실행 모드(`with_engpot=True/False`) **`54/54` 기록 줄 5개 + `-log log.lammps` + `-in in.pellet` 만 차이** 가 유지된다 (`[직접 재현]`, `S7`).
- 실 `lmp_serial` 245구 `with_engpot=False` 2,000걸음 런에서 기록 줄 5개 유/무 대조 결과 `trace.txt` (28,531 B) · `bond.dump` (56,289 B) · `pos.dump` (9,653 B) **3/3 바이트 완전 일치** 가 유지된다 (`[직접 재현]`, `S8`).

### R8. 등록 v2 문서 정합 · 공개 리포 위생 · 최종 GO 판정
- `docs/reviews/req03b_rerun_registration_20261209.md` v2 (§1–§14) 는 안 A 폴백 · 고정 2 MPa 유지 · `8.333 GPa` 절벽 및 `3–7` 정정 · §3-2 전칭 한정 · §4 L148 오기 정정 · §11 블록 사양 · §12 미확인 3항목 보강이 코드·블록과 큰 틀에서 일관되며, 대상 8개 파일 전체에서 `CR = 0`, 공개 리포 위생 위반 **0건** 을 확인했다 (`[직접 재현 · 원자료 대조]`, `S6`).
- 문서 정밀화 2건(`REQ03B-RR2-P3-01` `pbc_corrupt` 문턱 수치 · `REQ03B-RR2-P3-02` §14 시험명 7건)은 모두 P3 수준이며, 1단계 `ibb` 실행 GO 를 막을 새 P1/P2 는 **0건** 이므로 **`GO`** 판정한다.

---

## 5. 앞 회차 항목 상태 (닫힘 · 부분 · 열림) 및 닫지 않은 것

| 앞 회차 항목 | 등급 | 상태 | 근거 |
|---|---|---|---|
| `REQ03B-RR-P1-01` | P1 (HOLD) | **닫힘** *(안 A · 사전 검증 범위)* | 실 `lmp_serial` 245구 `pbc_corrupt` 차단 + `fixture_no_engpot` 통과 + 4입자/245구 `zeta=0` `pe_release_only` 직접 검증 (`[직접 재현]`, `S8`) |
| `REQ03B-RR-P2-01` · `SELF-229` | P2 | **닫힘** | 6종 문법 점검 거부 · `M6` 검출 · 실 `lmp_serial` `eeff_window=ok` (8점) / `lateral_reg=ok` (4걸음) (`[직접 재현]`, `S2`, `S8`) |
| `REQ03B-RR-P2-02` | P2 | **닫힘** | 재실행/keep_dir 상대 `-in` · `_sanitize_error` · `do_bundle` 원 로그 제외 · 실 `_dt_precheck_*` `path_leaks=[]` (`[직접 재현]`, `S3`, `S5`, `S8`) |
| `REQ03B-RR-P2-03` | P2 | **닫힘** | 3축 `resume_mode_mismatch` (`rc=2`) · truncated 주/registered JSON 재실행 · `_write_json_atomic` (`[직접 재현]`, `S3`) |
| `REQ03B-RR-P2-04` | P2 | **닫힘** *(고정 2 MPa 한계 유지)* | `N/A` 시 `lateral_sensitivity` 5키 채움 · 등록 §3-2 `3–7` 및 `8.333 GPa` 절벽 명시 (`[직접 재현 · 원자료 대조]`, `S4`) |
| `REQ03B-RR-P3-01` · `SELF-230` | P3 | **닫힘** | `sinfo` · `watch -n 30` · `fixture_no_engpot/` · `do_status` · `do_job` (`chk_code`/`-h`/`node_env.json`) · Win/WSL `--check` 2/2 (`[직접 재현]`, `S1`, `S5`) |
| `REQ03B-RR-P3-02` | P3 | **닫힘** | `separation_reg` `step <= n_steps` 가드 · 등록 §3-2/§4/§12 정정 (`[직접 재현 · 원자료 대조]`, `S1`) |
| `REQ03B-RR-P3-03` | P3 | **부분** *(코드·등록 닫힘 / 원장 이월)* | `fluct_diff`/`fluct_bitwise_equal` 구현 및 실 `lmp_serial` 확인 · 등록 §12 보강 완료; `findings.json` 죽은 해시 정정은 일요일 Claude 본 반입 몫 (`[직접 재현 · 원자료 대조]`) |
| `REQ03B-RR-P3-04` | P3 | **닫힘** | `39/39` · `11/11` · `6/6` · `-W default` `ResourceWarning` 0 · 고치기 전 `7`/`4` 실패 재현 (`[직접 재현]`, `S1`) |

**닫지 않은 것 (범위 밖)**: (1) 1저자의 최종 실행 GO 및 `ibb` 실 서버 54+2 런 실행 · 결과 판독, (2) `RQ3BX-P101..P302` · `REQ3-03` · `REQ3-06` 의 실행 뒤 원장 종결 및 `findings.json` 죽은 해시 정정(일요일 Claude), (3) 2단계 동역학 고침 옵션(`--vz-lin-height H_free`, `--ctrl-volume bed`) 의 실 LAMMPS 물리 검증, (4) `AGY_HANDOFF-1209_practice_02.zip` 내 다른 트랙 패치(코팅 3A-0/3A-1 · Wave 1F v2 · 미열람).

---

## 6. 값 열람 범위 기록 (맹검 준수 확인)

- **열람 · 사용**: `docs/reviews/agy_req03b_rr2_request_20261209.md`, `docs/reviews/agy_review_req03b_rr_20261209.md`, `docs/reviews/req03b_rerun_registration_20261209.md`, `docs/collab/agy_to_claude/20261209-0730_req03b-rr-p1-fix-and-v2-block.md`, `docs/collab/agy_to_claude/20261209-0712_intake-req03b-rr-and-w1e-rii.md`, `scripts/req03_trackb_pellet_runner.py`, `scripts/make_req03b_rerun_ibb_block.py`, `scripts/test_req03b_rerun_runner.py`, `scripts/test_req03b_rerun_ibb_block.py`, `docs/reviews/req03b_rerun_20261209/ibb_block.txt`, `docs/data/req03_trackb_pellet_20261207/dt_energy_precheck.json` (`chosen.dt_us`/`div`/`fluct` 핀만), `AGY_REQ03B-TRACES-1208.zip` 안 **기하 캐시 4종만** (`pellet_54/geometries/go_s{101,202,303}_L12.json`, `go_s101_L24.json`), 로컬 고정 `lmp_serial` (sha256 228499ff3f0e7efa6c12d0d0a7026bcd087cb0adb643d4549e89235969e6bb67 · 245구 문법 점검/4입자/245구 `zeta=0`/`dt` 핀 검증만 · 54런 미실행).
- **미열람**: 12-07 54런의 팔별 강도 · 에너지 · `E_eff` · `nu_eff` · 요약 중앙값 · 쌍 비 · `docs/data/req03_trackb_pellet_20261207/README.md` · `req03_trackB_pellet.csv`, `W_ad` 23런 재확정 ③ 판정 지표, Rint σ (`verdict_results.json`), 타 리뷰어 판정문, 같은 ZIP 내 타 트랙 파일(코팅 3A-0/3A-1 · Wave 1F v2). 원격 서버 접속 및 잡 발사/취소 0회.

---

## 7. 실행한 명령 및 증거 파일

### 실행한 명령 (로컬 전용 · 원격 서버 접속 0회 · 54+2 본 런 0회)
```bash
# 1. 실무 누적 ZIP 검증 및 14패치 로컬 반입 (PATCH_IDS 14/14 · files 34/34 일치)
git checkout -B agy/review-req03b-rr2-1209 afd05b6315a028ad68cbb7a9ecd34b26ff18227c
git am --3way patches/0001-*.patch ... patches/0014-*.patch

# 2. Windows · WSL --check 및 -W default 단위 시험 3종
python scripts/make_req03b_rerun_ibb_block.py --check
python3 -W default scripts/make_req03b_rerun_ibb_block.py --check
python3 -W default scripts/test_req03b_rerun_runner.py --selftest
python3 -W default scripts/test_req03b_rerun_ibb_block.py --selftest
python3 -W default scripts/test_req03_trackb.py

# 3. 독립 검증 스크립트 (리포 단독 2회 · 전체 모드 2회 — RUN1 == RUN2 바이트 동일 확인)
python3 docs/reviews/agy_req03b_rr2_evidence_20261209/verify_req03b_rr2.py
python3 docs/reviews/agy_req03b_rr2_evidence_20261209/verify_req03b_rr2.py \
  --traces-zip <AGY_REQ03B-TRACES-1208.zip> --lmp <lmp_serial>
```

### 증거 파일 (`docs/reviews/agy_req03b_rr2_evidence_20261209/`)
- `verify_req03b_rr2.py` (리포 단독 `[S1]`–`[S6]` 및 전체 모드 `[S1]`–`[S8]` 결정적 독립 검증 · sha256 649a7fa16de7b9296991fb05f5352ea9c639be2036082d10036e38b6bd221e37)
- `verify_req03b_rr2_repo_output.txt` (리포 단독 모드 `RUN1 == RUN2` 바이트 고정 원 출력 · sha256 f425c83bc8510ee4781241d02279f3c622ff6f1c8099265c9629ba12601cedbd)
- `verify_req03b_rr2_full_output.txt` (전체 모드 `RUN1 == RUN2` 바이트 고정 원 출력 · sha256 7255110083f1f8afa6224c2f8be88bca5e27f8b816acda8e9dfae272d9ded1f2)
