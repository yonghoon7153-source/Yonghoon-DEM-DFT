# Codex 독립 초소형 최종 종결 재확인 요청서 — `W1G-TOOLS5-1213` (직전 `W1G-TOOLS4-1213` 평가기 `GO` 무변경 보존 + 실행 블록 잔여 P1 2건 `W1GT-07` · `W1GT-08` 및 P2 `T4-N01` 최종 폐쇄 검증)

- **요청일**: 2026-12-13 · **요청 대상**: Codex 독립 반박 창 (로컬 클린 클론 반입 검증)
- **선행 독립 리뷰 반입**: `CODEX_W1G-TOOLS4-1213` (**평가기 동결 GO 유지 / 비식별 실행 블록 동결 HOLD**, `6/8 CLOSED` · 잔여 `P1 = 2 (W1GT-07, W1GT-08)` · 비차단 `P2 = 1 (T4-N01)`, 커밋 `#137` 14a68fc14f7f76a14b920a4e1b4eda5a638cf6bf, stable patch-id 0e3c6280726dc960fb73639c69f696fd65d88708 보존)
- **고정 범위 라벨**: `DEVELOPMENT_DATA_ONLY / WAVE1G_M3_10C12C_CONV_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `z_alignment_tested: false` · `contact_area_role: "diagnostic_only"` (`contact_area_gated: false`)
- **심사 범위 (초소형 최종 확인)**:
  - **이미 `GO` 인 평가기 (`scripts/suyoung_3d_wave1g.py`, `scripts/make_suyoung_3d_wave1g_block.py`, `scripts/test_suyoung_3d_wave1g.py`)**: **`W1G-TOOLS3/4-1213` 대비 0 바이트 무변경 보존 확인**.
  - **판정 대상**: `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/w1g_run.sh` 및 `w1g_block.txt` (비식별 실행 블록) 의 `W1GT-07` · `W1GT-08` · `T4-N01` 최종 폐쇄 및 **실행 블록 동결 적합성 (`GO` / `HOLD`)**.
  - **비대상**: 실제 Stage 1/2 GPU 본 실행 발사 및 원격 접속 (별도 1저자 승인 대상 · 생산 GPU 실행 0건 · 원격 접속 0건).

---

## 1. 시험 우선(Tests-First) 커밋 이력 및 대상 파일 SHA-256

1. **직전 Codex 리뷰 반입 (`#137`)**: 14a68fc14f7f76a14b920a4e1b4eda5a638cf6bf (`stable patch-id` 0e3c6280726dc960fb73639c69f696fd65d88708)
2. **시험 우선 적색 상태 커밋 (`#138`)**: 8a6ffdef25be02d0454fa31149177a06238a9e13
   - `scripts/test_suyoung_3d_wave1g_block.py` (`test_06`) 추가 및 기존 정상 대조 픽스처(`test_02`/`04`/`05`)에 평가기 명시적 범위 제한 4필드 반영 → 실행 시 `Ran 6 tests — FAILED (failures=1)` (`partial/.../w1g_m3_mu25_v0025_12c_s101.json` 혼입 적색 재현).
3. **최종 종결 구현 커밋 (`#139`)**: f38854ce0bfd73100fe313be8015d28b15072ed2
   - 변경 파일: `w1g_run.sh`, `w1g_block.txt` 2개뿐 (`scripts/suyoung_3d_wave1g.py` **0 바이트 무변경**).
   - `python -B -W default -m unittest -v scripts/test_suyoung_3d_wave1g.py scripts/test_suyoung_3d_wave1g_block.py scripts/test_suyoung_3d_wave1f.py` → **39/39 OK** (`20 + 6 + 13`, 경고 0건).
   - 직전 Codex 독립 증거 스크립트(`e1.py`, `e2.py` [러너 해시만 임시 사본 갱신], `runner_replay.py`) 전수 재실행 → `e1` (`extra_receipts=[]`, `tainted_paths=[]`, `verified_json_count=6`, `six_damage` 14/14, `d3_producer_digest` 3/3) · `e2` (`required` 32/32 + `adjacent` 7/7 전원 `rc=2` · `0` 제출, `go` 만 `rc=0` · `1` 제출) **100% 폐쇄** 확인.

