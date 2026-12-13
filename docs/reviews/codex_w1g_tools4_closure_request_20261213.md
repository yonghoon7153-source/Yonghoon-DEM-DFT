# Codex 독립 초소형 최종 종결 재확인 요청서 — `W1G-TOOLS4-1213` (직전 `W1G-TOOLS3-1213` 평가기 `GO` 무변경 보존 + 실행 블록 잔여 P1 2건 `W1GT-07` · `W1GT-08` 최종 폐쇄 검증)

- **요청일**: 2026-12-13 · **요청 대상**: Codex 독립 반박 창 (로컬 클린 클론 반입 검증)
- **선행 독립 리뷰 반입**: `CODEX_W1G-TOOLS3-1213` (**평가기 동결 GO / 비식별 실행 블록 동결 HOLD**, `6/8 CLOSED` · 잔여 `P1 = 2 (W1GT-07, W1GT-08)` · `P2 = 0`, 커밋 `#133` bd9ed6c1ec8adeccaaba2e78ea20fa44a57e613f, stable patch-id f74fef05a5110efe337327ef31542a9cdac69b6e 보존)
- **고정 범위 라벨**: `DEVELOPMENT_DATA_ONLY / WAVE1G_M3_10C12C_CONV_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `z_alignment_tested: false` · `contact_area_role: "diagnostic_only"` (`contact_area_gated: false`)
- **심사 범위 (초소형 최종 확인)**:
  - **이미 `GO` 인 평가기 (`scripts/suyoung_3d_wave1g.py`, `scripts/make_suyoung_3d_wave1g_block.py`, `scripts/test_suyoung_3d_wave1g.py`)**: **`W1G-TOOLS3-1213` 대비 0 바이트 무변경 보존 확인**.
  - **판정 대상**: `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/w1g_run.sh` 및 `w1g_block.txt` (비식별 실행 블록) 의 `W1GT-07` · `W1GT-08` 최종 폐쇄 및 **실행 블록 동결 적합성 (`GO` / `HOLD`)**.
  - **비대상**: 실제 Stage 1/2 GPU 본 실행 발사 및 원격 접속 (별도 1저자 승인 대상 · 생산 GPU 실행 0건 · 원격 접속 0건).

---

## 1. 시험 우선(Tests-First) 커밋 이력 및 대상 파일 SHA-256

1. **직전 Codex 리뷰 반입 (`#133`)**: bd9ed6c1ec8adeccaaba2e78ea20fa44a57e613f (`stable patch-id` f74fef05a5110efe337327ef31542a9cdac69b6e)
2. **시험 우선 적색 상태 커밋 (`#134`)**: 175b2bc7bf7bf9cc10987ef41a4d91d88ce3a3d4
   - `scripts/test_suyoung_3d_wave1g_block.py` (`test_05`) 추가 및 기존 정상 대조 스텁(`test_02`/`03`/`04`)에 실제 생산자·평가기 규격(`state_npz_sha256`, `seed_tag`) 반영 → 실행 시 `Ran 5 tests — FAILED (failures=1)` (`DECL_MODE=missing must fail batch` 적색 재현).
3. **최종 종결 구현 커밋 (`#135`)**: 2decf8d30b7f43c13897c038d497004468c7535f
   - 변경 파일: `w1g_run.sh`, `w1g_block.txt` 2개뿐 (`scripts/suyoung_3d_wave1g.py` **0 바이트 무변경**).
   - `python -B -W default -m unittest -v scripts/test_suyoung_3d_wave1g.py scripts/test_suyoung_3d_wave1g_block.py scripts/test_suyoung_3d_wave1f.py` → **38/38 OK** (`20 + 5 + 13`, 경고 0건).
   - 직전 Codex 독립 증거 스크립트 3종(`runner_replay.py`, `eval_replay.py`, `window.py`) 전수 재실행 → `d3_producer_digest` 3/3 · `d3_six_arms` 8/8 · `d4_shape` 9/9 · `c8_verdict_check` 11/11 **100% 폐쇄** 확인.

| 파일 경로 | 크기 (B) | SHA-256 | `W1G-TOOLS3` 대비 |
|---|---:|---|---|
| `scripts/suyoung_3d_wave1g.py` | 172,201 | 2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a | **0 바이트 무변경 (GO 유지)** |
| `scripts/make_suyoung_3d_wave1g_block.py` | 5,942 | 76485cbf2f5800d89fcb749f0008e00686730d2c050ea741c32d84a3435de37c | **0 바이트 무변경** |
| `scripts/test_suyoung_3d_wave1g.py` | 68,583 | 80fb5332782732d15c2f37c5b01e7b9267b360453ec11649d575928368b50468 | **0 바이트 무변경** |
| `scripts/test_suyoung_3d_wave1g_block.py` | 39,626 | c365cf3f56385b2bed515b823849e7167229a45bb99d6befd22d752e97d21b4d | `test_05` 추가 (`#134`) |
| `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/w1g_run.sh` | 34,666 | aa0141b59b9652400c21f9aa6baf38bd1005177dfa5f2731afa6714fbc1794dd | `W1GT-07/08` 마감 (`#135`) |
| `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/w1g_block.txt` | 35,194 | 2954513430700b79763fca43796739d169a57699e7b4cb8629f13980d3c7dfa8 | `SYNC_OK` 재산출 (`#135`) |

