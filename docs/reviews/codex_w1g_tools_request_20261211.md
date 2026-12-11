# Codex 독립 구현 반박 요청서 — `W1G-TOOLS-1211` (`suyoung_3d_wave1g.py` · 비식별 실행 블록 `w1g_run.sh` / `w1g_block.txt` · `make_suyoung_3d_wave1g_block.py`)

- **요청일**: 2026-12-11 · **요청 대상**: Codex 독립 반박 창 (로컬 클린 클론 반입 검증) · **선행 통과 기준**: `CODEX_W1G-PREREG3-1211` **GO** (`7/7 CLOSED`, `P1/P2/P3 = 0`, 커밋 `#120` `487340c55dfa6e3dac06032b0753424a2f0f23f5`, stable patch-id 78c8e78b6192d9ca9de1efaa5b321a265b402786)
- **고정 범위 라벨**: `DEVELOPMENT_DATA_ONLY / WAVE1G_M3_10C12C_CONV_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `z_alignment_tested: false` · `contact_area_role: "diagnostic_only"` (`contact_area_gated: false`)
- **심사 범위 (분리 판정)**:
  - **판정 대상**: Wave 1G v2.2 사후 평가·사전검사 도구(`scripts/suyoung_3d_wave1g.py`) 및 비식별 호스트 무관 실행 러너·블록(`docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/w1g_run.sh`, `w1g_block.txt`, `scripts/make_suyoung_3d_wave1g_block.py`) 의 **도구·블록 동결 적합성 (`GO` / `HOLD`)**.
  - **비대상 (별도 1저자 승인 필요)**: 실제 Stage 1 GPU 본 실행 발사 및 원격 접속 (본 요청서 및 인계본 기준 생산 GPU 실행 0건 · 원격 접속 0건).

---

## 1. 시험 우선(Tests-First) 커밋 이력 및 대상 파일 SHA-256

1. **선행 사전등록 v2.2 GO (`#120`)**: `487340c55dfa6e3dac06032b0753424a2f0f23f5` (`preregistration_draft.md` sha256 4f62b190790cf6860419603eb46bf500c25c431ab8545cb4549682157d9a531b)
2. **시험 우선 적색 상태 커밋 (`#121`)**: `845610bedabdd9801fc9440b1746250d7c818fc7`
   - 구현 전 `test_suyoung_3d_wave1g.py` + `test_suyoung_3d_wave1g_block.py` 실행 시 `FAILED (failures=2, errors=1)` (`ModuleNotFoundError: No module named 'suyoung_3d_wave1g'` + `make_suyoung_3d_wave1g_block.py missing`) 실측.
3. **구현 및 하드닝 커밋 (`#122`)**: `e5b31841c3d278560f20ba6d631d9a3936b8a933`
   - `python -W default -m unittest -v scripts/test_suyoung_3d_wave1g.py scripts/test_suyoung_3d_wave1g_block.py scripts/test_suyoung_3d_wave1f.py` → **30/30 OK** (`15 + 2 + 13`, 경고 0건).

| 파일 경로 | 크기 (B) | SHA-256 |
|---|---:|---|
| `scripts/suyoung_3d_wave1g.py` | 148,563 | d2423b5dc81f13fdf84c215266e41ca2ab21c2ca1b5ba8b5971999cf977b3707 |
| `scripts/make_suyoung_3d_wave1g_block.py` | 5,942 | 76485cbf2f5800d89fcb749f0008e00686730d2c050ea741c32d84a3435de37c |
| `scripts/test_suyoung_3d_wave1g.py` | 48,946 | f0be5d606ff9c2e6ab7064cb91d995713af54f9278fc32afa80c65a7be828151 |
| `scripts/test_suyoung_3d_wave1g_block.py` | 12,994 | ecde350d652765643738e6aa83bdc4cbadef451cdb24ba723f5adbcf10a55870 |
| `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/w1g_run.sh` | 20,985 | 11e8ad071febd4e33d12e965385b96e3840d526f802eaf16924784f9d9f1a291 |
| `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/w1g_block.txt` | 21,513 | 80e430c6a345e1ee900960991f9bed2b651d602e5d32101eb28b7f1d1891f63f |

