# 반박 리뷰 요청 (Codex · agy 두 창) — 수영 3D Wave 1H 결과 전 등록 v0.1 + 새 도구 (W1H-PREREG-1215)

- 리뷰 핀 = 첫 프롬프트에 적은 커밋 (이 요청서가 들어 있는 커밋 · 가지 claude/stoic-knuth-NObVQ-backup).
- **요청 ID** = W1H-PREREG-1215.
- **대상**:
  1. 등록 `docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md` (v0.1 · §8 = 1저자 12-15 비준 · 발사 기록).
  2. 새 도구 `scripts/suyoung_3d_wave1h.py` (sha256 `c19de0441508b16da6b5bc1195f15b48fd89c43590754fa814056d24b95c2b9d`).
  3. 시험 `scripts/test_suyoung_3d_wave1h.py` (요구 시험 15 · 동결 간극 증인 4 · CLI 연기 1 · 무거운 1 = `W1H_HEAVY=1`).
- **읽기만 (바꾸지 않음 · 등록 머리의 sha256)**: 잠긴 생산자 `scripts/suyoung_3d_am_benchmark.py` · `scripts/suyoung_3d_stage4_dev.py` · `scripts/additives.py` · 동결 Wave 1G 도구 `scripts/suyoung_3d_wave1g.py` · 봉인 자료 `docs/data/suyoung_3d_wave1g_stage1_20261214/` · 분해 진단 `docs/data/suyoung_3d_wave1g_decomp_isect_20261214/`.
- **지금 상황**: 1저자가 12-15 에 등록을 비준하고 발사 GO 를 줬다.  계산 서버 실행과 이 반박은 **나란히** 간다 (등록 §8).  GPU 두 팔은 잠긴 생산자만 돌리고, 새 도구는 그 앞뒤 점검 · 후처리 · 평가에 쓰인다 — 그래서 **결과 (서버의 post/eval_w1h.json) 가 나오기 전에** 짚어 준 결함은 등록 §8 절차로 고칠 수 있다.
- **반박 창** = Codex 반박 · agy 반박 두 창에 같은 요청서를 보낸다.
  - 이번 회차의 다른 창 판정문은 리포에 있어도 열어 보지 않는다 (독립).  Wave 1G 회차의 지난 판정문 (`docs/reviews/rebuttal_compare_w1gdecomp_20261215.md` 가 가리키는 것) 은 배경으로 읽어도 된다.
  - agy 판정에는 Antigravity 표지를 단다 (Codex verified 아님).  두 판정은 본 세션이 대조표로 정리한다.
