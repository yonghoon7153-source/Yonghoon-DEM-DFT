# 수영 3D Wave 1H (12c ↔ 14c 정련 · 두 시드) — 회수 · 등록 평가 봉인 (12-17)

> **표지**: `DEVELOPMENT_DATA_ONLY / WAVE1H_M3_12C14C_CONV_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `contact_area_role: diagnostic_only` · `window_rule: own_window_each_arm`.
> **판정 (등록 평가기 그대로)**: 기계 **`SCIENTIFIC_HOLD`** · 수송 **`GO`** · `both_go = false` · `next_step = stop_report_to_first_author`.  등록 §3-1 의 '수송 `GO` · `GO` 이고 기계 `SCIENTIFIC_HOLD`' 줄 = **멈춤** (기계 · 수송 둘 다 `GO` 필수).  원인은 시드 `s202` 의 기계 관문 하나 (`Δf_AM`) 다.  기술 결함 0.
> **등록**: `docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md` (§3 판정 · §8-A A-10 = v0.7 평가) · 도구 `scripts/suyoung_3d_wave1h.py` v0.7 (sha256 `fcfa559fead96bd88b6beea67652a695c54a4f2063683b0c546976b6dbe99654`) · 평가 블록 4 = Codex W1H-V08-RECHECK-1217 GO (`docs/reviews/codex_review_w1h_v08_recheck_20261217.md`) + 1저자 GO (12-17 · 처분 `docs/reviews/rebuttal_w1h_v08_disposition_20261217.md` §4).

## 1. 출처

- **GPU 팔 (12-15 발사 · 잠긴 생산자)**: 잡 412123 (h1 = `w1h_m3_mu25_v0025_14c_s101`) · 412124 (h2 = `w1h_m3_mu25_v0025_14c_s202`) · 완료 표지 둘 (`done/`).
- **CPU 단계 v0.7 (12-17 · run id `w1h7_20261217T050233Z`)**: 418730 r101 · 418731 r202 · 418732 t16 h1 · 418733 t16 h2 — 제출 14:02:33 KST · 모두 `COMPLETED 0:0` (경과 04:15:57 · 03:43:11 · 06:40:53 · 05:59:18) · `.out` 끝 표지 `TASK=… RC=0` 넷.  같은 블록이 v0.1 보류 잡 412127 · 412128 · 412129 를 취소했다 (`return_420783/post_v07/cancelled_v01_held.txt`).
- **평가 (블록 4)**: 제출 전 읽기 전용 점검 (1저자 12-17 20:3x · 잡 목록 4 행 · 칸 이상 0 · 평가 행 0 · 끝난 단계 `RC=0` 한 줄씩 · 도는 단계 큐 1) = 기대와 같음 → 잡 420783 `w1h7_eval` (제출 21:06:40 KST · 네 단계가 이미 끝나 의존 없음) · `COMPLETED 0:0` · 28 s · `TASK=eval RC=0`.
- **입력 핀**: 평가 기록 `adopted_tools` = Wave 1H 도구 `fcfa559f…` · 동결 Wave 1G 도구 `2ed364ec…` · 잠긴 생산자 셋 (`suyoung_3d_am_benchmark.py` `76d0cf3a…` · `suyoung_3d_stage4_dev.py` `3556aa8f…` · `additives.py` `e2278250…`) · 계획 sha256 `9854bf4d…` · `tool_pins_ok: true` · `check_scope: FULL` · `run_stamp_scope: THIS_RUN` · manifest 7 줄 (`w1h_manifest_v07.sha256`).
- **회수 묶음**: `w1h_return_v07.tgz` · sha256 `95b47e28e0b52c45dce5ad8f08e8b46c3eeff880cf7256303ad1efc109ddb5a5` · 121,714 B · 멤버 78 (파일 68 = 결과 67 + `SHA256SUMS.txt` · 디렉터리 10 · 빈 `failed/old` 는 git 에 남지 않음) · 안쪽 `SHA256SUMS.txt` 67/67 같음 · 서버 `W1H_V07_COLLECT_OK` 줄과의 대조 = [대기 · 1저자 붙임 전].  상태 파일 (`.npz`) 은 계산 서버에만 있다 — 팔 영수증의 `state_npz_sha256` 가 지문이다.

## 2. 판정 (`return_420783/post_v07/eval_w1h.json`)

| 시드 | 짝 | ΔΦ `phi_deformed_j_load` (< 0.01) | Δf_AM `f_am_top_hold_end` (< 0.05) | rel τ²_geom16 (< 10 %) | 기계 | 수송 |
|---|---|---:|---:|---:|---|---|
| s101 | G1 12c ↔ H1 14c | 0.00498 | 0.0020 | 3.037 % (5.1000 → 4.9451) | GO | GO |
| s202 | G3 12c ↔ H2 14c | 0.00315 | **0.0581** | 2.523 % (3.9024 → 3.8040) | **SCIENTIFIC_HOLD** | GO |
| 종합 (두 시드 엄격 AND) | | | | | **SCIENTIFIC_HOLD** | **GO** |

- 사유 원문: 기계 `s202:d_f_am` · 수송 없음 · 기술 없음.  완결 구분 r101 · h1 · r202 · h2 모두 `PASS` · `npz_checked` 넷 true · 재사용 결속 (12c 둘) `OK` · 탈압 FV = 보고 전용 OK 넷 · `numbers_withheld: false`.
- 기계 관문의 나머지 = 평가기 사유 없음.  기록에서 확인한 것: 짝 압력 차 (분모 0.30 GPa) 최대 s101 0.067 % · s202 0.91 % (< 10 %) · 목표압 4 값 편차 최대 5.91 % (s101 14c `p_top_hold_last25` · < 15 %) · 같은 `pack_sha256` (s101 `60db4631…` · s202 `99f8d360…` · 두 시드 다름).
- **우리 검산 (입력 값으로 손 계산 · 평가기와 같음)**: 12c 값 = Wave 1G 봉인 영수증 (`docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783/out_wave1g/`) · 14c 값 = 이 묶음 `out_w1h/`.
  - s101: f_AM 0.8098 → 0.8078 (0.0020) · Φ 0.74861 → 0.75359 (0.00498) · τ² 5.100015 → 4.945148 (rel 0.030366).
  - s202: f_AM 0.5300 → 0.5881 (**0.0581**) · Φ 0.77861 → 0.78176 (0.00315) · τ² 3.902409 → 3.803968 (rel 0.025226).
  - 12c τ² 값 = Wave 1G Stage 1 의 G1 5.1000 · G3 3.9024 와 같다 (재사용 결속).
- **관찰 (판정 아님 · 이 격자 사다리 한정)**:
  - 수송 상대차는 Wave 1G (10c ↔ 12c) 8.734 % · 12.339 % → 이번 (12c ↔ 14c) 3.037 % · 2.523 % · ΔΦ 는 0.00781 · 0.01080 → 0.00498 · 0.00315 로 두 시드 모두 줄었다.
  - s202 의 f_AM 은 10c 0.5318 → 12c 0.5300 → 14c 0.5881 로 14c 에서만 크게 바뀌었다 (s101 은 12c → 14c 0.0020).  원인은 이 평가로 가를 수 없다 [미확인].
  - 이것은 연속체 수렴의 증거가 아니다 (등록 §3-3 '하지 않는 것').

## 3. 위생 · 봉인 방식

- 서버 위생 = `HYGIENE_OK` (위반 0 · `return_420783/post_v07/hygiene_w1h_v07.json`).  리포 반입 전 우리 재검사 = 홈 경로 · 계정 · 계산 서버 별칭 · 주소 · GPU UUID · 노드 이름 칸 0.
- 리포 사본 = 받은 파일 67 개 그대로 (가림 없음) · `return_420783/SHA256SUMS.txt` = 서버가 만든 해시 그대로 (리포 사본에서 67/67 같음).
- 금지 문구 검사: 팔 영수증 `return_420783/out_w1h/w1h_m3_mu25_v0025_14c_s202.json` 의 한 칸 (`trace[133].max_vam_over_vw` = 1.1232 · 추적 진단 칸) 이 철회값 문자열 (`CL-33`) 과 우연히 같다 → 파일은 고치지 않고 `docs/reviews/claims.json` 의 그 금지 항목 `allowed_in` 에 정확한 경로 하나를 더했다 (Wave 1F 영수증과 같은 처리).
- 결과 열람: 이 묶음을 받은 뒤 공개 평가 기록 (`eval_w1h.json`) 을 먼저 열었다 (등록 §8-A A-1 · A-6).  그 전에 14c 비교 수치를 본 일 = 0 건.

## 4. 다음 (등록 §3-3 · 결과 전 고정)

- **`SCIENTIFIC_HOLD` (기계만 HOLD 여도)** = 봉인 · 멈춤 · 1저자 보고.  1저자가 고를 것 (등록이 정하지 않음): 예) *"3D 수송 `τ²` 의 격자 정련 = `14c` 까지 두 시드 동시 충족 미확인"* 으로 적고 3D 수송을 개발 자료로만 쓰기.
- **하지 않는 것**: `16c` · 문턱 완화 · 새 시드 · 자동 분해 · 시드 평균 · GO 결론 문장 (§3-3 GO 줄) 쓰기.
- **처분 = ✅ 1저자 12-17 22:30 KST *"다 권고대로"*** (진행 기록 12-17 밤 줄):
  - **Q1 문구**: *"3D `12c ↔ 14c` 정련 = 등록 종합 `SCIENTIFIC_HOLD` (기계 · s202 `Δf_AM` 0.058).  수송 관문은 두 시드 모두 통과 (3.0 · 2.5 %) 했으나, 등록은 둘 다 `GO` 를 요구한다."*  3D 결과 (수송 `τ²` 포함) = 개발 자료로만.  "수송 수렴 확인" · "3D 격자 수렴 확인" 은 쓰지 않는다.  등록 예시 문장 (`τ²` … 미확인) 은 이번 결과와 맞지 않아 쓰지 않는다.
  - **Q2 다음**: 여기서 멈춤 — GPU 0 · `16c` · 새 시드 · 문턱 완화 · 자동 분해 없음.  s202 `f_AM` 원인 진단은 지금 열지 않는다 (등록상 1저자 GO 로만 · 3D 기계 값이 수영 인계 · 논문에 필요해질 때 새 등록 · 결과 본 뒤 설계 표지).  계산 서버의 `12c` · `14c` 상태 파일 (`.npz`) 은 지우지 않고 둔다 (나중 진단을 CPU 만으로 열 수 있게 · [추정]).
  - **Q3**: 이 봉인 결과를 Codex 한 창 반박에 보낸다 (요청 `W1H-SEAL-1217` · 코팅 요청과 따로).