---

## 2. 잔여 2 P1 검증 항목 (`E1`–`E3`)

1. **`E1` (`W1GT-07` · 생산자 `state_npz_sha256` 필수화 + 혼합 6팔 엄격 반환 미검증 0건)**:
   - `verify_done_arm`, `verify_arm_outputs`, `do_bundle_impl` `_is_verified_arm` 3곳 모두에서 영수증 JSON 의 `state_npz_sha256` 가 64자 소문자 16진 문자열이며 실제 `.npz` 스트리밍 SHA-256 과 일치할 것을 필수 강제(`missing` · `null` · `wrong` 모두 `done = 0`, `batch_rc = 1`, `strict_bundle_rc = 2`, `resume` 3팔 전수 재호출).
   - `do_bundle_impl`: 등록 6팔 중 하나라도 출력 산출물(`.json`/`.npz`/`done`/`failed`/`notrun`/`arm_logs`)이 존재하는 팔(`present_arms`) 가운데 미검증 팔(`unverified_present_arms`)이 1건이라도 있거나, 완결 단계(`complete_stages`) 바깥의 부분 완료 팔(`incomplete_stage_verified_arms`) 또는 미등록 잔류 `w1g_*.json`/`done/*.done` 이 있으면 엄격 `bundle` 은 `rc = 2` (`BUNDLE_REFUSED_INCOMPLETE`) 로 거부하고 기존 `w1g_return_bundle.tgz` · `bundle_manifest.json` · `SHA256SUMS.txt` 잔존본도 함께 삭제.
   - 3팔 단일 단계 완결(`stage1` 만 3/3) 및 6팔 전체 완결(`stage1+stage2` 6/6)은 정상 `BUNDLED_OK` (`rc = 0`, `verified_complete`), 부분 반환 `bundle-partial` 은 `partial_incomplete` 로 별도 유지.
   - 재현 확인: `runner_replay.py` `d3_producer_digest` (`missing/null/wrong` 3/3) 및 `d3_six_arms` (`12c_s101`/`10c_s303` 손상 6/6 `rc = 2`, 정상 2/2 `rc = 0`, 미검증 파일 tar 혼입 0건).
2. **`E2` (`W1GT-08` · `start-stage2` 시드 독립 `seed_tag` 일치 + 엄격 `int` `stage == 1`)**:
   - `do_start_stage2` (`W1G_S1V_PY`): 비유한 JSON 상수·실수 거부, `set(seeds.keys()) == {"s101", "s202"}`, 각 하위 `seeds[sk]["seed_tag"] == sk` (문자열 일치), `type(d.get("stage")) is int and d.get("stage") == 1` (`True`/`1.0`/`"1"` 거부), 및 `z_alignment_tested`/`contact_area_gated`/`auto_rerun_on_recontact` `False` 검증.
   - 재현 확인: `runner_replay.py` `d4_shape` (`duplicated_s101_as_s202`, `changed_stage` [`True`] 포함 9/9 `rc = 2` · 모의 제출 0회) 및 `c8_verdict_check` (음성 10/10 `rc = 2` · 정상 `go` 만 `rc = 0` · 모의 제출 1회).
3. **`E3` (평가기 `GO` 무변경 · 기 종결 6건 비회귀 · 잠금 보존 · 금지 사항)**:
   - `scripts/suyoung_3d_wave1g.py` 0바이트 무변경 + `#134` 적색 1/5 → `#135` 공식 **38/38 OK** (`-W default`, 경고 0건) + `SYNC_OK` + 위생(별칭/경로/`!`/TAB/CR/BOM) 0건 + 잠긴 생산자 3파일 · 동결 Wave 1F · 사전등록 v2.2 · 코팅 자산 · 공유 기록 3종 무변경.
   - 절대 금지: 실무 원본 리포 직접 수정 금지, 원격 접속 금지, 실제 GPU/CPU 생산 본 런 금지, `git push` 금지, `Rint σ` / `W_ad` 23런 ③ 판정 / 트랙 B 12-07 54런 결과 미열람.
   - 산출물: `CODEX_W1G-TOOLS4-1213_review.zip` (`REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) 을 저장소 밖 폴더에 저장하고 전체 절대 경로 · 크기 · SHA-256 · stable patch-id · 분리 판정 한 줄을 회신할 것.