- **표지 (그대로)**: `DEVELOPMENT_DATA_ONLY / WAVE1H_M3_12C14C_CONV_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `z_alignment_tested: false` · `contact_area_role: "diagnostic_only"`.

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 (이 리뷰) | 닫지 않는 것 |
|---|---|
| 새 도구가 등록대로 동작하는가 — 특히 **틀린 입력 · 틀린 창 · 틀린 격자 · 기술 결함이 `GO` 로 새는 길**이 있는가 | Wave 1G Stage 1 판정 (`SCIENTIFIC_HOLD` 그대로) · Wave 1F 판정 |
| `14c` 생산자 인자가 같은 시드 `12c` 팔과 다섯 칸만 다른가 (비교 가능성) | 문턱 · `τ²_geom16` 정의 · 판정표 · 우선순위 (1저자 결정 · 바꾸지 않는다) |
| `12c` 재사용 해시 핀 · 결속 재계산이 입력 신원을 실제로 닫는가 | 연속체 수렴 · `16c` · 새 시드 · 분해 진단 실행 |
| 제 창 규칙 (§3-2) 을 도구가 강제하는가 · 이산 경계 한정 문장이 맞는가 | 원장 항목의 닫힘 (반입 뒤 본 세션) |
| 등록 §2 의 직접 산출 숫자 (격자 · 점 수 · `dt` · VRAM 어림 · 걸음) 가 리포 코드로 다시 얻어지는가 · `[추정]` 표지가 제자리인가 | 계산 서버 실행 (리뷰어는 서버에 접속하지 않는다) |
| 사후 설계 표지 (등록 머리) 가 정직한가 · §8 의 '발사 뒤 · 결과 전' 절차에 빈틈이 있는가 | 동결 Wave 1G 도구의 같은 한계 (그 도구는 고치지 않는다) |

## 1. 보아 줄 것 (질문)

| # | 질문 | 자리 |
|---|---|---|
| **Q1** | `PRINT_ARM_ARGS` 의 `14c` 인자 목록이 같은 시드 `12c` 팔 (Wave 1G 수신의 인자) 과 `--cells` · `--name` · `--out` · `--save-state` · `--label` 다섯 칸만 다른가.  공통 인자 하나라도 다르면 짝 비교가 무너진다. | 등록 §1 · §1-2 · 시험 `test_01` · `test_02` |
| **Q2** | `VERIFY_REUSE` + 결속 재계산 (`RUN_TAU2_16` 를 같은 `.npz` 에 다시 → 봉인 `t16` 과 칸마다 같아야) 이 입력 신원을 닫는가.  수신 · `t16` · `.npz` 중 하나를 바꾼 반례가 모두 `TECH_ERROR` 가 되는가.  4 자리 저장값 비교가 환경 차 (BLAS · 스레드) 에 너무 엄격해 정직한 실행을 거부할 수 있는가 (등록은 그때 1저자에게 올린다고 적었다). | 등록 §1-1 · 시험 `test_09` – `test_11` |
| **Q3** | 제 창 규칙: 평가기가 팔마다 `window_box` = 수신 `[z_floor_box, z_after_load_box]` (허용 `1e-6`) · `vox_nx, vox_ny` = 수신 격자 · `state = load` · `r_gb = 0` 를 확인하는가.  공통 창 (`intersect` · `require_match`) 꼴로 자른 값이나 다른 격자로 낸 값이 통과하는 길이 있는가. | 등록 §3-2 · 시험 `test_15` |
| **Q4** | VRAM 사전 점검: 배정 장치 빈 메모리 ≥ 20,480 MiB 와 '첫 줄 기준 생산자 상한 ≥ 13.285 GiB' 가 생산자 식 `min(18, 0.85 × total, 0.90 × free)` 과 맞는가.  1 장 잡에서 `nvidia-smi` 첫 줄이 배정 장치가 아닐 때 (서버 설정에 달림 · 등록 [미확인]) 틀린 통과 · 틀린 거부가 나는가. | 등록 §2-3 · 도구 `PREFLIGHT_VRAM` |
| **Q5** | `EVAL_W1H` 판정: 동결 Wave 1G 관문 함수를 그대로 부르는가 · 두 시드 엄격 AND · 시드 평균 상쇄 없음 · `TECH_ERROR > SCIENTIFIC_HOLD > GO` · 비관통 · `C1R` · 원점 처분표가 Wave 1G 와 같은가.  `TECH_ERROR` 나 `SCIENTIFIC_HOLD` 가 `GO` 로 바뀌는 입력이 있는가 (작은 합성 반례로). | 등록 §3-1 · 시험 |
| **Q6** | 입력 지문: `RUN_TAU2_16` 이 팔 이름 ↔ `.npz` 격자 ↔ 등록 기하 ↔ 기대 sha256 을 배열을 읽기 전에 대조하는가 · 계산 중 파일이 바뀌면 `TECH_ERROR` 인가 · 출력에 경로 · 계정이 남지 않는가. | 등록 §4-2 · §4-3 |
| **Q7** | 등록 §2-1 직접 산출 (격자 `[280, 280, 269]` · 점 69,020,179 · `dt` 9.476899e-5 · `k_floor` 7 · VRAM 필드 하한 13.2846 GiB 등) 이 리포 코드로 다시 나오는가 (무거운 시험 `W1H_HEAVY=1` · CPU 약 1 분 · RAM 약 4.5 GB).  §2-2 어림이 `[추정]` 으로 표지돼 있는가. | 등록 §2 |
| **Q8** | 등록 §8 의 '발사 뒤 · 결과 전' 절차: 도구가 바뀌었을 때 GPU 팔을 그대로 두는 조건 · CPU 단계를 다시 도는 조건에 결과를 본 뒤 고를 여지가 남는가. | 등록 §8 |

## 2. 돌릴 명령 (서버 없이 · 리포 안에서)

```bash
python3 scripts/test_suyoung_3d_wave1h.py                       # 20 통과 + 무거운 1 건너뜀 (요청자 보고)
W1H_HEAVY=1 python3 scripts/test_suyoung_3d_wave1h.py           # 무거운 1 포함 (CPU 약 1 분 · RAM 약 4.5 GB)
python3 scripts/suyoung_3d_wave1h.py --check-w1h                # 도구 자체 점검
python3 scripts/test_suyoung_3d_wave1g.py                       # 동결 Wave 1G 시험 20/20 그대로인지 (요청자 보고)
sha256sum scripts/suyoung_3d_wave1h.py scripts/suyoung_3d_wave1g.py scripts/suyoung_3d_am_benchmark.py scripts/suyoung_3d_stage4_dev.py scripts/additives.py
```

- 요청자 환경 = Python 3.11.18 · NumPy 2.4.6 (컨테이너).  계산 서버 venv 판은 다르다 (Wave 1G Stage 1 과 같은 venv) — 판 차이로 갈릴 수 있는 곳을 짚어 주면 좋다.
- 시험 정직 기록 (등록 §4-1): 요구 시험 일부는 도구를 쓰며 API 에 맞춰 고쳤고, 고친 판을 도구 없이 다시 실패시켜 보지 않았다 · 변이 15 개 중 14 개를 잡음 (남은 1 = 등가 변이).

## 3. 지킬 것

- 서버에 접속하지 않는다 · 잡을 내거나 취소하지 않는다 · 새 시뮬레이션 런 없음 (CPU 시험 · 작은 합성 반례만).
- 문턱 · 정의 · 판정 · 숫자를 바꾸지 않는다.  잠긴 생산자 · 동결 도구 · 봉인 자료는 0 바이트 무변경.
- **열지 말 것** (제한 자료): Rint ② σ `verdict_results.json` · W_ad 23 런 ③ 판정 · 트랙 B 12-07 54 런 결과 (팔별 결과값 · 결과 JSON · CSV · 요청3 현황 문서의 결과 행) · `docs/reviews/w_ad_req04_order_estimate_20261208.md`.
- 판정문 · 증거에 서버 주소 · 포트 · 계정 · 개인 경로 · 노드 이름 · 서버 별칭 · 개인 이름을 쓰지 않는다 (이 트랙 문서는 서버 별칭도 쓰지 않는다 · `W1F-06`).
- HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만.  P2 · P3 = 알려진 한계로 적는다 (11-16 실행 우선).
