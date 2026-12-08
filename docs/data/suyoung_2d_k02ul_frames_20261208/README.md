# 수영 2D K02 탈압 한 짝 — 입자 위치 프레임과 함께 다시 돌리기 (hit2 · 12-08)

> **표지**: **개발 자료 · 영상 그림용 · 판정에 쓰지 않음** (`DEVELOPMENT_DATA_ONLY` · `VIDEO_FIGURE_ONLY` · `used_for_verdict: false` · `physics_result: false` · `slim_3b_n64: true` · `stage3_go: false` · `three_dimensional_go: false`).  A/F 상대 비교 전용 · 탈압 값 아님 · 2D 숫자 · 부호를 3D 로 옮기지 않는다 (결정안 r1 §5).  이 런은 12-07 묶음 판정 `K02UL_UNDET` 를 바꾸지 않는다 — 같은 등록의 두 팔을 같은 코드 · 같은 인자로 다시 돌려 입자 위치만 더 적는다.

## 0. 이번에 하는 것 / 하지 않는 것

| 하는 것 | 하지 않는 것 |
|---|---|
| `K02UL_A05_g16_s303` · `K02UL_F05_g16_s303` 다시 돌리기 (핀 드라이버 `run_3b_arm` · K02 러너와 같은 인자) + 위치 프레임 · 새 trace.csv 18 열 = 12-07 trace 대조 (비트 같음 또는 첫 차이) | 판정 · 새 팔 · 행정 연장 (안 라) · 영상 렌더 · 원장 · 게이트 단계 연결 (메인 몫) · 웹앱 (해당 화면 없음) |

## 1. 고른 짝 — s303 · g16 (A05 · F05)

- 판정 격자 = g16 (L_s 가 g16 으로 정의 · 결정안 r1 §3) · 시드 판정 = **밴드 안** (결정된 시드 · 미정 s101 아님).
- 두 팔 모두 `SEPARATED` 이고 경계 문턱 u 0.95 에서 가장 멀다: u = A 0.623335 · F 0.836254 · 분리 뒤 남은 확인 6,619 · 2,878 걸음 (12-07 README §3).  s202 g16 A 는 u 0.920791 (남은 1,398) 로 문턱에 더 가깝다.
- 가압 구간이 hit2 에서 A-2C 기록과 비트 같았다 (`SAME_ENV` · `sha_equal=true`) — 같은 기계 재현 실적이 있는 팔.
- 되튐 차가 그림에서 보인다: e = A 0.111237 · F 0.148126 (F 가 더 튐 · 상대 비교 · 탈압 값 아님).

## 2. hit2 에서

1. `docs/data/suyoung_2d_k02ul_frames_20261208/block.txt` 를 통째로 붙여 넣는다 (912 줄 · 46,076 바이트 · md5 e703c9880cbdcafa45c95f6c3ee3218c).  블록이 하는 일 = `set +H` → 해석기 고정 `PY=${PY:-$HOME/mpm_venv/bin/python3}` → `~/k02ul_frames_20261208/` 에 파일 둘 (도구 `k02ul_frames.py` = `scripts/suyoung_2d_k02ul_frames.py` · 셸 `k02f.sh`) → 두 md5 가 맞을 때만 `check && start` → `status`.  check 가 하나라도 어긋나면 본 런은 뜨지 않는다.
2. 보기: `watch -n 60 bash ~/k02ul_frames_20261208/k02f.sh status` (팔마다 한 줄 = step / 12-07 걸음 수 · 국면 · 프레임 수 · 경과 · 남은 어림).
3. 끝나면: `bash ~/k02ul_frames_20261208/k02f.sh verify` (새 trace.csv 를 12-07 원본과 칸마다) → `bash ~/k02ul_frames_20261208/k02f.sh collect` (`~/k02ul_frames_20261208_return.tgz` + sha256 · 연구실 PC 로 옮길 것).
4. 멈춤 (1저자만): `kill -- -<pid>` (`pids/<팔>.pid` 첫 칸 · 팔마다 setsid 로 따로 띄워 pid = 프로세스 그룹).  다시 하려면 `out/<팔>*` · `pids/<팔>.pid` 를 옮긴 뒤 (도구는 덮지 않는다).

## 3. check 가 보는 것 (하나라도 ⛔ 면 띄우지 않음)

