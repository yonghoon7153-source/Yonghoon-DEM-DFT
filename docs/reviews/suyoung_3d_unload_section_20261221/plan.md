# [DEM 우선 (수영)] (나) 가압 → 탈압 단면 그림 — 계산 계획

> 읽기 전용 조사 (2026-12-21) · 근거 = 작업 가지 끝 `cbe6f8acc` (깨끗한 트리 · 조사 중 기록 커밋 `0610cba09` 하나 = 진행 기록 1 줄 + 원장 `SELF-250` 뿐) · 실행 · 커밋 · 제출 없음.
> 표지: [코드 읽기 파일:행] = 그 파일을 열어 본 것 · [추정] · [미확인].  Wave 1H 원자료 · 판정 파일은 열지 않았다 (README · 등록만).

## 0. (나) 는 시작됐나 — 아니다

- 비준 문장 = `docs/session_20260923_progress.md` 1837 행 (12-15 16:30 · Q1 (나) "가압 → 탈압 단면 그림 쪽 계산을 '개발 자료 · 격자 미수렴' 표지로 먼저") [코드 읽기].
- 그 뒤 줄 (1838–1914 행) 에 (나) 착수 줄이 없다 — Wave 1H 등록 · 실행 · 고침 · 봉인, 코팅 r3, ep04 영상, 프로젝트 규약 파일 정리, 12-21 주간보고 줄뿐.  1914 행 (12-21 09:23) = 다른 트랙이 멈춘 까닭 설명 [코드 읽기].
- 빠진 까닭은 이미 원장에 있다 — `SELF-250` (P2 · open · `docs/reviews/findings.json` · 커밋 `0610cba09`): (나) 가 12-17 인계 §3 표에서 빠져 6 일 동안 시작 안 됨 · 처분 = 이 계획 (읽기만 · 발사 = 블록 뒤 1저자 GO) [코드 읽기].
- 12-15 이후 커밋 392 개의 메시지 검색: "unload" = Wave 1H 평가기의 '탈압 상태' 분류 (보고 전용) 뿐 (`87ba2815f` · `7672602ca` · `39a1518eb` · `eec6b6ffe` · `a1bb22b0c`) · 단면 · retract · decompress · 되튐 그림 = 0 · 12-15 이후 가지 이름에도 없음 [코드 읽기 · git log].
- 리포 안에 3D 상태 단면 도구가 없다 — `sid_vox_load` · `se_pts_ul` 을 읽는 것 = 생산자 · wave1d–1g 도구 · 그 시험뿐 [코드 읽기 · grep].
- ★ 가까운 것 하나 (= (나) 아님): ep04 영상 데이터 장면 s20 "3D 단면" (12-08 렌더 · 12-15 표지만 다시 렌더 '개발 자료 · 판정에 쓰지 않음').  도구 = **리포 밖** 작업 폴더의 `render_3d_section.py` + `k02_scene_lib.py` · 입력 = Wave 1D 8c 상태 (sha256 `5a36f7ad…`) 에서 뽑은 묶음 · CPU 4 작업자로 약 32 s (`docs/avi/ep04_mpm/review/s4_fix_r1_20261215.md` 68–76 행) [코드 읽기].  그 도구가 지금도 남아 있는지 · 가압 전 패널이 있는지 [미확인].

## 1. 탈압을 지원하나 — 예 (잠긴 생산자 그대로 · 고칠 줄 0)

생산자 = `scripts/suyoung_3d_am_benchmark.py` (5,622 줄 · sha256 `76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de` · 세대 `w1f_route_ii_bc_v2` · Wave 1F · 1G · 1H 등록 핀 — `docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md` 10 행) [코드 읽기 · sha256sum].