- **불변 잠금 자산 (0줄 무변경 확인 대상)**:
  - 잠긴 생산자 3파일: `scripts/suyoung_3d_am_benchmark.py` (76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de), `scripts/suyoung_3d_stage4_dev.py` (3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22), `scripts/additives.py` (e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a)
  - 동결 Wave 1F 도구: `scripts/suyoung_3d_wave1f.py` (5f69e3a26345e9e5565ef5256740de697a06e5ea7ce3c59a4754aba1105b3a82)
  - Wave 1F 봉인 자료(`docs/data/suyoung_3d_wave1f_20261211/`), 코팅 Stage 3A/3B 자산, 공유 기록 3종(`CLAUDE.md`, `docs/reviews/findings.json`, `docs/session_20260923_progress.md`).

---

## 2. 독립 반박 검증 항목 (`T1`–`T8`)

1. **`T1` — 시험 우선 · 비회귀 · 잠금 보존**:
   - `#121` (`845610b`) 적색 실패 재현 및 `#122` (`e5b31841c`) 에서 `test_suyoung_3d_wave1g.py` (15건) + `test_suyoung_3d_wave1g_block.py` (2건) + `test_suyoung_3d_wave1f.py` (13건) = 30/30 PASS (`-W default` 경고 0건) 재현.
   - 잠긴 생산자 3파일, 동결 `suyoung_3d_wave1f.py`, Wave 1F 봉인 자료, 공유 기록 3종 0줄 무변경 확인.
2. **`T2` — `W1G-01` & `W1G-04` 비관통·정밀도·위조 저항성**:
   - 원점 CPU vs GPU 4가지 처분(관통 일치 `OK`, 비관통 일치 `SCIENTIFIC_HOLD` / `abs_diff = null`, 관통 불일치 `TECH_ERROR`, FV 미수렴 `TECH_ERROR`).
   - `C1R` 원정밀도 `float64` 주 판정 (`5.588100` vs `5.588130` 반례에서 영수증 4dp/5dp 표시 일치에도 `TECH_ERROR` 거부) + 비관통 롤 일치 `SCIENTIFIC_HOLD_NON_PERCOLATING` 구분.
   - Stage 1 2시드 AND 6행 매트릭스(`TECH_ERROR > SCIENTIFIC_HOLD > GO`), 정확 십진(`Decimal`) 엄격 `<` 경계(정확히 10.0% / 5.0% / 10% 압력동등성 동률 거부).
   - 위조·손상 저항성: 16-오프셋 집계 및 원점 대조 독립 재계산(위조 `origin_parity="OK"` 적발), 신규 팔 `c1r_roll` / `origin_parity` 누락 거부, `None`/`[]`/비수치 입력 예외 무누출, CLI `EVAL_STAGE1` 손상 입력 시 기존 `GO` 파일 원자적 `TECH_ERROR` 덮어쓰기.
3. **`T3` — `W1G-02` 4항 fail-closed CPU RAM 사전검사**:
   - `MemAvailable`, `cgroup`, 유한 `Slurm - VmRSS`, 유한 `RLIMIT_AS - VmSize` 최솟값 계산 및 단위 시험·CLI `PREFLIGHT_RAM` (`rc = 2`, `REFUSED_INSUFFICIENT_RAM`) 재현.
   - 직전 반례(`80/64/64/50 GiB`, `VmSize = 36 GiB` → 잔여 `14 GiB < 48 GiB`), `Slurm - VmRSS` (`44 GiB < 48 GiB`), 정확 경계 `48 GiB` vs `48 GiB - 1 B`, 유한 `RLIMIT_AS` + `VmSize` 미조회 fail-closed, `compute_layer2_from_npz_w1g` 배열 할당 전 거부 확인.