| 단계 | 기준 |
|---|---|
| 도구 | `k02ul_frames.py` md5 = `k02f.sh` 의 PY_MD5 |
| 해석기 | `$PY -I -B` 의 python **3.14.4** · numpy **2.5.5** (12-07 K02 런 · A-2C arm_meta 와 같은 판) |
| 스레드 | OMP · OPENBLAS · MKL · NUMEXPR = 비어 있음 또는 1 (도구가 numpy 전에 1 로 둔다) |
| 코드 핀 | 코드 핀 `7b311b1e5` 의 10 파일 sha256 10/10 (드라이버 둘 · 엔진 원천 7 · step1 드라이버) → `code/` 로 복사해 그것만 쓴다 |
| 디스크 | 여유 ≥ 2 GB |
| 앞 100 걸음 시험 | 두 팔을 100 걸음 (가압만 · 프레임 매 50 걸음 = 0 · 50 · 100) 돌려 trace 가 12-07 trace 의 앞 102 줄과 **비트 같음** — 원본이 있으면 칸마다 · 없으면 도구에 적힌 그 102 줄의 sha256 (12-07 회수 full 묶음에서 잼) |

- 코드 폴더 찾기: `K02F_CODE=<폴더>` 가 있으면 그것 · 없으면 `~` 아래 (깊이 6 · 숨은 폴더 · site-packages 뺌) `scripts/suyoung_planA_step2_driver.py` 를 가진 폴더 가운데 10 파일 sha256 이 다 맞는 첫 폴더 (12-07 에 받은 폴더면 된다 · 그 폴더는 건드리지 않는다).  못 찾으면 연구실 PC 체크아웃에서:

```bash
cd <리포 체크아웃>
git archive 7b311b1e5 scripts/dem_suyoung_sf2d_dev.py scripts/suyoung_u6_first_dev.py scripts/suyoung_multicontact_dev.py scripts/suyoung_u6b_dev.py docs/reviews/suyoung_floor_contact_20261123/material_floor.py docs/reviews/suyoung_u6a_gates_20261123/gap_kernel.py docs/reviews/suyoung_u6b_setting2_20261123/setting2_u6b.py docs/reviews/suyoung_next_registrations_20261125/driver/driver.py scripts/suyoung_planA_step1_driver.py scripts/suyoung_planA_step2_driver.py | gzip > k02f_code_7b311b1e5.tgz
scp k02f_code_7b311b1e5.tgz <hit2>:
# hit2
set +H; mkdir -p ~/k02f_code_7b311b1e5 && tar -xzf ~/k02f_code_7b311b1e5.tgz -C ~/k02f_code_7b311b1e5 && bash ~/k02ul_frames_20261208/k02f.sh check && bash ~/k02ul_frames_20261208/k02f.sh start; bash ~/k02ul_frames_20261208/k02f.sh status
```

- 12-07 원본 trace: `~/k02ul_20261207/<팔>/trace.csv` (12-07 작업 폴더) 또는 `~/k02ul_full.tgz` 안 (`K02F_ORIG` · `K02F_ORIG_TGZ` 로 바꿀 수 있음) · sha256 이 12-07 기록 (`docs/data/suyoung_2d_k02ul_20261207/<팔>/result.json` 의 trace_sha256) 과 같을 때만 쓴다.  없으면 sha256 만으로 대조 (비트 같음 판단은 같고 첫 차이 칸만 못 짚는다).

## 4. 나오는 것 (`~/k02ul_frames_20261208/`)

| 자리 | 내용 |
|---|---|
| `out/<팔>/` | 핀 드라이버가 쓴 trace.csv · result.json · receipt.json (12-07 팔 폴더와 같은 꼴) |
| `out/<팔>.frames/` | `static.npz` (se_ids · se_volume · am_radius · lo · width · h0 · grid · dt) · `f_<k>.npz` (k · phase 0/1/2 · height · se_x float32 · se_J float32 · am_x · am_theta) · `frames_manifest.json` (프레임마다 sha256) |
| `out/<팔>.receipt.json` · `.receipt.verdict` | 도구 영수증 (표지 · 인자 · 코드 10 파일 sha256 · 환경 · 시간 · 결과 요약 · trace 대조) · 한 줄 판정 (EXACT_MATCH · DIFFERENT 첫 차이 · NO_REFERENCE · DRIVER_ERROR) |
| `smoke/<시각>/` · `check_ok` | 앞 100 걸음 시험 (같은 꼴) · check 통과 기록 |
| `logs/` · `pids/` · `code/` · `orig/` | 로그 · pid + 시작 시각 · 핀 코드 사본 · (tgz 에서 꺼낸) 12-07 원본 trace |