| 단계 | 하는 일 | 자리 (행) [코드 읽기] |
|---|---|---|
| 누름 | 뚜껑이 v_wall 로 내려가다 p ≥ 0.75·목표에서 0.25·v_wall 두 단 서보 · 3 프레임 연속 ≥ 목표 = 도달 | 4846–4926 |
| 유지 | 서보 유지 `hold_steps_eff` | 4931–4985 |
| 누름 상태 | AM 운동 · 칸 지도 (`return_vox`) | 4987–5011 |
| 탈압 | 뚜껑을 걸음마다 v_wall·dt 올림 (상한 = 처음 뚜껑 + 5 dx) · 떨어짐 문턱 1e-4 GPa · 확인 · 안정 창 · 안정을 못 끝내면 `detached = False` | 5013–5097 (감쇠 4407–4409 · 4140) |
| 탈압 상태 · 되튐 | `spr_pct = (z_bed_ul − z_bed_load)/z_bed_load·100` | 5099–5127 (5116) |
| 영수증 | `reached_target` · `detached` · `detach_stabilization_complete` · `recontact_after_detach` · `springback_pct` · `porosity_after_unload_bed` · `voxel_unload` · `state_npz_sha256` … · `status` = AM_3WAY_PASS ⇔ 누름 검증 (5324) | 5276–5316 · 키 검사 2499–2506 · 2568 |
| 상태 파일 | `se_pts_load/ul` · `se_gids` · `am_pts_load/ul` · AM 중심 · 반지름 · `sid_vox_load/ul` (uint8) · `vox_se_gid_load/ul` · `z_floor_box` · `z_after_load` · `z_bed_ul_um` · dx · 상자 · `pack_sha256` … | `save_benchmark_state_npz` 3586–3709 (호출 5131–5159) |
| CLI | `RUN_3WAY` 5363 · `--cells` 5373 · `--damp-unload` 5382 · `--hold-steps` 5384 · `--max-unload-steps` 5385 · `--save-state` 5387 · `--label` 5419 · rc 0 = 누름 검증일 때만 (5506) · `ANALYZE_STATE --state {load,unload}` 5428 (함수 3712–3786) · `U10_UNIT` 5359 | |

- 상 번호 = 빈틈 0 · AM 2 · SE 6 (65–68) · 칸 칠하기 = 점유 0.5 문턱 · AM 우선 (1391–1398) [코드 읽기].
- 점 순서 = AM 점 먼저 · SE 다음 · 처음 상태와 같은 순서 (`extract_am_kinematics` 4761–4795) → (a)→(b)→(c) 물질점별 변위를 셀 수 있다 (x · y 주기 → 최소 상) [코드 읽기].

**없는 것**
1. 가압 전 상태 (a) 는 저장되지 않는다 → `prepare_shifted_3way_initial_state` (3396–3583 · NumPy · 결정적) 로 CPU 에서 다시 만들고 `pack_sha256` 대조 (시드 101 = `60db4631…` · `scripts/suyoung_3d_wave1g.py` 159 행) [코드 읽기].
2. 누적 소성 변형 = 모델이 추적하지 않는다 (P2G 4342–4372: 편차 Hencky 변형을 잘라 F 에 탄성 F 만 남김) → 그림에 넣을 수 없다 [코드 읽기].
3. 응력 = F 로 셀 수 있으나 F 는 실행 함수 안의 Taichi 장 (4164–4167) 이고 저장되지 않는다 → 생산자 밖 관찰자 (읽기만) + CPU 1 스레드 비트 증명이 있어야 한다 (선례 = Wave 1D `w1d_bit3` 비트 같음 증명) → 사용자 결정 Q3 [코드 읽기 · 방법은 추정].
4. 생산자 자체 판 검사 (`verify_wave1c_arm_bundle` 2469 · `VERIFY_WAVE1C_ARM` 5456) 는 Wave 1C 등록 역할과 기본 label (43 행) 만 받는다 (1818–1824 · 2491) → 이번 끝 판정은 영수증 키를 직접 본다 [코드 읽기].

**최소 변경 = 새 CPU 도구 하나 (생산자 0 줄)** — 예 `scripts/suyoung_3d_unload_section.py` + `scripts/test_suyoung_3d_unload_section.py` · taichi 를 부르지 않음 · 시험 먼저:

| 시험 | 고치기 전 실패해야 할 것 |
|---|---|
| T1 다시 칠하기 비트 대조 | 상태 파일의 누름 · 탈압 점 → 칸 지도가 저장된 `sid_vox_load` · `sid_vox_ul` 과 비트 같음 (규칙이 어긋나면 실패) |
| T2 처음 상태 재현 | 다시 만든 `pack_sha256` = 상태 파일 값 = 시드 핀 · 다르면 (a) 를 그리지 않고 멈춤 |
| T3 점 수 · 순서 · 주기 | SE · AM 점 수 같음 · 주기 경계를 넘은 합성 점의 변위 = 작은 값 (최소 상) |
| T4 단면 방향 · 축척 | 합성 구 하나 → 정한 y 칸에서 원판 · z 가 위 · µm = dx × 칸 |
| T5 z 빈틈 몫 | 합성 칸 지도의 손셈과 같음 |
| T6 표지 · 꼴 | svg 글자에 '개발 자료 · 격자 미수렴' 이 정확히 · 위 · 오른쪽 축선 꺼짐 · 글꼴 이름 맑은 고딕 / Aptos |
| T7 입력 관문 | `--expect-sha256` 가 다르면 거부 · 영수증 `state_npz_sha256` ≠ 파일 sha256 이면 거부 |
| T8 끝 판정 함수 | `status` · `reached_target` · `detached` · `detach_stabilization_complete` · `recontact_after_detach` 를 하나씩 깨면 각각 거부 |

