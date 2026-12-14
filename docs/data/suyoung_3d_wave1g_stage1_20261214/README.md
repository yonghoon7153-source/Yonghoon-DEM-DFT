# 수영 3D Wave 1G Stage 1 (10c ↔ 12c 정련 · 두 시드) — 회수 · 등록 평가 봉인 (12-14)

> **표지**: `DEVELOPMENT_DATA_ONLY / WAVE1G_M3_10C12C_CONV_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `contact_area_role: diagnostic_only`.
> **판정 (등록 평가기 그대로)**: 기계 **`SCIENTIFIC_HOLD`** · 수송 **`SCIENTIFIC_HOLD`** · `stage2_eligible = false`.  원인은 시드 `s202` 하나다 (아래 §2).  기술 결함 0 · G0 증거 오류 0.
> **등록**: `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/preregistration_draft.md` (v2.2 · Codex W1G-PREREG3-1211 GO) · 도구 `scripts/suyoung_3d_wave1g.py` (sha256 `2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a` · Codex W1G-TOOLS5-1213 GO) · 실행기 `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/w1g_run.sh`.

## 1. 출처
- **Stage 1 런**: ibb GPU 잡 `406783` (`w1g_s1`) · `sacct` `COMPLETED 0:0` · 경과 `20:35:27` · 끝 12-14 09:40:28 KST · 실행기 `STATUS done=3 receipts=3` (실패 · 미실행 없음) · 새 팔 셋 = G1 `w1g_m3_mu25_v0025_12c_s101` · G2 `w1g_m3_mu25_v0025_10c_s202` · G3 `w1g_m3_mu25_v0025_12c_s202` · G0 = Wave 1F 봉인 `w1f_m3_mu25_v0025_10c_s101` 읽기 전용 재사용.
- **등록 묶기 거부**: 실행기 `bundle` = `BUNDLE_REFUSED_HYGIENE` (위반 12 = 팔 JSON 3 · 팔 로그 3 × 트리 · 멤버).  팔 JSON 의 `save_state_path` 와 팔 로그에 개인 홈 절대 경로가 1 곳씩 들어갔다.  원인 = 투입 때 `RUN_DIR` 를 절대 경로로 줘서 `OUT_DIR` 가 절대 경로가 됨 (Wave 1F 는 상대 경로였다).  → 원장 새 항목 (§5).
- **후처리 (등록 평가 단계 · ibb CPU · 1저자 12-14 *"돌리자"*)**: 이 컨테이너 메모리 (15 GB) 가 RAM 관문 (10c ≥ 16 GiB · 12c ≥ 32 GiB) 아래라 ibb CPU 에서 돌렸다.  잡 `407913` g0ev (`BUILD_G0_EVIDENCE` · 11:05) · `407914` g1 / `407915` g2 / `407916` g3 (`RUN_TAU2_16 --state load --run-c1r` · 14:34 · 12:18 · 14:12) · `407917` eval (조립 → `EVAL_STAGE1` · afterok 넷 · 14:34:51) — 다섯 모두 `RC=0` (`return_406783/post_stage1/logs/`).
- **입력 핀 (블록이 투입 전 대조)**: 도구 `2ed364ec…` · G0 원 영수증 `496f5f2c…` · G0 16 위치 집계 `1c00450f…` · G0 상태 파일 `0d6edd8d…` (520,283,381 B).  ibb `code/` 에 없던 봉인 파일 둘 (G0 영수증 · 집계) 은 1저자가 Wave 1F 원 출력 복사 · GitHub raw 로 넣었고 핀이 맞았다.
- **회수 묶음**: `w1g_post_stage1.tgz` · sha256 `0027e843b5847ef01220dea96f922e110e9ed0db5a41d7f96cfae20f614e3069` · 259,237 B · 멤버 30 (파일 27) · 상태 파일 (`.npz`) 은 ibb 에만 있다 — 팔 JSON 의 `state_npz_sha256` 가 그 지문이다.

## 2. 판정 (`return_406783/post_stage1/eval_stage1.json`)

| 시드 | 비교 | dφ (문턱 < 0.01) | rel τ²_geom16 (문턱 < 10 %) | 기계 | 수송 |
|---|---|---:|---:|---|---|
| s101 | G0 10c → G1 12c | 0.00781 | 8.734 % | GO | GO |
| s202 | G2 10c → G3 12c | **0.01080** | **12.339 %** | **SCIENTIFIC_HOLD** | **SCIENTIFIC_HOLD** |
| 종합 (두 시드 모두 통과해야 GO) | | | | **SCIENTIFIC_HOLD** | **SCIENTIFIC_HOLD** |

- 완결 구분 g0–g3 모두 `PASS` · 탈압 FV 상태 = 보고 전용 OK · `tech_reasons` 0 · `g0_evidence_errors` 0.
- 사유 원문: 기계 `s202:d_phi=0.010800>=0.01` · 수송 `s202:rel_tau2_geom16=0.123393>=0.1`.
- **우리 검산 (입력 값으로 손 계산 · 같음)**: τ²_geom16 = G0 5.5881 → G1 5.1000 (rel 0.08734) · G2 4.4517 → G3 3.9024 (rel 0.12339) · φ (load) = 0.7408 → 0.74861 (dφ 0.00781) · 0.76781 → 0.77861 (dφ 0.0108).  G0 값 = 봉인 `docs/data/suyoung_3d_wave1f_20261211/tau2_geom16_all8.json` · `docs/data/suyoung_3d_wave1f_20261211/return_402802/out/w1f_m3_mu25_v0025_10c_s101.json`.
- **관찰 (판정 아님)**: 두 시드 모두 12c 에서 τ² 가 줄고 φ 가 올랐다 (같은 방향).  Wave 1F 의 8c → 10c 수송 차 11.711 % 와 비슷한 크기 — 10c → 12c 에서도 격자 수렴을 보이지 못했다.

## 3. 등록 밖으로 한 것 (이탈 · 정직한 기록)
- **조립 단계 하나**: 등록 실행기의 `bundle` 이 위생으로 거부돼, 새 팔 셋의 `RUN_TAU2_16` 출력을 원 영수증에 붙이는 단계를 서브 세션이 따로 썼다 (`return_406783/post_stage1/assemble_w1g_stage1.py` · sha256 `07cde733308f9eb3a60fa7c90ee695a32201c32a8c1f0850d9dee4af298fc0aa`).  동작은 동결 함수 `attach_g0_tau2_from_w1f_aggregate` (G0 전용) 와 같은 꼴 + `evaluate_origin_cpu_gpu_parity` 로 원점 대조 (세 팔 `origin_parity=OK` · `docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783/post_stage1/logs/stdout_assemble.txt`).  확인: 이름 · rc · 팔 · state=load · r_gb=0 · c1r_roll 있음 · 16 오프셋 · 기존 τ² 없음.  시험 = 동결 시험 자료 GO/GO · GO/HOLD 같은 답 · 나쁜 입력 셋 거부 (서브 세션 scratch · 리포에 시험 파일 없음).
- 판정은 등록 평가기 `EVAL_STAGE1` 그대로다 (문턱 · 정의 변경 0).

## 4. 위생 · 봉인 방식
- 리포 사본 = 받은 묶음을 푼 파일 27 개.  그중 6 개 (팔 JSON 3 · 평가 입력 JSON 3) 는 개인 홈 절대 경로 1 곳을 `~/` 로 바꿨다 (값 · 판정 무관 · `save_state_path` 문자열뿐).
- `return_406783/SHA256SUMS.txt` = 리포 사본의 해시 · `return_406783/RAW_SHA256_BEFORE_MASK.txt` = 가리기 전 원본 해시 ('(가림)' 표지).  `eval_stage1.json` 안의 입력 지문은 가리기 전 원본 기준이다.
- 팔 로그 (실행 로그) 는 묶지 않았다 (절대 경로 · 판정에 쓰이지 않음 · ibb 에 남음).

## 5. 원장 · 다음
- 원장: 위생 결함 (절대 `RUN_DIR` → 팔 JSON · 로그에 절대 경로 → 등록 묶기 거부) 새 항목.
- **등록 §3-3 (Stage 1 HOLD 때 미리 정한 대응)**: 문턱 10 % 완화 없음 · Stage 2 (G4–G6) 와 14c · 16c GPU 런 중지 · 이미 있는 10c · 12c 상태 파일로 경로별 조건부 CPU 분해 진단 (GPU 0 · 보고 전용 · `RUN_CPU_DECOMP` · T(10,10) → T(12,10) → T(12,12) + 보조 T(10,12)).  ibb CPU 블록 준비 (1저자 GO 전).
- 독립 반박 = Codex · agy 두 창 (요청서 `docs/reviews/rebuttal_wave1g_stage1_request_20261214.md`).
- 원장 REQ3-01 메모 (LPSCl 단독 3D MPM 우선순위 = 이 결과 뒤 1저자 결정 · 12-14 Q7) → 결정 대기.