- 프레임 = 0 걸음 · 매 100 걸음 · 마지막 가압 걸음 · 마지막 걸음.  같은 궤적이면 A 365 장 (36,248 걸음 · 마지막 가압 18,677) · F 358 장 (35,512 · 17,941) [우리 산술] → 30 fps 로 약 12 s.
- 크기 [추정]: 한 장 ≈ 198 kB (SE 물질점 16,313 · se_x 130 kB + se_J 65 kB) → 두 팔 ≈ 143 MB + trace 22 MB.
- se_J = SE 탄성 변형 기울기의 det (이 3b SE 는 항복 없음 · YIELD inf) — 색칠용 · 잰 물성 아님.  위치는 float32 (그리기용 · 다시 계산용 아님).

## 5. 시간 [추정]

- 12-07 hit2 실측: A05 g16 s303 8,422 s · F05 8,288 s (약 2.3 h · 12 팔 동시 · 0.232–0.233 s/걸음).  두 팔만 돌면 같거나 더 짧다 → **약 1.5–2.5 h** (+ check 의 앞 100 걸음 시험 약 1 분).
- 프레임 부담: 이 컨테이너에서 매 걸음 기록해도 걸음당 −2.5 – +4.5 % (`evidence/frames_on_off_300steps_this_container.md`) · 매 100 걸음이면 무시할 만하다.
- RAM ≈ 0.2 GB/팔 (12-07 arm_receipt max_rss 195 · 197 MB) · CPU 2 코어 (hit2 CPU 20 · RAM 상한 88 GB 에 견주면 작다).

## 6. 기본 길 (프레임 끔) = 비트 그대로 · 켬도 trace 같음의 근거

- 핀 파일은 바이트 그대로 (드라이버를 고치지 않았다 · K02 러너 · A-2C 러너 · A-2B 러너가 sha256 으로 핀) — 도구는 10 파일 sha256 을 대조한 뒤에만 드라이버를 올린다.
- 기본 길 = `run_3b_arm(engine, **K02 인자)` 한 번 (인자 = `scripts/run_stepA2d_k02ul.py` 의 driver_call_kwargs 와 12 팔 모두 같음 · 시험 A3).
- 켬 = 같은 호출 동안만 모듈의 `CoupledMPMDEMState` 를 하위 클래스로 바꾼다 — 원래 `__init__` · `step` 을 먼저 부르고 그 뒤 상태를 **읽어 복사**만 한다 · 끝나면 (예외 때도) 되돌린다.

## 7. 시험 (고치기 전 → 뒤)

| 판 | 결과 | 증거 |
|---|---|---|
| 도구 없음 (시험 먼저 커밋) | `ModuleNotFoundError: suyoung_2d_k02ul_frames` | `evidence/before_wrapper_absent.txt` |
| 도구 · `scripts/test_suyoung_2d_k02ul_frames.py` | **29 OK** (12-07 묶음 있을 때) · 27 OK + 2 건너뜀 (없을 때) · 약 30–35 s | `evidence/after_tests_with_bundle.txt` · `evidence/after_tests_no_bundle.txt` |
| 변이 13 (보호 하나씩 깨고 지목 시험 · 원본 sha256 되돌림 확인) | **13/13 잡음** | `evidence/mutation.txt` |
| 실제 핀 물리 300 걸음 · 켬 (매 걸음) ↔ 끔 | 두 팔 trace 바이트 같음 | `evidence/frames_on_off_300steps_this_container.md` |
| 이 컨테이너에서 블록 붙여넣기 (판 확인만 꾸밈 · 원본 trace 있음 · 2 걸음) | 앞 걸음이 12-07 과 끝자리 다름 → check ⛔ → 본 런 안 뜸 (fail-closed) | `evidence/demo_failclosed_this_container.txt` |

- 시험 묶음: A 핀 · 인자 6 (10 파일 하나씩 바꿔도 잡힘 · 12 팔 인자 = K02 러너 · 12-07 trace sha256 = 기록) · B 각본 물리 5 (가압 → 탈압 끝까지 핀 드라이버 그대로 · 끔 = 직접 = 켬 세 파일 바이트 같음 · 프레임 자리 · 내용 · 예외 뒤 되돌림 · 읽기만) · C 실제 핀 물리 3 (A05 · F05 g12 s303 짧은 접두 · 0 걸음 프레임 = 다시 뿌린 물질점 · 12-07 접두 sha256) · D 대조기 5 · E 블록 · 셸 10 (가짜 HOME · 가짜 해석기 · 판 다름 · 깨진 붙여넣기 · 코드 없음 · 코드 한 바이트 다름 · 기준 없음 · 시험 실패 뒤 start 거부 · 띄움 인자 · 두 번째 start 거부).
- 시험은 긴 본 런을 띄우지 않는다 — 진짜 해석기로 넘기는 모드에서도 `--max-steps` 없는 run 은 가짜 해석기가 거부한다 (`SELF-223` 꼴 방지).