- 기존 것 먼저 (규율 ① 사다리): 칸 칠하기는 생산자 내부 함수를 import 해 그대로 쓴다.  `compute_voxel_metrics_and_tau2` (1252~) 는 FV 를 늘 풀어 (1435~) 가압 전 상태에서 비용 · 실패가 날 수 있다 [추정] → 1–3 단계만 같은 내부 함수 (`_deposit_rigid_spheres_sub_occ` 등) 로 다시 짜고 T1 으로 묶는다.  그림 꼴 = `scripts/rint2_current_density_figure.py` 1208 · 1228 · 1257–1258 · 1292–1330 행 (Aptos 우선 · 위 · 오른쪽 축선 끔 · svg 글자 보존 · png/svg/csv) [코드 읽기].  리포 밖 영상 도구가 남아 있으면 출발점으로 쓴다 (그대로 들이지 않고 시험 먼저) [미확인].
- 규모 [추정]: 도구 300–500 줄 · 시험 200–300 줄.

## 2. 출발 상태

| 안 | 무엇 | GPU | 조건 |
|---|---|---|---|
| **A (권고)** | 새 실행 · 8c · 시드 101 · 잠긴 생산자 · 공통 인자 = Wave 1F ① 와 같음 (`scripts/suyoung_3d_wave1g.py` 107 행 `WAVE1G_COMMON_SPEC` · 405 행 `build_arm_cli_args` · Wave 1H 판 `scripts/suyoung_3d_wave1h.py` 1256 행) · 바꾸는 것 = 팔 이름 (예 `ulsec_m3_mu25_v0025_8c_s101`) · ASCII label (`DEVELOPMENT_DATA_ONLY / …` 꼴 · 1G 49 행 · 1H 200 행처럼) · 상대 `--out` · `--save-state` | 1 장 · 약 2.7 h | 개발 자료 (11-16 규칙 · 등록 불요) — 끝 판정은 제출 전에 적는다 |
| B | Wave 1F ① 8c s101 상태를 읽기 전용 재사용 · 267,045,527 B · sha256 `59fa840a8b939350ab751b991bb0e293c0f6632b62e7123db369eb9015940d4a` · git 밖 로컬 보관 (`docs/data/suyoung_3d_wave1f_20261211/npz_external_manifest.json`) | 0 | 1저자가 보관본을 올려야 · 선례 = Wave 1G 가 Wave 1F 10c 상태를 세 sha 대조로 읽기 전용 재사용 |
| C | Wave 1G · 1H 의 12c · 14c 상태 | 0 | ⛔ 1저자 승인 필요 · 이 조사에서 열지 않음 · 12-17 결정 = 서버 보관 |
| D | Wave 1D 8c 상태 (`5a36f7ad…` · 이미 영상 장면으로 그림) | 0 | 권하지 않음 — 바닥 · 뚜껑 고치기 전 옛 세대 · 판정에 쓰지 않음 (`docs/data/suyoung_3d_wave1d_*_20261207/README.md` 46–50 행) |

권고 A 의 까닭: (나) 문장이 '계산을 먼저' · 8c 1 장 약 2.7 h 로 싸다 · 상태 파일을 새로 만들어 바깥 보관본에 기대지 않는다 · 같은 생산자 · 같은 인자라 Wave 1F ① (Φ_def 0.73271 → 0.6631 · 되튐 10.943 % · f_AM 0.7633) 와 보고 전용으로 견줄 수 있다 (GPU 원자 연산 → 비트 같음은 기대하지 않음) [코드 읽기: `docs/data/suyoung_3d_wave1f_20261211/return_402802/out/w1f_m3_mu25_v0025_8c_s101.json`].

## 3. 기계 · 비용 · 격자

