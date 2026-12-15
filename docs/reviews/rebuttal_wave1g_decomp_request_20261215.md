# 반박 요청 (Codex · agy 두 창) — 수영 3D Wave 1G 등록 §3-3 CPU 분해 진단 회수 · 봉인 (W1G-DECOMP-1215)

- 리뷰 핀 = 첫 프롬프트에 적은 커밋 (이 요청서가 들어 있는 커밋 · 가지 `claude/stoic-knuth-NObVQ-backup`)
- **요청 ID** = W1G-DECOMP-1215.
- **대상** = `docs/data/suyoung_3d_wave1g_decomp_isect_20261214/` (`docs/data/suyoung_3d_wave1g_decomp_isect_20261214/README.md` · `docs/data/suyoung_3d_wave1g_decomp_isect_20261214/post_stage1_decomp/` · `docs/data/suyoung_3d_wave1g_decomp_isect_20261214/post_stage1_decomp_isect/` · `docs/data/suyoung_3d_wave1g_decomp_isect_20261214/sacct_w1g_decomp.txt`).
- **등록** = `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/preregistration_draft.md` §3-3 (v2.2) · 도구 `scripts/suyoung_3d_wave1g.py` (sha256 2ed364ec… · `RUN_CPU_DECOMP` → `run_cpu_decomposition_from_npzs` · `evaluate_w1g_cpu_decomposition` · `run_tau2_geom16_from_npz_w1g`).
- **배경** = Stage 1 봉인 `docs/data/suyoung_3d_wave1g_stage1_20261214/README.md` (판정 · §5 제출 기록) · 지난 회차 대조표 `docs/reviews/rebuttal_compare_w1gs1_20261214.md` · 원장 `W1GRC-P203` · `W1GRA-P204` (공통 창 지적).
- **반박 창** = Codex 반박 · agy 반박 두 창에 같은 요청서를 보낸다.
  - 이번 회차의 다른 창 판정문은 리포에 있어도 열어 보지 않는다 (독립).  지난 회차 (W1G-S1-RES-1214) 두 판정문은 배경으로 읽어도 된다.
  - agy 판정에는 Antigravity 표지를 단다 (Codex verified 아님).
  - 두 판정은 본 세션이 대조표로 정리한다.
- **표지 (그대로)**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · 보고 전용 진단.
- **지킬 것**:
  - 새 런은 없다 (GPU · CPU 모두 · 서버 접속 없음).
  - 문턱 · 정의를 바꾸지 않는다.  Wave 1F · Stage 1 봉인 자료와 동결 도구는 0 바이트 무변경이다.
  - 상태 파일 (`.npz`) 은 리포에 없다 — 리포 안 JSON · 해시 · 도구 코드로만 검토한다.
  - 제한 자료는 열지 않는다 (Rint ② σ verdict_results.json · W_ad 23 런 ③ 판정 · 트랙 B 12-07 54 런 결과).
  - 판정문 · 증거에 서버 주소 · 포트 · 계정 · 개인 경로를 쓰지 않는다.

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 (이 반박) | 닫지 않는 것 |
|---|---|
| 보고한 분해 숫자 (점 넷 · 차 여섯 · 공통 창) 가 JSON 칸에서 그대로 다시 얻어지는가 · README 표가 JSON 글자와 같은가 | Stage 1 판정 (기계 · 수송 SCIENTIFIC_HOLD) — 다시 열지 않는다 |
| 공통 창 이탈 (`require_match` 거부 → `intersect`) 이 정직하게 · 분해 숫자 전에 정한 것으로 기록됐는가 | 문턱 · 등록 §3-3 규약 · Stage 2 · 14c · 16c (중지 그대로) |
| README 가 보고 전용 밖의 주장 (새 판정 · 문턱 대입 · 격자 수렴 · 기전 · 일반화) 을 하지 않는가 | 분해 숫자의 물리 해석 · 다음 계산 설계 |
| README §6 '확인 못 한 것 / 이상한 것' 이 빠짐없는가 · 무엇을 설명으로 덮지 않았는가 | 입력 상태 파일의 지문 대조 (리포에 없음 — [미확인] 그대로) |
| 사본 15 개의 해시 · 위생 | s202 기계 HOLD (dφ) 의 원인 (이 진단은 수송만 본다) |

## 1. 질문 (판정마다 P1 · P2 · P3)