## 8. 한계 · 미확인

- **비트 같음은 hit2 판에서만 보일 수 있다.**  이 컨테이너 (python 3.11.18 · numpy 2.4.6) 에서는 기록기 없이도 step 2 의 `mean_abs_theta_AM_rad` 가 12-07 과 끝자리 (상대 2.7e-15) 에서 다르다.  hit2 에서 같을지는 check 의 앞 100 걸음 시험이 본 런 전에 보고, 끝의 verify 가 전 구간을 본다 — 12-07 에 hit2 가 A-2C 가압 구간 (다른 러너 · 다른 프로세스) 을 비트로 재현한 것은 유리한 근거일 뿐 보증이 아니다.
- 기록기는 상태를 읽기만 한다 — 각본 물리 전 구간 · 실제 물리 300 걸음 (A · F) 에서 trace 바이트 같음을 봤다.  본 런 전 구간 (3.6 만 걸음) 의 증명 = hit2 의 verify.
- 프레임에 SE 원판 경계 · 접촉력은 없다 (위치 · det F · AM 회전만).  영상 렌더 도구는 이 묶음에 없다.
- 한 장의 se_x 는 float32 다 (그리기에는 충분 · 다시 계산하거나 비트 대조에는 쓰지 않는다).
- K02 러너의 운영 주의 (`K02R-P201` · `K02R-P301`) 중 해당되는 것: 멈춤 = 프로세스 그룹 · 이 도구는 코드를 `code/` 로 복사해 쓰므로 원래 체크아웃의 `git pull` 은 이 런에 닿지 않는다.

## 9. K02UL_UNDET 다음 단계 (등록 문서 읽기 · 결정안 r1 `docs/reviews/suyoung_2d_k10g24_k02unload_decision_20261206.md`)

- 처분 (§3 처분 셋째 줄): `UNDET` → **방향 문장 없음** (미정 사유 `s101 = NEAR_CAP_MARGINAL(A12)` · 한쪽 경계 기술 보고만 같이 적는다).
- 순서 (§4): 단계 1 = K02 탈압 12 팔 → 회수 · 대조 → **끝 (단계 2 없음)** — K10 g24 는 1저자 12-06 Q1 로 생략.  등록된 다음 런은 없다.
- 잠금 2 (§3 처분 끝 줄 + 1저자 12-07 Q2): 미분리 시드 ≥ 2 또는 s101 절단이면 — **경계 (NEAR_CAP_MARGINAL) 로 미정인 시드도 센다** — 행정 연장은 **별도 등록 (agy Q6 의 안 라) 으로만**: 핀 드라이버의 0.15 W 를 바꾸지 않으므로 새 코드 · 시험 먼저 · 반박 · 1저자 GO.  이 런의 판정 (미정) 은 그 등록으로 고치지 않는다 (새 등록이 새 판정).  12-07 요약 `lock2_condition = true` — 걸렸다.
- §7: s101 의 방향은 0.15 W 행정으로 가를 수 없다 — 답은 행정을 늘린 안 라 등록에서만 나온다.
- ⇒ 지금 hit2 에서 돌릴 **등록된** 다음 런은 없다.  안 라를 열지 = 1저자 (열면 새 등록 문서 → 시험 먼저 → agy 반박 → 1저자 GO 뒤에야 hit2).  이 영상용 런은 그 어느 것도 아니다.

## 10. 1저자가 정할 것

| # | 질문 | 권고 |
|---|---|---|
| Q1 | 이 블록을 hit2 에서 돌릴지 | 돌린다 — 판정 무관 · CPU 2 · 약 1.5–2.5 h · check 가 판 · 코드 · 앞 100 걸음을 먼저 본다 |
| Q2 | 안 라 (행정 연장 별도 등록) 를 열지 | 지금은 열지 않는다 (2D K02 는 등록대로 마감 · s101 의 답이 필요해질 때 새 등록) — 1저자 |