| 격자 | 칸 | 점 (SE + AM) | VRAM 추정 | 실측 (Wave 1F s101 · 팔당) | 등록 추정 | 되튐 (보고 전용) |
|---|---|---|---|---|---|---|
| 6c | 120·120·121 | 2.34 M + 3.13 M | 1.154 GB | 3,372 s (0.94 h) | ≈ 0.81 h | 24.52 % · 탈압 뒤 SE 안 이어짐 |
| **8c** | 160·160·158 | 5.39 M + 7.41 M | 2.691 GB | 9,569 s (2.66 h) | ≈ 2.35 h | 10.943 % |
| 10c | 200·200·195 | 10.65 M + 14.48 M | 5.234 GB | 23,721 s (6.59 h) | 5.3–5.9 h | 8.568 % |
| 12c | — | — | ≈ 8.9 GB | 13.29 · 14.26 h (Wave 1G) | ≈ 12.6 h | — |
| 14c | — | — | ≈ 14 GB | — | 24–26 h (Wave 1H) | — |

[코드 읽기: Wave 1F 영수증 · `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md` 101 · 107 행 · Wave 1G · 1H README / 등록] · 실측 run_s = 2 장 · 9 팔 잡 안의 팔당 시간.

- **권고 = DEM 쪽 GPU 클러스터 RTX 3090 (24 GB) 1 장 · 8c** · `--time=12:00:00` (실측의 약 4.5 배) · `--mem=16G` [추정 — Wave 1G CPU 사전 점검 RAM 문턱 10c 16 GiB · 12c 32 GiB, `scripts/suyoung_3d_wave1g.py` 164–170 행] · 1 장 1 계산 · 단독 잡 시간 2.5–3.5 h [추정].
- 8c 를 고르는 까닭: SE 지름 = 8 칸 · AM = 48 칸 · 누른 층 ≈ 86 칸 (10.7 µm) → 단면 160 × 86 화소에서 알갱이가 갈린다.  6c 는 SE 6 칸 · 되튐 24.5 % · 탈압 뒤 SE 가 안 이어져 거친 꼴 위험 · 10c 는 시간 2.5 배 [추정: 읽기 쉬움 판단].
- CPU 후처리 = CPU 큐 · GPU 잡 뒤 (`--dependency=afterok`) · (a) 재구성 + 세 상태 칸 칠하기 + 단면 · FV 없음 · [추정] 30 분 · 8 GB 미만 · 큰 상태 파일 (8c ≈ 267 MB) 은 서버에 두고 작은 결과만 걷는다.
- 기한 = GPU 배정 2027-01-02 까지 (남은 약 12 일) · 계정 전체 5 장 · 바깥 컴퓨터와 나누기 = 1저자 먼저 · 지금 큐의 코팅 잡 수 [미확인 — 제출 전 squeue].

## 4. 그림 규격

- **윗줄 (a)(b)(c)** = x–z 단면 · 같은 y (가운데 칸 · SI 용 ¼ · ¾ 두 장 더) · 같은 축척 (µm) · z 범위 셋 다 같게 (0 → 처음 층 높이) — (a) 누르기 전 (다시 만든 처음 상태) · (b) 목표 0.30 GPa 유지 끝 · (c) 탈압 뒤 · (c) 에 (b) 층 높이를 회색 점선으로 (되튐이 보이게).
- 색 = SE 보라 · AM 회색 · 빈틈 흰색 (ep04 s20 과 같게 · `docs/avi/ep04_mpm/sources.md` s13 행) · 덧줄 = SE 알갱이 번호 색 (`vox_se_gid_load/ul` · (a) 는 같은 규칙으로) — 물질점이 부피를 채워 상 지도만으로는 알갱이 경계가 안 보인다.
- **아랫줄** (d) z 에 따른 빈틈 몫 (세 곡선 · 칸 지도에서 x · y 평균) · (e) 선택 = SE 물질점 변위 크기 (b→c) 단면.
- 넣지 못하는 것 = 소성 변형 (모델이 추적하지 않음) · 응력 (F 미저장 · Q3).
- **표지** = 오른쪽 위 칩 + 아래 출처 줄 두 자리에 정확히 **'개발 자료 · 격자 미수렴'**.
- 출처 줄 = 격자 8c (dx 0.125 µm) · 시드 101 · 생산자 sha256 앞 8 자리 · Mach 0.0025 · μ_AM–SE 0.25 · 목표 0.30 GPa · 상태 파일 sha256 앞 8 자리 · 날짜.
- 랩 규칙 = 위 · 오른쪽 축선 없음 · 한글 맑은 고딕 · 영문 Aptos · 범례는 그림 밖 · 그림 위 짧은 설명 · '0' (0.0 아님) · 눈금 7 개 미만 · 변수 기울임 (*z* · *ε*) · 음수 = 마이너스 기호 · svg · png · csv 함께 · 10 점 기준표 (원칙 준수 · 가독성 · 정확성 · 출처) · 렌더해서 눈으로 본다 (`docs/report_making_principles.md` · `docs/professor_writing_guidance_20261116.md`).
- ⚠ 글꼴: 이 컨테이너에는 맑은 고딕 · Aptos · 한글 글꼴이 없다 [코드 읽기 · fc-list 결과 0] → 여기서는 대체 글꼴 초안 ('초안' 표시) · 마지막 png = 1저자 PC (기존 글꼴 찾기 목록 `scripts/generate_comparison_plots.py` 41–53 행 · svg 는 글자를 글자로 둔다).