| # | 질문 | 자리 |
|---|---|---|
| D1 | 모든 보고 숫자를 JSON 칸에서 독립으로 다시 계산하라.  두 시드의 `points.T_*.tau2_geom16` 로 여섯 칸 (`delta_total_12_12_minus_10_10` · `delta_pts_given_vox10` · `delta_vox_given_pts12` · `delta_vox_given_pts10` · `delta_pts_given_vox12` · `interaction_pts_x_vox`) 을 다시 빼서 비트로 견준다.  `common_window_box` = [max(바닥), min(위끝)] 인가.  README 표 (점 · 차) 의 글자가 JSON 과 같은가.  거부 사유 인용이 원문 그대로인가 | README §3-1 · §3-2 · §3-3 · §5 |
| D2 | README 가 Stage 1 값과 견준 산술이 맞는가: T_12_12 = G1 · G3 `tau2_geom16` (비트) · σ 평균 · T_10_10 ↔ G0 · G2 의 차와 상대값 · total ↔ G1 − G0 · G3 − G2 · 위끝 차 · 허용 1e-4 의 배수 · µm 환산 (측면 20 µm) · 10c 창 높이 비율 | README §3-3 · §5 · Stage 1 `t16_*.json` · Wave 1F `docs/data/suyoung_3d_wave1f_20261211/tau2_geom16_all8.json` |
| D3 | 공통 창 이탈 기록이 정직한가: 등록 문면 (§3-3 '동일 물리 창') 과 도구 기본값 · 두 sbatch 의 차이 (13 · 14 행뿐인가) · 시각 순서 (거부 끝 → 다시 낸 잡 시작 → 첫 분해 숫자) · 리포 기록 커밋 (`92fd1c6d8` · `94898c0de`) 이 첫 분해 숫자보다 앞서는가 · '결과 전' 이라는 말이 넘치지 않는가 (창 값은 보고 정했다) | README §1 · §5 |
| D4 | README 가 보고 전용을 넘는 주장을 하는가: 새 판정 · 문턱 대입 · 격자 수렴 · 기전 귀속 · 시드 · 격자 쌍 일반화 · §3-4 관찰 문장의 범위 · 표지 | README 머리 · §0 · §3-4 · §7 |
| D5 | §6 에 빠진 것이 있는가 (입력 지문 · 점마다 격자 · 창 · 표지 칸 · 묶음 · 시각대 · 메모리 검사 밖에).  간접 근거 (T_12_12 비트 같음 · 창 위끝 일치) 를 입력 신원 확인처럼 쓰지 않았는가 | README §6 |
| D6 | 등록 §3-3 의 보고 요구 (주 경로 3 점 + 보조 T(10,12) · 경로별 조건부 증분 · 비관통 null 규칙) 와 JSON 이 맞는가.  도구 코드가 README §3-1 의 뜻 (p · v · 창 · 16 위상 · 하중 상태 · r_gb 0 · 점 요약 칸) 대로인가 | 등록 §3-3 · `scripts/suyoung_3d_wave1g.py` · README §3-1 |
| D7 | 사본 15 개의 sha256 · 바이트가 README §2 표와 같은가.  짝 파일 (`decomp_*.json` ↔ `logs/stdout_*.json`) 이 바이트 같은가.  위생 (개인 경로 · 서버 이름 · 주소) 0 인가 | README §2 · §4 |

## 2. HOLD 규칙
- HOLD = README 의 보고 숫자나 주장을 바꾸는 **새 P1** 에만 쓴다.
- P2 · P3 = 알려진 한계다 — 원장에 적고 그대로 간다 (1저자 11-16 실행 우선 규칙).
- Stage 1 판정을 다시 여는 지적은 이 요청의 범위 밖이다.  있으면 따로 적어 주면 원장에 올린다.

## 3. 재현 (리포 자료만 · 새 런 없음)
- 해시: 대상 폴더에서 `find . -type f ! -name README.md | sort | xargs sha256sum` → README §2 표와 견준다.
- 차 · 상호작용: `docs/data/suyoung_3d_wave1g_decomp_isect_20261214/post_stage1_decomp_isect/decomp_s101.json` · `docs/data/suyoung_3d_wave1g_decomp_isect_20261214/post_stage1_decomp_isect/decomp_s202.json` 의 `points.T_*.tau2_geom16` 로 다시 뺀다 (Python float64 · 다른 길로 다시 해도 좋다 · 십진 문자열 산술과 이진 값 산술의 차는 README §3-3 이 적었다).
- Stage 1 대조: `docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783/post_stage1/t16_w1g_m3_mu25_v0025_12c_s101.json` · `docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783/post_stage1/t16_w1g_m3_mu25_v0025_10c_s202.json` · `docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783/post_stage1/t16_w1g_m3_mu25_v0025_12c_s202.json` · `docs/data/suyoung_3d_wave1f_20261211/tau2_geom16_all8.json` (팔 `w1f_m3_mu25_v0025_10c_s101`) · G0 영수증 `docs/data/suyoung_3d_wave1f_20261211/return_402802/out/w1f_m3_mu25_v0025_10c_s101.json`.
- 시각: 묶음 멤버 수정 시각은 git 에 남지 않는다.  리포에서 다시 얻을 수 있는 것은 `logs/*.out` 의 END 와 `docs/data/suyoung_3d_wave1g_decomp_isect_20261214/sacct_w1g_decomp.txt` 의 경과 · 커밋 시각이다 (README §5 가 둘을 나눠 적었다).

## 4. 돌려받을 것
- **판정문** (판독 GO / HOLD · P1 · P2 · P3 · 고칠 문장 제안):
  - Codex = docs/reviews/codex_review_w1g_decomp_20261215.md
  - agy = docs/reviews/agy_review_w1g_decomp_20261215.md (Antigravity 표지)
- **증거 폴더** (바이트 그대로 · 다시 계산 스크립트와 출력):
  - Codex = `docs/reviews/codex_w1g_decomp_evidence_20261215/`
  - agy = `docs/reviews/agy_w1g_decomp_evidence_20261215/`
- **ZIP** (relay 꼴 인계 ZIP — 판정문 · 증거 커밋의 패치 · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋)):
  - Codex = `CODEX_W1G-DECOMP-1215_review.zip` · agy = `AGY_W1G-DECOMP-1215_review.zip`
  - 그 안 REVIEW.md 첫 줄 = [CODEX 독립 리뷰] W1G-DECOMP-1215 — <판정> (agy = [AGY 독립 리뷰] …) · 둘째 줄 = 요청: `docs/reviews/rebuttal_wave1g_decomp_request_20261215.md`.
- 새 런 · 새 값 계산은 하지 않는다 (리포 자료로 다시 계산만).
