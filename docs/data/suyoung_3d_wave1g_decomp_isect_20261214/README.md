# 수영 3D Wave 1G 등록 §3-3 CPU 분해 진단 (intersect 창) — 회수 · 봉인 (12-15 · 보고 전용)

> ⚠ **옛 접촉 규칙의 숫자 (표지 2026-12-28)** — 이 폴더의 숫자는 알갱이 사이의 틈을 재지 않는 옛 접촉 규칙으로 누른 침대에서 나왔다.  그 규칙에서는 알갱이가 이웃에 닿기 전에 멈춰 가짜 틈이 남고, 답이 격자를 따라 움직인다 (작은 침대에서 확인 · `docs/data/suyoung_3d_gap_only_20261228/README.md` · 원장 `SELF-262` · `SELF-263`).  판정과 숫자는 그대로 두되 전극의 값으로 쓰지 않는다.  새 규칙의 값은 `docs/reviews/suyoung_3d_stage4_grid_20261224/registration_draft.md` 의 계산에서 낸다.

> **표지**: `DEVELOPMENT_DATA_ONLY / WAVE1G_M3_10C12C_CONV_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `z_alignment_tested: false` (16 위상은 (x, y) 만 옮긴다 · 12-15 반박 agy W1GDC-P3-03) · JSON 자신의 칸 = `role: diagnostic_only` · `decomposition_type: path_specific_conditional` · 개발 자료 · 보고 전용 진단.
> **판정 없음**: 이 자료는 새 판정을 내지 않는다.  Stage 1 등록 평가 (기계 · 수송 `SCIENTIFIC_HOLD` · 원인 s202 · `docs/data/suyoung_3d_wave1g_stage1_20261214/README.md` §2) 와 등록 §3-3 대응 (문턱 10 % 완화 없음 · Stage 2 (G4–G6) · 14c · 16c GPU 런 중지) 은 그대로다.  문턱 · 정의 변경 0 · GPU 0 (CPU 잡 넷 · 그중 둘은 거부).
> **등록**: `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/preregistration_draft.md` §3-3 (v2.2) · 도구 `scripts/suyoung_3d_wave1g.py` 의 `RUN_CPU_DECOMP` (리포 판 sha256 2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a · 실행본의 해시는 묶음에 없다 — §6).

## 0. 이 기록이 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| 등록 §3-3 의 3 번 (경로별 조건부 CPU 분해 · 보고 전용) 출력 회수 · 사본 해시 · 숫자 기록 | Stage 1 판정 (그대로 · 다시 열지 않는다) |
| 공통 창 이탈 (기본 `require_match` 거부 → `intersect`) 기록 | 문턱 · 등록 §3-3 규약 · Stage 2 · 14c · 16c (중지 그대로) |
| 보고 숫자의 산술 검산 (차 · 상호작용 · Stage 1 값과의 관계) | 분해 숫자의 물리 해석 · 기전 귀속 · 격자 수렴 주장 (하지 않는다) |
| | s202 기계 HOLD (dφ 0.0108) — 이 진단은 수송 (`tau2_geom16`) 만 본다 |
| | 입력 상태 파일 (`.npz`) 의 지문 대조 — 리포 · 묶음에 없다 (§6) |

## 1. 출처
- **묶음**: w1g_decomp_isect.tgz · 2,373 B · sha256 3c209eca127cdfa21d168cd74affff3407516f4113ae31ec0288f0cdbe82426b · 반입 세션이 받은 묶음.  [요청자 보고 · 외부 아카이브] 크기 · 해시는 반입 세션이 잰 값이다 — 이 봉인을 만든 조수는 푼 파일만 받아 묶음 자체를 다시 재지 못했다.  푼 트리 = 파일 15 (합 12,676 B) · 폴더 4.
- **리포 사본** = 받은 파일 15 개 바이트 그대로 (가림 0 · §2 · §4).
- **잡** (아래 값은 `sacct_w1g_decomp.txt` · `logs/*.out` 그대로):

| 잡 | 이름 (sacct) | 공통 창 모드 | sacct 상태 · 종료코드 · 경과 | `.out` 한 줄 | 출력 폴더 |
|---|---|---|---|---|---|
| 408038 | w1g_decomp_s101 | 기본 `require_match` | FAILED · 2:0 · 00:00:09 | TASK=s101 RC=2 END=2026-12-14 16:49:16 | `post_stage1_decomp/` |
| 408039 | w1g_decomp_s202 | 기본 `require_match` | FAILED · 2:0 · 00:00:09 | TASK=s202 RC=2 END=2026-12-14 16:49:16 | `post_stage1_decomp/` |
| 408040 | w1g_dcx_s101 | `intersect` | COMPLETED · 0:0 · 12:35:43 | TASK=s101 RC=0 END=2026-12-15 05:27:08 | `post_stage1_decomp_isect/` |
| 408041 | w1g_dcx_s202 | `intersect` | COMPLETED · 0:0 · 10:59:52 | TASK=s202 RC=0 END=2026-12-15 03:51:17 | `post_stage1_decomp_isect/` |

- `.out` 의 END 는 서버 `date` 출력이고 시간대 표기가 없다.  같은 파일의 묶음 멤버 수정 시각 (UTC) 보다 정확히 9 h 늦어 KST 로 읽었다 (멤버 수정 시각은 봉인 때 푼 파일에서 봤고 git 에는 남지 않는다).  시작 = END − 경과 = 12-14 16:49:07 KST (408038 · 408039) · 12-14 16:51:25 KST (408040 · 408041) (우리 산술 · sacct 파일에 Start 열이 없다).
- **명령** (두 `decomp.sbatch` 그대로 · 계산 서버 CPU 파티션 · 4 코어 · 64G · 시한 1-12:00:00 · 스레드 4):
  - s101 = `RUN_CPU_DECOMP --npz-10c "$G0N" --npz-12c "$O/w1g_m3_mu25_v0025_12c_s101.npz" --seed-label s101` (10c = G0 · Wave 1F 봉인 상태 — 변수 이름으로 읽음 · Stage 1 `post1.sbatch` 도 G0 상태를 같은 변수로 불렀다 · 12c = G1)
  - s202 = `RUN_CPU_DECOMP --npz-10c "$O/w1g_m3_mu25_v0025_10c_s202.npz" --npz-12c "$O/w1g_m3_mu25_v0025_12c_s202.npz" --seed-label s202` (10c = G2 · 12c = G3 · 파일 이름 = 팔 이름)
  - 두 sbatch 의 차이 = 13 · 14 행에 `--common-window-mode intersect` 를 더한 것뿐이다 (`diff` · 다른 행 같음 · 786 → 848 B).
  - `$PY` · `$T` · `$G0N` · `$O` · `$D` 는 제출 셸 변수다 — 값은 묶음에 없다 (§6).
- 각 잡은 `--out` JSON 과 같은 내용을 표준 출력으로 `logs/stdout_<시드>.json` 에 남겼다 — 넷 모두 짝과 바이트 같다 (§2 해시).

## 2. 파일 · sha256 (리포 사본 = 받은 파일 · 15/15 같음)

| 파일 | 바이트 | sha256 | 비고 |
|---|---:|---|---|
| `sacct_w1g_decomp.txt` | 700 | e06abe332c7ec7ed651e6b9e15b76cad99aa64139ca7a388da3ae7bb50cd1a55 | 잡 넷 sacct |
| `post_stage1_decomp/decomp.sbatch` | 786 | 662a2736271b67aa80ff6171583a4039613c0c719c07c2e1424ecc949edb7258 | 첫 제출 (기본 모드) |
| `post_stage1_decomp/decomp_s101.json` | 741 | 583ae314b11e4baeda3732fe5fb47cebede0adbf784fe005f7e4c4d4f02b1998 | 거부 · rc 2 |
| `post_stage1_decomp/decomp_s202.json` | 741 | 30cff5b4f781c8f1dce83ac55092f5ff20c93f9bc5f55759241d15c5d440940e | 거부 · rc 2 |
| `post_stage1_decomp/logs/stdout_s101.json` | 741 | 583ae314b11e4baeda3732fe5fb47cebede0adbf784fe005f7e4c4d4f02b1998 | = decomp_s101.json |
| `post_stage1_decomp/logs/stdout_s202.json` | 741 | 30cff5b4f781c8f1dce83ac55092f5ff20c93f9bc5f55759241d15c5d440940e | = decomp_s202.json |
| `post_stage1_decomp/logs/w1g_decomp_s101_408038.out` | 39 | 3ce8a4247c1f1f1d1edea5fe4a5d5ab23c1db3ff3521b7b25d9bdc0960d95811 | |
| `post_stage1_decomp/logs/w1g_decomp_s202_408039.out` | 39 | 5fccfb0f7e2610b273f18a8f3ab3a17ef08079e70d20f502ccab3bace61294ff | |
| `post_stage1_decomp_isect/decomp.sbatch` | 848 | a222c1e58f68dbc05d2b9ff58614698902db15d6895757a86ea4be4e22a59b56 | 다시 낸 것 (`intersect`) |
| `post_stage1_decomp_isect/decomp_s101.json` | 1799 | 5d11a0def3c148ac6bd6433cbe332c1c519bacf6f82cd1f089e2b625d1904140 | 분해 · rc 0 |
| `post_stage1_decomp_isect/decomp_s202.json` | 1812 | 905fb9dbc51fac0010ede25e38c0159eb2d0929819ef9abbd2cb69e325477c57 | 분해 · rc 0 |
| `post_stage1_decomp_isect/logs/stdout_s101.json` | 1799 | 5d11a0def3c148ac6bd6433cbe332c1c519bacf6f82cd1f089e2b625d1904140 | = decomp_s101.json |
| `post_stage1_decomp_isect/logs/stdout_s202.json` | 1812 | 905fb9dbc51fac0010ede25e38c0159eb2d0929819ef9abbd2cb69e325477c57 | = decomp_s202.json |
| `post_stage1_decomp_isect/logs/w1g_dcx_s101_408040.out` | 39 | ce2fd7379462945d64b098800e5cb418241e40fd6bb3f6923f14d59501a37fcb | |
| `post_stage1_decomp_isect/logs/w1g_dcx_s202_408041.out` | 39 | 3fd742d1a98caa62f61a781ade0e5bd1f304e97137437c9cfc13da29e1b483a1 | |

다시 재기: 이 폴더에서 `find . -type f ! -name README.md | sort | xargs sha256sum` 을 위 표와 견준다.

## 3. 분해 숫자 (JSON 그대로 · 반올림 없음)

### 3-1. 점 넷 — T(입자 p, 복셀 격자 v)
- 뜻 (도구 `run_cpu_decomposition_from_npzs` 코드로 읽음): p = 어느 상태 파일의 입자인가 (10c 또는 12c) · v = 어느 복셀 격자에 투영하는가 (10c 또는 12c 상태의 nx · ny) · 창 = 시드별 공통 창 (§5) · 16 개 (x, y) 위상 · 하중 상태 · r_gb = 0.
- `tau2_geom16` = 16 위상 τ² (생산자가 4 자리로 저장한 값) 의 기하평균 · `sigma_se_rel_fv` = 16 위상 σ_rel (6 자리 저장값) 의 산술 평균 · `fv_converged` = 16/16 수렴 · `n_percolating` = 관통 위상 수.
- 점마다 쓴 격자 · 창은 JSON 에 없다 (§6).

**s101** (파일 `post_stage1_decomp_isect/decomp_s101.json`)

| 점 | tau2_geom16 | sigma_se_rel_fv | se_percolating | n_percolating | fv_converged |
|---|---:|---:|---|---:|---|
| T_10_10 | 5.623430415867779 | 0.0556249375 | true | 16 | true |
| T_12_10 | 4.041029367857413 | 0.0780329375 | true | 16 | true |
| T_12_12 | 5.100015176888602 | 0.0616705 | true | 16 | true |
| T_10_12 | 8.13722455900427 | 0.0383916875 | true | 16 | true |

**s202** (파일 `post_stage1_decomp_isect/decomp_s202.json`)

| 점 | tau2_geom16 | sigma_se_rel_fv | se_percolating | n_percolating | fv_converged |
|---|---:|---:|---|---:|---|
| T_10_10 | 4.460394565106092 | 0.072406125 | true | 16 | true |
| T_12_10 | 3.2971208996898116 | 0.10003937500000001 | true | 16 | true |
| T_12_12 | 3.9024093171446834 | 0.0841235625 | true | 16 | true |
| T_10_12 | 5.743304035925236 | 0.0559411875 | true | 16 | true |

- 네 점 모두 16/16 관통 · 수렴 → 등록 §3-3 의 비관통 결측 (null) 규칙은 발동하지 않았다 (차 칸에 null 없음).

### 3-2. 경로별 조건부 증분 (JSON 그대로)

| JSON 칸 | 뜻 | s101 (`decomp_s101.json`) | s202 (`decomp_s202.json`) |
|---|---|---:|---:|
| delta_total_12_12_minus_10_10 | T(12,12) − T(10,10) | -0.5234152389791769 | -0.5579852479614082 |
| delta_pts_given_vox10 | T(12,10) − T(10,10) · 주 경로 1 | -1.5824010480103663 | -1.16327366541628 |
| delta_vox_given_pts12 | T(12,12) − T(12,10) · 주 경로 2 | 1.0589858090311894 | 0.6052884174548718 |
| delta_vox_given_pts10 | T(10,12) − T(10,10) · 반대 경로 1 | 2.513794143136491 | 1.2829094708191446 |
| delta_pts_given_vox12 | T(12,12) − T(10,12) · 반대 경로 2 | -3.037209382115668 | -1.8408947187805529 |
| interaction_pts_x_vox | delta_pts_given_vox12 − delta_pts_given_vox10 | -1.4548083341053015 | -0.6776210533642728 |

(두 JSON 의 `decomp_s<시드>.json` = 같은 폴더 `post_stage1_decomp_isect/`.)

### 3-3. 검산 (우리 산술 · Python float64 · 판정 아님)
- 여섯 칸 모두 점 넷의 `tau2_geom16` 에서 다시 빼면 보고값과 비트 같다 (두 시드 12/12 · 0 ULP).  상호작용의 다른 꼴 (delta_vox_given_pts12 − delta_vox_given_pts10) 도 비트 같다.  주 경로 합 − total · 반대 경로 합 − total = 0.0 (두 시드).  점 값의 이진 값 그대로 정확 산술을 해도 여섯 칸 모두 차 0 이다 (float64 뺄셈에 반올림이 없었다).  JSON 의 십진 문자열을 십진 산술로 빼면 끝자리에서 최대 6e-16 차가 난다 — 십진 표기와 이진 값의 차이지 보고값 오류가 아니다.
- `common_window_box` = [max(두 바닥), min(두 위끝)] 이 두 시드 모두 맞다.
- **12c 점 T_12_12 = Stage 1 값과 비트 같다**: s101 5.100015176888602 (G1) · s202 3.9024093171446834 (G3) · 16 위상 σ 평균 (`np.mean`) 0.0616705 · 0.0841235625 도 같다 (`docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783/post_stage1/t16_w1g_m3_mu25_v0025_12c_s101.json` · `docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783/post_stage1/t16_w1g_m3_mu25_v0025_12c_s202.json`).  교집합 창이 12c 제 창과 같기 때문이다 (§5).
- **10c 점 T_10_10 은 Stage 1 공식 값과 다른 양이다** (창 위끝을 잘랐다): s101 5.623430415867779 ↔ G0 5.588107571809236 (차 0.03532284405854291 · 상대 0.632 % · 분모 = G0) · s202 4.460394565106092 ↔ G2 4.451719986280841 (차 0.008674578825250912 · 상대 0.195 % · 분모 = G2).  등록 `rel_tau2_geom16` 꼴 (분모 = 둘 중 큰 값) 로는 0.6281 % · 0.1945 % 다 (우리 산술 · 12-15 반박 agy W1GDC-P3-01).  G0 = `docs/data/suyoung_3d_wave1f_20261211/tau2_geom16_all8.json` · G2 = `docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783/post_stage1/t16_w1g_m3_mu25_v0025_10c_s202.json`.
- 그래서 분해의 total 도 Stage 1 의 차와 다르다: s101 -0.5234152389791769 (분해 JSON) ↔ -0.48809239492063394 (G1 − G0 · 각자 제 창 · 우리 산술) · s202 -0.5579852479614082 ↔ -0.5493106691361573 (G3 − G2).  ⇒ 분해 숫자를 Stage 1 관문 (rel τ²_geom16 < 10 %) 에 대입하지 않는다.

### 3-4. 관찰 (판정 아님 · 부호 기술뿐 · 두 시드 · 이번 10c ↔ 12c 한 쌍)
- 두 시드 모두: 입자 10 → 12 (복셀 격자 고정) 증분은 v = 10 · v = 12 둘 다 음수 · 복셀 격자 10 → 12 (입자 고정) 증분은 p = 12 · p = 10 둘 다 양수 · 상호작용 칸은 음수다.  주 경로의 두 증분은 부호가 반대라 total 의 절댓값이 각 증분보다 작다.
- 등록 §3-3 대로 이것은 경로별 조건부 증분이고 가법 유일 분해가 아니다 (상호작용이 0 이 아니고 경로마다 크기가 다르다).  기전 귀속 · 연속체 수렴 · 다른 시드 · 다른 격자 쌍으로의 일반화를 하지 않는다.

## 4. 위생 · 봉인 방식
- 받은 파일 15 개를 그대로 넣었다 (가림 0).  사본을 넣기 전에 15 개 본문을 개인 경로 · 서버 이름 · 주소 꼴로 훑었고 0 건이었다.  동결 도구의 위생 검사 (`scan_archive_and_tree_hygiene`) 를 README 를 넣은 이 폴더에 돌린 결과 = HYGIENE_OK · 위반 0.  동결 검사는 `.out` 을 이름만 본다 — `.out` 4 개 본문은 위의 15 개 훑기와 Codex 반박 (W1G-DECOMP-1215 W1GD-03 · 15 개 전체 0 건) 이 따로 확인했다.
- 개행 = 15 개 모두 LF (CR 0 · BOM 0).  `.json` 은 `.gitattributes` 의 `text eol=lf` 대상이지만 이미 LF 라 바이트가 바뀌지 않는다.
- 멤버 권한 (`decomp_*.json` 0600) 은 git 이 담지 않는다 — 같은 것은 내용 (sha256) 이다.

## 5. 이탈 — 공통 창 (등록 밖 선택 · 분해 숫자가 나오기 전에 정함)
- **등록 문면**: §3-3 은 "동일 물리 창 (`[z_floor_box, z_after_load_box]`)" 으로 T(p, v) 를 내라고만 적었다.  10c · 12c 상태의 위끝이 다를 때 어느 창을 쓸지는 정하지 않았다.  (도구 리뷰 W1GT-06 의 처방 문구는 "불일치 시 분해를 거부하거나 등록된 공통 창으로 투영" 이었지만 등록에 공통 창이 없다 · `docs/reviews/codex_review_w1g_tools_20261211.md` W1GT-06.)
- **첫 제출 (기본 `require_match` · 허용 1e-4)** = 두 시드 모두 rc 2 `REFUSED_WINDOW_MISMATCH`.  파일 원문 사유:
  - s101 (`post_stage1_decomp/decomp_s101.json`): `vertical_window_mismatch:[0.025, 0.5541031535861497]!=[0.025, 0.5486419833252766] (tol=0.0001)`
  - s202 (`post_stage1_decomp/decomp_s202.json`): `vertical_window_mismatch:[0.025, 0.5353597321388153]!=[0.025, 0.5283273305355739] (tol=0.0001)`
  - 앞 칸 = 10c 상태 · 뒤 칸 = 12c 상태 (도구의 `windows_box` 순서).  바닥은 둘 다 0.025 로 같다.  위끝 차 (우리 산술) = s101 0.005461170260873116 (허용의 54.6 배 · 측면 20 µm 기준 0.1092 µm) · s202 0.007032401603241367 (70.3 배 · 0.1406 µm).  측면 20 µm = Stage 1 팔 영수증의 `box_um`.
- **다시 낸 것**: 같은 sbatch 에 `--common-window-mode intersect` 만 더해 408040 · 408041.  도구 규칙 = 공통 창 [max(바닥), min(위끝)] → s101 [0.025, 0.5486419833252766] · s202 [0.025, 0.5283273305355739] (JSON `common_window_box` · 둘 다 그 시드의 12c 창).  두 제출의 `windows_box` 는 같은 값이다.
- **분해 숫자 전에 정했다는 근거**: 거부 JSON 에는 창 값 · 사유 · 메모리 검사만 있고 분해 숫자는 없다 — 창 값을 본 뒤 교집합으로 다시 제출했다.  아래 두 기록은 첫 성공 종료보다 앞선다 (END = KST 가정).  개별 점의 최초 생성 · 열람 시각은 미확인이다 — 도구는 점을 차례로 만든 뒤 JSON 을 한 번에 쓴다 (12-15 반박 Codex W1GD-01).  시각 (KST · 리포 안 `.out` END 와 sacct 경과로 다시 얻는 값): 거부 잡 끝 12-14 16:49:16 → 다시 낸 잡 시작 16:51:25 ([추정] END − 경과 · sacct 사본에 Submit · Start 없음) → 첫 분해 숫자 = 408041 (s202) 끝 12-15 03:51:17 · 408040 (s101) 끝 05:27:08.  [봉인 때 본 멤버 수정 시각 · git 에 남지 않음] `intersect` sbatch 16:51:24 · s202 JSON 12-15 03:51:15 · s101 JSON 05:27:07 — 위와 맞는다.  리포 기록 = 커밋 `92fd1c6d8` (진행 기록 · 인계 문서 · 커밋 시각 2026-12-14 19:07:26 KST · "결과 보기 전에 정한 이탈" — 여기서 '결과' = 분해 숫자 · Stage 1 값과 거부 창 값은 이미 봤다) · 커밋 `94898c0de` (Stage 1 README §5 · author 시각 12-14 20:30:53 · committer 시각 21:05:55 KST) — 둘 다 첫 분해 숫자보다 앞선다.  (git 이 적은 시각은 자기 신고이고 push 시각은 이 자료로 확인하지 못한다.)
- **영향 (그대로 적음)**: 10c 두 점 (T_10_10 · T_10_12) 은 10c 침대 위끝을 0.1092 µm (s101) · 0.1406 µm (s202) 잘라 낸 창에서 계산됐다 (10c 창 높이의 1.03 % · 1.38 % · 우리 산술).  12c 두 점은 제 창 그대로다.  → §3-3 의 Stage 1 값과의 차.
- **같은 곳을 짚은 반박**: Codex P2-03 (원장 `W1GRC-P203`) · agy W1GS1-P2-04 (원장 `W1GRA-P204`) — `docs/reviews/codex_review_w1gs1_20261214.md` W5 · `docs/reviews/agy_review_w1g_s1_res_20261214.md` W5.  두 판정문은 Stage 1 봉인 (리뷰 핀 커밋 `d3f201e94`) 을 봤고, 반입 커밋 (`cfbc98a3f` · `23782719b` · 커밋 시각 12-14 20:12:35 KST) 은 제출 (16:51) 뒤다 — `intersect` 선택의 근거가 아니라 같은 지적이다.  agy 가 함께 적으라고 한 둘 (T(10,10) 이 Stage 1 값과 다름 · 수송 분해만으로 s202 기계 HOLD 원인이 닫히지 않음) 은 §3-3 · §0 에 적었다.

## 6. 확인 못 한 것 / 이상한 것
1. **입력 신원**: 분해 JSON 에는 입력 지문 칸이 없다 (상태 파일 경로 · sha256 · 도구 sha256 · 생산자 sha256 모두 없음).  sbatch 는 셸 변수 (`$PY` · `$T` · `$G0N` · `$O` · `$D`) 로 부르고 그 값은 묶음에 없다.  `--seed-label` 은 표지일 뿐이다 (Codex `W1GRC-P203` 지적과 같음).  묶음 안에 제출 전 입력 대조 (Codex 가 권한 상태 지문 · 시드 · 격자 · 입자 체적 확인) 기록도 없다.  간접 근거만 있다:
   - 12c 입력: T_12_12 의 τ² 와 σ 평균이 Stage 1 G1 · G3 와 비트 같다 (같은 창 · 같은 격자 · 같은 16 위상) — Stage 1 과 같은 상태라는 것과 맞는다 (해시 대조는 아니다).
   - 10c 입력: 같은 창에서 견줄 값이 없다.  창 위끝만 맞는다 — s202 = Stage 1 `docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783/post_stage1/t16_w1g_m3_mu25_v0025_10c_s202.json` 의 `window_box` 와 모든 자릿수가 같다 · s101 = Wave 1F G0 영수증 (`docs/data/suyoung_3d_wave1f_20261211/return_402802/out/w1f_m3_mu25_v0025_10c_s101.json`) 의 `z_after_load_box` 0.554103 (6 자리) 와 맞는다 (G0 위끝의 전 자릿수는 이 커밋 전 리포에 없다).
   - ⇒ 입력 지문 대조 = [미확인].
2. **점마다 쓴 복셀 격자 (nx · ny) · 창 · 16 위상 행 · 수렴 수 (`n_converged`)** 는 JSON 에 없다 (도구가 점 요약에서 뺀다 · `fv_converged` 는 16/16 여부 하나).  T(p, v) 의 격자 배정은 도구 코드로만 읽힌다 (10c 격자 200 × 200 · 12c 240 × 240 은 Stage 1 영수증 값이고 분해 JSON 에는 없다).  그래서 점 값 (`tau2_geom16` · σ 평균) 자체는 이 JSON 만으로 다시 계산할 수 없다 — 다시 계산되는 것은 차 · 상호작용 · 공통 창이다.
3. **표지 칸**: 분해 JSON 에는 `label` · `physics_result` · `stage3_go` · `three_dimensional_go` · `z_alignment_tested` 칸이 없다 (`role: diagnostic_only` 만 있다).  위 표지는 이 README 가 붙인 것이다.
4. **묶음 자체**: 크기 · sha256 은 반입 세션이 잰 값이다 (§1).  멤버 수정 시각은 푼 파일에서 읽었다 (tar 가 보존했다고 보고 읽음) — git 에 남지 않아 리뷰어가 리포에서 다시 볼 수 없다.
5. **시각대**: `.out` END 에 시간대 표기가 없다.  KST 로 읽은 근거는 멤버 수정 시각 (UTC) 과의 9 h 차 (위 4 와 같은 한계) 와, 결과 전에 적힌 Stage 1 README §5 의 제출 시각 기록 (12-14 16:5x KST) 과 맞는다는 것이다 (§1).
6. **메모리 검사**: JSON 의 `ram_preflight` 는 맨 앞 한 번 (작업량 `12c_compacted` · 필요 32 GiB · 가용 약 63.96 GiB · 한계 항 = Slurm 남은 양) 뿐이다.  점마다의 검사 결과는 남지 않는다.
7. **어긋남은 찾지 못한 것 (확인한 범위)**: 잡 번호 (sacct · `.out` 파일 이름 · 잡 이름 · TASK) · 시드 표지 (JSON `seed` · 파일 이름 · 잡 이름) · 창 (두 제출 같음 · Stage 1 과 맞음) · rc (JSON · `.out` RC · sacct 종료코드) 사이에 어긋남은 없었다.
8. **창의 이산 경계** (12-15 반박 Codex W1GD-02 · agy W1GDC-P2-02): 공통 창과 절삭량은 연속 입력 좌표 기준이다.  복셀 외곽과 FV 첫 · 끝 층 중심 간 거리는 격자별로 달라질 수 있다 (생산자 = 높이 ÷ dx 를 정수 층으로 반올림 · FV 정규화 = nz − 1).  두 반박이 짚은 예 [반박자 직접 재현 · 우리 재계산 안 함]: 층 수 10c / 12c = s101 105 / 126 · s202 101 / 121 (10c 는 원래 106 · 102 층에서 한 층 잘림) · 원래 입자 체적 (`pvol`) 을 그대로 두고 격자만 바꾼 10c → 12c 합성 리플 0.953–1.024 · JSON 에 `phi_se_voxel` · C1R (`run_c1r=False`) 칸 없음.
9. **도구 입력 대조 · 실패 종료코드** (agy W1GDC-P2-01 · 동결 도구라 고치지 않음): 도구는 두 입력의 짝 (nx10 < nx12 · `pack_sha256` · 시드) 을 대조하지 않고, 점 안 `fv_converged=False` 에도 rc 0 을 낸다 · 처음 RAM 검사 인자를 점마다 다시 쓴다.  이번 4 점은 모두 16/16 수렴 · 관통이라 숫자 영향 없음 (두 반박 확인).
10. **메모리 · 실행 환경** (agy W1GDC-P2-03): `MaxRSS` · `ru_maxrss` · Submit / Start · Python · NumPy 판이 sacct 사본과 JSON 에 없다 — 실측 최대 메모리 = 미확인 (6 과 같은 한계).

## 7. 바뀌는 것 · 안 바뀌는 것
- **안 바뀐다**: Stage 1 판정 · 사유 (`s202:d_phi=0.010800>=0.01` · `s202:rel_tau2_geom16=0.123393>=0.1`) · `stage2_eligible = false` · 문턱 · 등록 §3-3 규약 · Stage 2 · 14c · 16c 중지 · 표지 · Wave 1F 봉인 자료 · 동결 도구 (0 바이트 무변경).
- **새로 생긴 것**: 보고 전용 진단 숫자 (§3) · 공통 창 이탈 기록 (§5).
- **하지 않는 말**: 격자 수렴 · 입자 해상도 (또는 복셀 해상도) 가 원인 · 공통 창에서 다시 낸 상대차로 하는 새 판정 · 문턱 대입.

## 8. 다음
- 두 창 반박 (Codex · agy 같은 요청서 · 요청 ID W1G-DECOMP-1215 · 요청서 = 다음 커밋).
- ✅ 12-15 두 창 반박 = 둘 다 GO (Codex P1 0 · P2 2 · P3 1 · agy P1 0 · P2 3 · P3 3 · 대조표 `docs/reviews/rebuttal_compare_w1gdecomp_20261215.md` · 원장 `W1GDC-*` · `W1GDA-*` · `W1GDI-01`).  두 판정의 문장 제안을 이 README 에 넣었다 (§3-3 · §4 · §5 · §6 · 머리) — 숫자 · 판정 · 해시 · 받은 파일 15 개는 그대로.
- 원장 처분 · 1저자 결정 대기 (Stage 1 README §5 의 REQ3-01 Q7) 는 본 세션 몫이다 — 이 커밋은 원장 · 공유 기록을 건드리지 않는다.