## 5. 띄우기 블록 뼈대 (구조 = Wave 1G 블록 · 케이스 표만 바꿈)

꼴 = `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/w1g_run.sh` (sinfo 86 · 같은 이름 120 · 계정 사용량 132 · sbatch 머리 266–274 행) · 생성기 `scripts/make_suyoung_3d_wave1g_block.py` [코드 읽기].  주소 · 포트 · 계정 · 집 경로 · 노드 이름 = 자리표시만.

```
set +H                                   # 맨 앞 줄
# [0] 블록 md5 관문 — 생성기가 찍은 md5 = 붙인 블록 md5 · 다르면 멈춤
# [1] 인터프리터 고정 — <GPU_VENV_PY> 절대 경로 (셸 PY 안 씀 · SELF-237) · 판 · 스레드 · 디스크 기록
# [2] 코드 핀 sha256 (표 = scripts/suyoung_3d_wave1g.py 62–66 행) — am_benchmark 76d0cf3a…553de
#     · stage4_dev 3556aa8f…03f22 · additives e2278250…9d84a · 다르면 멈춤
# [3] sinfo -h -p <PARTITION> -o '%P|%a|%l|%D|%t|%C'   → 파티션 살아 있음 · 빈 장 ≥ 1
# [4] squeue -h -u <USER> -n <JOBNAME> -o '%i'         → 비어 있어야 (같은 이름 없을 때만)
# [5] squeue -h -u <USER> -o '%q %C %b'                → 계정 GPU 수 + 1 ≤ 5 · 넘으면 멈춤
# [6] mkdir -p logs out_ulsec ; 출력 = 상대 경로
# [7] (선택) U10_UNIT --arch cuda — 선례 = Wave 1D u10_unit_cuda.json
# [8] sbatch -J <JOBNAME> -N 1 --gres=gpu:<GRES>:1 --cpus-per-task=<N> --mem=16G \
#       --time=12:00:00 --partition=<P> --qos=<Q> -o logs/%x_%j.out
#     본문: module load cuda/12.1 ; <GPU_VENV_PY> -B scripts/suyoung_3d_am_benchmark.py RUN_3WAY \
#       <build_arm_cli_args 와 같은 공통 인자> --cells 8 --label '<ASCII · DEVELOPMENT_DATA_ONLY / …>' \
#       --out out_ulsec/<ARM>.json --save-state out_ulsec/<ARM>_state.npz
# [9] CPU 잡 (CPU 큐 · --dependency=afterok:<GPU_JOBID>) — 단면 도구 · FV 없음 · 작은 결과
# [10] watch -n 30 '<status 스크립트>' — squeue 한 줄 · 로그 끝 단계 줄 · 영수증이 생기면 끝 판정 출력
# [11] 걷기 — 영수증 · 단면 결과 · 로그 → 중립 소유 tar (--owner=0 --group=0 --numeric-owner · HSEAL-P101)
#      + SHA256SUMS · 걷기 전 위생 검사 (주소 · 계정 · 집 경로 0) · 상태 파일은 서버 보관 (sha256 만 기록)
# 멈춤 = 우리 잡 번호만 scancel · 시간 확인 = sacct -j <JOBID> (sacct -S 아님 · SELF-247)
```

**끝 판정 (제출 전에 이대로 적는다)**