4. **`T4` — `W1G-03` `G0` 복합키 유일 추출 및 서명 증거**:
   - 실봉인 Wave 1F `tau2_geom16_all8.json` + `w1f_m3_mu25_v0025_10c_s101.json` 에 대한 3중 SHA-256 화이트리스트 및 복합키 유일 행 추출(`tau2_geom16 = 5.588107571809236`) · `attach_g0_tau2_from_w1f_aggregate` 실영수증 Stage 1 통과 검증.
   - 8c `C1R` 대입 거부(`c1r_arm_mismatch`), `g0_evidence` 누락 `TECH_ERROR` 거부 확인.
5. **`T5` — `W1G-05` · `W1G-07` · `W1F-TOOLS3-P3-01` · `W1F-05`**:
   - 조건부 경로별 CPU 분해 `T(p, v)` + 반대 교차 투영 `T(10, 12)` + 비관통 시 차이 항목 `null` 규칙 + 합성 소형 `.npz` 실생산자 호출.
   - `load` FV 미수렴(`TECH_ERROR`) vs `unload` FV 미수렴(`UNLOAD_FV_NONCONVERGED_REPORT_ONLY`, 공식 가압 관문 무영향) 분리.
   - 바닥 관통 검사 `SE` 와 `AM` 입자 모두 `>= z_floor_box - 0.6 * dx` 검증.
   - 계층 2 단일 원점 `(0, 0)` 범위 플래그(`contact_area_role = "diagnostic_only"`, `contact_area_gated = false`, `unreported_scope_v2_2` 3항목).
6. **`T6` — `W1G-06` 배정 장치 VRAM 결속 & 실생산자 CLI 일치**:
   - GPU 0 `22,528 MiB` 여도 배정 장치 GPU 1 `6,144 MiB` (`< 16,384 MiB`) 시 `rc = 2, REFUSED_INSUFFICIENT_VRAM` 거부.
   - 신규 6팔(`G1..G6`) `build_arm_cli_args()` 가 잠긴 `suyoung_3d_am_benchmark.py RUN_3WAY` `argparse` 를 `max_load_steps = 600000`, `gpu_mem_gb = 18.0` 으로 완전 통과하고, `G0` 재실행은 `ValueError` 로 차단 확인.
7. **`T7` — 비식별 호스트 무관 러너 · 붙여넣기 블록 · 위생 (`W1F-06` / Codex P5)**:
   - `make_suyoung_3d_wave1g_block.py --check` 동기화, 본문 `!` 0건 · TAB 0건 · CR 0건 · BOM 0건 · `bash -n` 통과(`w1g_run.sh` 및 생성된 `w1g_stage1.sbatch`/`w1g_stage2.sbatch`).
   - 가짜 Slurm E2E(정상 `check`, 깨진 `squeue` 거부, GPU 쿼터 초과 거부, `W1G-06` 저VRAM 배정 장치 거부, `--confirm-first-author-go` / `--confirm-stage1-go` / `SCIENTIFIC_HOLD` 판정 거부, `start-stage1`/`start-stage2` 36h·96G·`CUDA_VISIBLE_DEVICES`·`ru_maxrss_kb`·비식별 `env_wave1g.json` 검증, `w1g_block.txt` 붙여넣기 md5 E2E 실행, `post-cpu-check` RAM 거부, `bundle` 중립 소유자 `0:0` tar + 자기제외 `SHA256SUMS.txt` + 로그·파일명·tar 멤버명·tar `uname` 누출 차단).
8. **`T8` — 금지 사항 및 산출물 규칙**:
   - 실무 원본 리포 직접 수정 금지, 원격 접속 금지, 신규 GPU/CPU 생산 본 런 금지, `git push` 금지, `Rint σ` / `W_ad` 23런 ③ 판정 / 트랙 B 12-07 54런 결과 미열람.
   - 인계 ZIP(`CODEX_W1G-TOOLS-1211_review.zip`: `REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) 을 저장소 밖 폴더에 저장하고 전체 절대 경로 · 크기 · SHA-256 · stable patch-id · 판정 한 줄을 회신할 것.