| 파일 경로 | 크기 (B) | SHA-256 | `W1G-TOOLS4` 대비 |
|---|---:|---|---|
| `scripts/suyoung_3d_wave1g.py` | 172,201 | 2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a | **0 바이트 무변경 (GO 유지)** |
| `scripts/make_suyoung_3d_wave1g_block.py` | 5,942 | 76485cbf2f5800d89fcb749f0008e00686730d2c050ea741c32d84a3435de37c | **0 바이트 무변경** |
| `scripts/test_suyoung_3d_wave1g.py` | 68,583 | 80fb5332782732d15c2f37c5b01e7b9267b360453ec11649d575928368b50468 | **0 바이트 무변경** |
| `scripts/test_suyoung_3d_wave1g_block.py` | 49,298 | f050e8b2d96c3f3840e4012757634fa95d6c46b430bba201c7b4aa15650cc666 | `test_06` 추가 (`#138`) |
| `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/w1g_run.sh` | 37,931 | 54b82c8aee24511381253768b7e73ef93e64cf10ee3d5a491d55e41de7158b82 | `W1GT-07/08`, `T4-N01` 마감 (`#139`) |
| `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/w1g_block.txt` | 38,459 | 365b59cdd57467bc252ad8e33fe752064edd5f37f9e28c1126ec20bbb86c83b8 | `SYNC_OK` 재산출 (`#139`) |

---

## 2. 잔여 2 P1 + 1 P2 검증 항목 (`F1`–`F3`)

1. **`F1` (`W1GT-07` · 엄격 반환 허용 목록 적용 및 `partial/` 격리본 배제)**:
   - `w1g_run.sh` `do_bundle_impl` (`mode == "complete"`): `_allowed_complete_file(p)` 로 `partial/`, `failed/`, `notrun/` 및 임의 하위 디렉터리 `.json`/`.done` 을 엄격 배제하고, 검증된 최상위 팔 영수증(`verified_arms`), 검증된 `done/<arm>.done` · `arm_logs/<arm>.log` · `arm_logs/u10_lane*.log`, `lanes/lane*.log|rc`, 최상위 메타 JSON(`bundle_manifest.json`, `env_wave1g.json`, `check_w1g.json`, `vram_*.json`, `u10_cuda_*.json`), 최상위 `.log` 만 포장·체크섬 생성(`bundle-partial` 은 격리 진단용 `partial/` 유지).
   - 4곳 JSON 파서(`verify_done_arm`, `verify_arm_outputs`, `do_start_stage2`, `_is_verified_arm`) 전부 중복 키·비유한 상수/실수 거부 및 명시적 `"physics_result" in rec and rec["physics_result"] is False` 강제.
   - 재현 확인: `e1.py` `single_change` 복구 직후 엄격 tar 와 `SHA256SUMS.txt` 에서 `verified_json_count = 6`, `extra_receipts = []`, `tainted_paths = []`.
2. **`F2` (`W1GT-08` & `T4-N01` · 중복 JSON 키 거부 및 범위 제한 4필드 명시 검증)**:
   - `w1g_run.sh` `do_start_stage2` (`W1G_S1V_PY`): `object_pairs_hook=_reject_dup_keys` 로 JSON 전체 트리에서 임의 중복 키(`s202` HOLD/GO 양순서, `seed_tag` 양순서 등)를 파싱 단계에서 `rc = 2` · 모의 제출 `0` 회 거부.
   - `z_alignment_tested`, `contact_area_gated`, `auto_rerun_on_recontact` 의 기본값 `False` 제거 → 3종 명시적 키 존재 + `is False` 및 `contact_area_role == "diagnostic_only"` 필수 강제.
   - 재현 확인: `e2.py` `required` 32/32 + `adjacent` 7/7 (중복 키 4종 + 누락 3종) 전부 `rc = 2` · 모의 제출 `0` 회, 정상 `go` 만 `rc = 0` · `1` 회.
3. **`F3` (평가기 `GO` 무변경 · 기 종결 6건 비회귀 · 잠금 보존 · 금지 사항)**:
   - `scripts/suyoung_3d_wave1g.py` 0바이트 무변경 + `#138` 적색 1/6 → `#139` 공식 **39/39 OK** (`-W default`, 경고 0건) + `SYNC_OK` + 본문 `!`/TAB/CR/BOM/별칭 0건 + 잠긴 생산자 3파일 · 동결 Wave 1F · 사전등록 v2.2 · 코팅 자산 · 공유 기록 3종 무변경.
   - 절대 금지: 실무 원본 리포 직접 수정 금지, 원격 접속 금지, 실제 GPU/CPU 생산 본 런 금지, `git push` 금지, `Rint σ` / `W_ad` 23런 ③ 판정 / 트랙 B 12-07 54런 결과 미열람.
   - 산출물: `CODEX_W1G-TOOLS5-1213_review.zip` (`REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) 을 저장소 밖 폴더에 저장하고 전체 절대 경로 · 크기 · SHA-256 · stable patch-id · 분리 판정 한 줄을 회신할 것.