| 칸 | 통과 |
|---|---|
| 계산 | rc 0 (RUN_3WAY 는 누름 검증일 때만 0 · 5506 행) · `status` = AM_3WAY_PASS · `reached_target` true |
| 탈압 | `detached` true ∧ `detach_stabilization_complete` true ∧ `recontact_after_detach` false — 재접촉이면 그림은 그리되 '탈압 재접촉' 표지 (Wave 1F 등록 150 · 219 행 규칙) |
| 상태 파일 | 있음 · sha256 = 영수증 `state_npz_sha256` |
| 시간 | 12 h 안 — 넘으면 '시간 제한 끊김' 으로 적고 (시험 실패 아님) 다시 내지 않고 보고 |
| 실패 | 자동 재제출 없음 · 보고 → 1저자 |

## 6. 위험 · 모르는 것

1. 격자 미수렴 — 되튐 6c → 8c → 10c = 24.5 → 10.9 → 8.6 % (Wave 1F) · 그림의 숫자는 인용 불가 · 표지 필수 · 세미나 완료 기준 ('한 모델이 계산한 변형된 단면') 을 채웠다고 쓰지 않는다 ('첫 그림').
2. GPU 원자 연산 → 새 실행은 Wave 1F ① 와 비트 같지 않다 · 대조는 보고 전용 · 판정 아님.
3. Wave 1H 멈춤 (12-17) 을 건드리지 않는다 — 새 시드 · 16c · 문턱 · s202 진단 아님 · 결과를 Wave 1H · 주간 판정 줄에 넣지 않는다.
4. 탈압 재접촉 가능 → 위 표지 규칙.
5. 처음 상태 재현이 `pack_sha256` 과 안 맞으면 (a) 를 비우고 멈춘다 (근사로 채우지 않음).
6. 칸 칠하기 문턱 0.5 · AM 우선 → 얇은 SE 목이 사라지거나 생길 수 있다 · 캡션에 규칙을 적는다.
7. SE 물질점이 부피를 채운다 → 알갱이 경계는 번호 색으로만 보인다.
8. 컨테이너에 글꼴 없음 → 마지막 렌더 = 1저자 PC.
9. 배정 끝 01-02 · 코팅 잡과 큐 경쟁 [미확인].
10. 응력 · 소성 변형 없음 → 약속은 상 · 빈틈 · 변위까지.  응력이 필요하면 GPU 실행 **전에** 관찰자를 정해야 재실행을 피한다 (8c 재실행 ≈ 2.7 h).
11. 리포 밖 영상 도구 (`render_3d_section.py`) 가 남아 있는지 [미확인] — 없으면 새로 (시험 먼저).
12. 로그에 기계 이름이 찍힐 수 있다 → 리포에는 README · 작은 결과 · 영수증 (위생 검사 뒤) 만.
13. 2D → 3D 옮기기 · 3D 물리 주장 금지 (개발 자료).

## 사용자가 정할 것

[DEM 우선 (수영)]
- **Q1 출발 상태** — 권고 A (새 8c s101 실행 · 1 장 약 2.7 h).  틀리면: B 는 바깥 보관본을 올리고 sha 대조가 먼저 · C 는 Wave 1H 멈춤 결정 (12-17) 과 겹친다 · D 는 지금 생산자와 세대가 달라 '고치기 전' 모습이 된다.
- **Q2 격자** — 권고 8c.  틀리면: 6c 는 SE 6 칸 · 되튐 24.5 % 로 단면이 거친 꼴을 보일 수 있고 · 10c 이상은 6.6 h 넘게 든다.
- **Q3 응력 지도** — 권고 이번엔 뺌 (상 · 빈틈 · 변위만).  틀리면: 나중에 응력을 원하면 관찰자 코드 + CPU 1 스레드 비트 증명 + GPU 재실행 (≈ 2.7 h) 이 든다.
- **Q4 반박 창** — 권고 개발 자료라 리뷰 없이 (11-16 규칙 · 도구 시험은 먼저).  틀리면: 그림을 원고 · 발표 숫자로 쓰려면 그때 반박 창 + 격자 수렴이 필요하다.
- **Q5 카드 · 때** — 권고 1 장 × 약 3 h · 이번 주 (12-22 – 12-24) · 바깥 컴퓨터와 5 장 나누기는 1저자가 먼저.  틀리면: 01-02 배정 끝을 넘기면 다른 기계를 찾아야 한다.
