[AGY 독립 리뷰] MXB2-READ-1208 — GO
요청: docs/reviews/agy_mixer_b2_readout_block_request_20261208.md

## 1. 결론과 범위

- **판정**: **GO** — 새 **P1 0건** · **P2 3건** · **P3 2건** (판독 숫자 · 판정 · 자격을 바꾸는 결함 없음; P2 · P3 는 알려진 한계 및 후속 보강 권고로 남김).
- **리뷰 핀**: `claude/stoic-knuth-NObVQ-backup` @ `d64a042f28ca58e0c8f8d77105f0b55e0c33b78d` (`7b9f3b202..d64a042f2` · 7개 파일).
- **추론 강도**: `xhigh` (1저자 지정).
- **1저자 실행 플래그 권고**:
  - 확정(12-08 밤 비준): `--b2s3c na` (타당성 확인됨 · §4 항목 6).
  - 권고(남은 2플래그): **`--resumed-log rlc1 --count-rule observer`** (재개 3팔 판독을 위해 `rlc1` 필수, 다중 시드 확률적 삽입과 D13 관측기 계약상 `observer` 타당 · §3 Q3 · Q8).
  - 전달 방식: `block.txt` (413,478 B · 6,382줄) 는 붙여넣기 대신 파일 전달 후 `bash ~/block.txt` 실행 권고.
- **블라인딩 · 안전 경계 준수**:
  - 원격 서버(`kgy` · `gabia` · `ibb` · `hit2`) 접속 0회, Slurm 잡 발사 · 취소 0회.
  - 실제 믹서 `B2` 혼합도 · 군집 · 접촉 수치 0건 열람 · 계산. `b2_report.tar.gz`, `verdict_results.json`, `W_ad` 23런 재확인 ③ 지표, 타 리뷰어 판정문 미열람.
  - 모든 실행 검증은 **SYNTHETIC** 프레임 · 로그와 리포 커밋 메타자료만 사용.

---

## 2. 새 P1 · P2 · P3 목록

> 판정 기준: `HOLD` = 판독 숫자 · 판정 · 자격을 바꾸는 새 P1 이 있을 때만. 아래 P2 3건 · P3 2건은 모두 실제 커밋된 `489e0f0e` 자산과 정상 실행 경로에서 판독 숫자 · 판정 · 자격을 바꾸지 않아 `GO` 판정의 알려진 한계로 기록한다.

| ID | 등급 | 요약 | 재현 근거 |
|---|---|---|---|
| `MXB2-READ-P2-01` | **P2** | `make_qualifier` 가 실제 `MIXER_B2_*` `in.mixer` 에 대해 동봉된 `obs.preparation.rb.read_deck` 물리 · CED 대조를 생략 (`release.json` SHA-256 만 신뢰) | `[직접 재현]` `V1` |
| `MXB2-READ-P2-02` | **P2** | `rlc1_contract` 가 미개행 끝줄을 내용 검사 없이 무조건 드롭(미개행 `ERROR:` · `Loop time of` · 10 KB 쓰레기 통과)하고, 단독 호출 시 `in.resume` 물리(CED) · `cut[-1][0]` · `resume_loop_procs` · 중간 stride 미강제 | `[직접 재현]` `V3` |
| `MXB2-READ-P2-03` | **P2** | `put_x` 위생 게이트와 `scrub` 이 `$HOME` 만 검사 · 치환하고 단독 `os.environ.get("USER")` 를 검사 · 치환하지 않음 | `[직접 재현]` `V7` |
| `MXB2-READ-P3-01` | **P3** | `aggregate()` 의 보조 진단 플래그 `boundary_within_1e9` 가 두 지표 모두 `min(|hi+2|, |lo-2|)` 를 써 반대 부호 구간(`+2.0`)에서 거짓 양성을 내고 `0.0` 범주 경계를 누락 | `[직접 재현]` `V6` |
| `MXB2-READ-P3-02` | **P3** | `cmd_start` 에서 `sbatch` 실패 후 같은 초 재시도 시 `run.mkdir()` 미처리 `FileExistsError`, `sbatch` 24h 타임아웃, `cmd_job` 팔 타임아웃(`SIGKILL`) 시 `run/stage/` 임시 폴더 미정리 | `[직접 재현 · 원자료 대조]` `V4` |

### `MXB2-READ-P2-01` — `make_qualifier` 의 `in.mixer` 물리 · CED 직접 되읽기 생략
- **위치**: `docs/reviews/mixer_b2_multiseed_20261202/readout_block/mixer_b2_readout.py:1209-1225`
- **반례**: `release.json` 의 `assets/B2S2C/in.mixer` SHA-256 이 빌드 시점 실수로 `U` 덱(`ratio=0.1` CED)을 가리켰을 때, `make_qualifier` 는 SHA-256 과 `deck_meta.seed` 만 확인한 뒤 `PRECAL_R1_B2_C` 기준 결속을 복사해 `role="C"` 로 통과시킨다. 반면 이미 동봉된 9모듈 중 하나인 `obs.preparation.rb.read_deck` 은 `D_actual["ced_tok"] != D_ref_c["ced_tok"]` 를 즉시 잡아낸다.
- **재현 명령**: `python3 docs/reviews/agy_mixer_b2_readout_block_evidence_20261208/verify_mxb2_readout.py` (`[V1]`)
- **기대값 vs 실제값**: 기대 = 실제 `in.mixer` 의 `E · nu · ced_tok · templates · dt · runs · dump_every · restart_every · period` 를 `PRECAL_R1_B2_<U|C>` 와 대조; 실제 = `qualifier_accepted_U_deck_as_B2S2C=True`, `rb_read_deck_ced_match=False` (`[직접 재현]`).
- **P2 판정 사유**: `fr_pair.py` 가 리포에 없어 바이트 재생성은 불가하나 `in.mixer` · `deck_meta.json` · 3 STL 해시가 커밋된 `release.json` (`489e0f0e`) 에 암호학적으로 고정되어 있고 `obs._frozen_plan` 과 `obs.qualify_arrays` 가 실제 덱/덤프의 시간 격자 · 반지름 · 개수를 검증하므로, 정상 커밋 자산에서 판독 숫자 · 판정 · 자격을 바꾸지 않는다. 향후 `fr_pair.py` 없이도 `rb.read_deck` 대조만 추가하면 닫힌다.

### `MXB2-READ-P2-02` — `RLC-1` 미개행 끝줄 무조건 드롭 및 단독 계약 공백
- **위치**: `docs/reviews/mixer_b2_multiseed_20261202/readout_block/mixer_b2_readout.py:1271-1327`
- **반례**: 실제 `PRECAL_R1_B2_U` 덱(`insA`/`insB` + L50 `ERROR:` 주석) + `make_mixer_resume.transform` `in.resume` + 현실적 LIGGGHTS 3.8 로그에서:
  1. 원 `log.liggghts` 끝줄에 개행 없는 `"ERROR: Lost atoms: original 100000 current 99990"` (48 B), 개행 없는 `"Loop time of ..."` (102 B), 또는 10,000 B 쓰레기를 붙여도 `lines = lines[:-1]` 이 검사 없이 버리고 `ACCEPTED` 반환.
  2. 원 `log.liggghts` 끝이 UTF-8 멀티바이트 중간 절단(`b"\xe2\x80"`)이면 `rlc1_log` 가 아닌 `UnicodeDecodeError` (`code="process"`) 로 분류.
  3. `rlc1_contract` 단독 호출 시 `cohesionEnergyDensity` 를 전부 `0` 으로 바꾼 `in.resume` 이 통과(`make_mixer_resume.transform` 은 `974181de3` 과 HEAD 가 100% 동일함에도 `in.resume == transform(in.mixer, ckfile, ckpt)` 대조를 수행하지 않음).
  4. `cut[-1][0] == 1121213` (회전 0 스텝), `resume_loop_procs == 1`, 중간 thermo 행 생략(2행만 존재)도 `ACCEPTED`.
- **재현 명령**: `python3 docs/reviews/agy_mixer_b2_readout_block_evidence_20261208/verify_mxb2_readout.py` (`[V3]`)
- **기대값 vs 실제값**: 기대 = 버리는 미개행 조각이 짧은 ASCII thermo 행 접두사인지 검증(`ERROR`/`Loop time of` 금지), `in.resume` 이 `transform(in.mixer)` 와 일치 검증; 실제 = `P2-02_partial_ERROR_no_nl`, `P2-02_partial_Loop_no_nl`, `P2-02_partial_10KB_garbage`, `P2-02_standalone_zero_CED_ir`, `P2-02_cut_only_setup_row`, `P2-02_resume_procs_1`, `P2-02_resume_skips_mid_rows` 모두 `ACCEPTED` (`[직접 재현]`).
- **P2 판정 사유**: 실제 실행 경로에서는 `check_controls` L1947 이 `in.resume` SHA-256 을 커밋된 `return.json` 의 `in_resume_sha256` 에 고정하고, 실제 LIGGGHTS `error->all()` 은 항상 개행 + `fflush` 를 동반하며, 4번째 표 영역은 순수 ASCII thermo 행이라 실제 재개 3팔(`B2S3U`/`B2S4U`/`B2S4C`)의 판독 숫자 · 판정 · 자격을 바꾸지 않는다.

### `MXB2-READ-P2-03` — `put_x` / `scrub` 의 단독 `USER` 미검사 · 미치환
- **위치**: `docs/reviews/mixer_b2_multiseed_20261202/readout_block/mixer_b2_readout.py:1104-1109, 1136-1143`
- **반례**: 예외 문자열에 `$HOME` 경로 없이 사용자 이름(`USER`)만 포함된 경우(예: `squeue` / 권한 오류 / `/scratch/<USER>/...`), `scrub()` 은 이를 치환하지 않고 `put_x()` 도 `HOMES` 만 검사하여 `Stop(..., "hygiene")` 없이 JSON 파일을 기록한다.
- **재현 명령**: `python3 docs/reviews/agy_mixer_b2_readout_block_evidence_20261208/verify_mxb2_readout.py` (`[V7]`)
- **기대값 vs 실제값**: 기대 = `HOMES` 와 함께 비어 있지 않은 `USER` 도 치환 · 차단; 실제 = `put_x_wrote_standalone_USER=True`, `put_x_blocked_HOME=True` (`[직접 재현]`).
- **P2 판정 사유**: 정상 실행 출력(`readout.json`, `receipt.json`, `arms/*.json`, `SHA256SUMS`, `out.tgz`)에는 경로 · 사용자명이 들어가지 않으며(`G9` 통과), `resume_receipt.json` 의 `run_dir` 도 복사되지 않는다. 비정상 예외 경로에서만 잠재 노출이 생기는 위생 보강 항목이다.

### `MXB2-READ-P3-01` — `boundary_within_1e9` 반대 부호 거짓 양성 · `0.0` 경계 누락
- **위치**: `docs/reviews/mixer_b2_multiseed_20261202/readout_block/mixer_b2_readout.py:2229`
- **반례**: `se_frac_in_clusters` (기대 음수, 실용 문턱 `hi <= -2.0`) 의 95% CI 가 `[+2.0, +2.0]` (`category="opposite"`, 문턱 `-2.0` 에서 4.0%p 떨어짐) 일 때 `min(abs(hi + 2.0), abs(lo - 2.0)) < 1e-9` 가 `True` 를 반환한다. 반대로 `se_attached_any_frac` 의 95% CI 가 `[0.0, 0.0]` (`includes_zero` 와 `direction_only` 경계 정중앙) 일 때는 `False` 를 반환한다.
- **재현 명령**: `python3 docs/reviews/agy_mixer_b2_readout_block_evidence_20261208/verify_mxb2_readout.py` (`[V6]`)
- **기대값 vs 실제값**: 기대 = 군집은 `abs(hi + 2.0)` 및 `0.0` 경계, 접촉은 `abs(lo - 2.0)` 및 `0.0` 경계만 검사; 실제 = `clu_opposite_ci=[2.0, 2.0] boundary_flag=True`, `att_zero_ci=[0.0, 0.0] boundary_flag=False` (`[직접 재현]`).
- **P3 판정 사유**: 보조 진단 플래그뿐이며 `ci95_pp` · `ci95_exact_t_pp` · `category` · `both_practical_directions` 산출에 일절 영향이 없다.

### `MXB2-READ-P3-02` — `cmd_start` 같은 초 재시도 · `sbatch` 24h 타임아웃 · `SIGKILL` 스테이지 잔존
- **위치**: `docs/reviews/mixer_b2_multiseed_20261202/readout_block/mixer_b2_readout.py:1700-1724, 2286-2290`
- **반례**: (a) `sbatch` 실패 시 `start.json` 이 없으므로 `attempt` 가 증가하지 않으며, 같은 초(`%Y%m%d-%H%M%S`) 안에 `start` 를 다시 부르면 `run.mkdir()` 이 미처리 `FileExistsError` 로 종료한다(`V4`). (b) L1715 `sbatch` 타임아웃이 `24 * 3600` 초로 잡혀 있어(테스트의 동기 가짜 `sbatch` 수용 목적) 실제 로그인 노드에서 `sbatch` 가 멈추면 즉시 반환하지 않는다. (c) `ARM_TIMEOUT_S`(5h15m) 도달 시 `p.kill()` (`SIGKILL`) 은 `cmd_arm` 내부 `tempfile.TemporaryDirectory` 정리를 건너뛰어 `run/stage/` 에 약 2–3 GB 임시 파일이 남는다(`out.tgz` 에는 미포함).
- **P3 판정 사유**: 운영 편의 · 디스크 정리 항목이며 판독 숫자 · 판정 · 자격을 바꾸지 않는다.

---

## 3. 질문 1–10 검토 결과

### Q1. 등록 관측기 신원 및 `make_qualifier` 격리
- **9개 모듈 바이트 일치**: `scripts/mixer_precal_observe.py` (`bb2f322987fa6eb2e49159e6cc1447f5264036fc9cd84b3f4d59a60ffbc63710`, 사전등록 7번 줄) + 승인 B 의존 8개(그중 `make_mixer_resume.py` 는 `974181de3` 커밋 바이트 `b0930cd7704fa2298578c147ccdb5f4e38780c867193a221783affc2cd82279e`) 가 `EMBEDDED["observer"]` 및 `docs/data/mixer_e0_pilot_20261116_return/receipt.json` 과 **9/9 일치** (`[직접 재현 · 원자료 대조]`, `V1`).
- **결속 교체 범위**: `make_qualifier` 는 `PRECAL_R1_B2_<U|C>` 기준 결속에서 오직 `case_id`, `seed`, `frame_pm["seed"]` 만 교체하며(`V1`: `mutated=['case_id','frame_pm','seed']`, `frame_pm=['seed']`), `radii_m` · `r_container` · `t0` · `bin_steps` · `D13` · 접촉 계산(`frame_quantities`, `bin_summary`) 에 새는 경로가 없다 (`[직접 재현]`). `obs._frozen_plan` 은 실제 `MIXER_B2_*` `in.mixer` 에서 `dt/period/dump_every/runs` 를 직접 파싱하고 `obs.qualify_arrays` 가 실제 덤프의 반지름 · 개수를 검증한다 (`[원자료 대조]`).
- **실질적 등록 판독기 여부**: **예** — 11-24 `readback.py` / `observer_binding.py` 선례와 동일한 최소 결속 교체 패턴이다 (`[원자료 대조]`).
- **`fr_pair.py` 부재로 인한 덱 재생성 불가**: `make_mixer_deck.py` 만으로는 `489e0f0e` 다중 시드 `in.mixer` 바이트가 재현되지 않음을 확인했으나(`fr_pair.py` 미커밋), 6팔 덱 · 메타 · STL 3종이 커밋된 `release.json` 해시에 고정되어 있어 **P1 이 아니며 `MXB2-READ-P2-01` (P2)** 로 분류한다 (`[직접 재현 · 원자료 대조]`).

### Q2. 재개한 팔의 프레임 자격 및 `post_pre_resume_*` 비혼합
- **정확한 234장 및 `post_pre_resume_*` 차단**: `stage_archive` L1854–1909 는 `post/mix_<k*32976>.liggghts` (`k=1..234`) 정준 이름 정확히 234장만 허용하고, 앞자리 0 비정준 이름(`F5`/`F5b`), 233/235장(`F1`/`F2`), `post/` 아래 비프레임 파일(`post/extra.txt`) · 하위폴더(`post/sub/mix_10.liggghts`), 중복 멤버, 심볼릭 링크, `..` 경로 탈출, 디렉터리 엔트리를 모두 거부한다 (`[직접 재현]`, `V2`, `F1–F5b`). `post_pre_resume_*` 는 `other["pre_resume_dumps"]` 로 개수만 세고 스테이징 · 관측에 절대 섞지 않는다 (`[직접 재현]`, `V2`).
- **실제 아카이브 형식 정합성**: `docs/reviews/mixer_ladder_pair_20261124/ladder.py:216-220,262` 및 `docs/data/mixer_b2_resume_20261208/mixer_b2_resume.py:127,1450-1451` 의 `archive()` 가 `p.is_file()` + `recursive=False` 로 일반 파일만 넣는 것을 확인하여 `stage_archive` L1859 의 `m.isfile()` 요구와 정확히 일치한다 (`[원자료 대조]`, `V2`).
- **덧붙임 §5 자격 표 일치**: `eligibility()` L2124–2131 + `check_controls()` L1935–1964 가 재개 잡 `COMPLETED 0:0`, `runner_rc == 0`, `w9 == LIVE_TERMINAL_MATCH`, `resume.label == RESUMED_FROM_CHECKPOINT`, `smoke.result == PASS`, `original_return.disposition == TECH_MISSING_TIMEOUT`, `original_job_id`, `in.resume`/`resume_receipt.json` SHA-256 및 체크포인트/목표 스텝 · 프레임 분할(`frames_from_original + frames_from_resume == 234`) 을 전부 대조한다 (`[원자료 대조]`).

### Q3. `RLC-1` (README §4) 계약 검토
- **실제 LIGGGHTS 3.8 재개 로그 호환성**: 실제 `PRECAL_R1_B2_U` 덱(`insA`/`insB` + L50 `ERROR:` 주석)과 `make_mixer_resume.transform` `in.resume` 으로 구성한 현실적 LIGGGHTS 3.8 로그(원 로그 1–3런 삽입 보고 + 잘린 4런 6,830,000 + 미개행 thermo 조각; 재개 로그 L53 `ERROR:` 주석 메아리 + `read_restart restart/a.bin` + `print "RESUME_STEP ${resume_step}"` + `RESUME_STEP 7000000` + 표 앞 `INFO:`/`WARNING:` + 7,000,000→7,716,595 표 + `Loop time of`) 를 `rlc1_contract` 가 정상 수락한다 (`[직접 재현]`, `V3`).
- **실제 LIGGGHTS 3.8 오거부(false refusal) 조건**:
  1. `_rows_of` 가 4번째 표(원 로그)와 재개 표(재개 로그) 내부에서 빈 줄과 5열 thermo 행 외 모든 줄(예: 런 도중 `WARNING:` / `INFO:`)을 거부한다(`V3`: `warning_inside_resume_table -> REFUSED`). 동일 바이너리(`LIGGGHTS-PUBLIC 3.8.0 · 2026-03-26-14:37:06 · 3d5c00f`) 의 `kg50` 본런 · 재개 로그 6종에서 표 내부 비정상 줄 0건, 동일 `ibb` `B1`/`B2-dev`/`L020`/`L050` 정상 통과, 그리고 `B2S3U`/`B2S4U`/`B2S4C` 스모크 3/3 `PASS` 로 보아 정상 완주 로그에서 오거부 가능성은 낮으나 실제 `B2S3U`/`B2S4U`/`B2S4C` 본 로그 자체는 `[미확인]`.
  2. 계산 노드 `LC_TIME` 이 비영어 로캘이면 `_LOOP_LINE` 이 거부할 수 있음(원 관측기 `_log_contract` 와 동일한 전제 · `[추론]`).
- **빠진 조건 및 미개행 끝줄 버림 안전성**: `MXB2-READ-P2-02` (§2) 참조. 실제 `TIMEOUT` 종료의 ASCII thermo 절단에서는 안전하나, 계약 자체는 미개행 끝줄에 `ERROR:`/`Loop time of` 가 와도 버리는 빈틈이 있으므로 향후 보강을 권고한다.
- **1저자 플래그 권고**: **`--resumed-log rlc1` 채택 권고** (`none` 은 등록 4런 원 로그 계약으로 재개 3팔을 확정 거부하여 `R6` 처럼 n=3 분석이 불가).

### Q4. U/C 짝 결속
- `verify_pointer` L1428–1433 이 `directory` · `archive_hashes` · `record` 전 필드를 커밋된 `EMBEDDED` 와 정규화 JSON(`canon`) 으로 전수 대조하므로 `ratio` · `seed` · `job_end_unix` · `resume.checkpoint_step` · `archive_hashes` 중 **단 한 칸만 달라져도 `code="record"` 로 즉시 거부**한다 (`[직접 재현]`, `V4`, `S1–S4`).
- `aggregate()` L2192–2209 는 시드 · 역할(`U`/`C`) · 비(`0.1`/`1.0`) · 100개 프레임 step 목록 · 관측기 9모듈 SHA-256 일치를 모두 검사하고, 불일치 시 `pair_provenance` 로 해당 쌍을 `MISSING` 처리한다 (`[직접 재현]`, `V4` 및 추가 프로브). 동일 시드 U/C 간 `(id, type, radius)` 해시 일치는 `same_id_type_radius` 로 보고한다.

### Q5. 화면 출력 블라인딩
- `mixer_b2_readout.py` 내 전체 28개 `say()` 호출 지점을 전수 확인하고, 소수(`0.4321`)와 지표명(`se_frac_in_clusters`, `se_attached_any_frac`)이 주입된 예외 `reasons` 로 `screen_lines()` 를 실행한 결과 `check` · `start` · `slurm.out` · `status` · `show` · `selfcheck` 어느 화면에도 소수, 지표명, `reasons`, traceback 이 출력되지 않는다 (`[직접 재현]`, `V4`, `G7–G8`).
- `cmd_arm` 의 stdout/stderr 는 `logs/<arm>.out|.err` (`out/` 및 `out.tgz` 밖) 로 분리되며, `cmd_job` 은 `slurm.out` 에 `READOUT_ARM_DONE <arm> status=... code=...` 와 `screen_lines()` 만 출력한다 (`[원자료 대조]`).
- `aggregate=THREE_SEED_PAIRS|NEED_THREE_VALID_SEEDS` 출력은 기술 자격 통과 쌍 수(`3` vs `< 3`)만 알려 줄 뿐 혼합 · 군집 · 접촉의 방향이나 크기를 전혀 드러내지 않으므로 **블라인딩 위반이 아니다** (`[원자료 대조 · 추론]`).

### Q6. 실패 처리(fail-closed) 및 Slurm 자원
- 팔별 `TECH`/`UNDEFINED` → 시드 쌍 `MISSING` → 유효 쌍 `< 3` 이면 `NEED_THREE_VALID_SEEDS` (구간 미산출), 자동 재시도 없음, 2번째 `start` 는 `--again` 없이 `previous_run` 거부(`Q5–Q6`), Slurm `--partition=cpu --qos=cpu-60 --nodes=1 --ntasks=1 --cpus-per-task=6 --time=0-06:00:00` (`Q4`), 팔별 한도 `ARM_TIMEOUT_S = 5h15m`, `squeue` 3회 실패 시 빈 큐로 오판 금지(`Q3`), GPU QoS 잡은 `cpu-60` 코어 합산 제외(`Q4`, `V4`) 를 모두 확인했다 (`[직접 재현 · 원자료 대조]`).
- 조용히 부분 결과로 `OK` 가 나오는 경로는 발견되지 않았다 (`cmd_arm` 은 100프레임 모두 통과 + `obs._verify_sources` 통과 뒤 L2080 에서만 `status="OK"` 설정, `cmd_job` 은 arm json 부재 시 `status="TECH"` 기록). 사소한 운영 경계는 `MXB2-READ-P3-02` 로 기록했다.

### Q7. `B2S3C` 및 `--b2s3c na`
- `eligibility()` L2115–2121 은 `w9 == "RECOVERY_ONLY"` 인 경우 **(1) `arm == "B2S3C"` 한정**, **(2) `rules["b2s3c"] == "na"`**, **(3) `post_runtime_matches is True`** 를 모두 만족하고 기본 조건(`COMPLETED 0:0`, `runner_rc == 0`, `frame_count == 234`, `exact_frame_names is True`, `post_runtime_error is None`, 잡 ID 일치)이 참일 때만 통과시키며, `disposition="TECH_MISSING"` · `return_ready=False` 는 W9 의 결과이므로 무시한다 (`[직접 재현]`, `V5`, `R3–R5`).
- `B2S3C` 이외 팔의 `RECOVERY_ONLY` 는 `na` 에서도 `w9_recovery_only` 로 거부되고, `B2S3C` 의 `post_runtime_matches=False` 는 `post_runtime_not_matched` 로 거부된다 (`[직접 재현]`, `V5`). 덧붙임 §5 `(나)` 와 일치한다 (`[원자료 대조]`).

### Q8. 입자 수 규칙 `--count-rule` (`observer` vs `registered3`)
- **원자료 · 1차 원리 분석**: `scripts/make_mixer_deck.py:1254-1292` 에서 층상 삽입 ① `fix pddA` 는 `pt1 0.700000 pt2 0.300000` (질량비 70:30, 반지름비 $9/4 = 2.25$, 질량비 $2.25^3 = 11.390625$) 로 총 842개 AM 을 확률적으로 추출한다 (`[원자료 대조]`). 이에 따른 개수 확률은 $p_{\text{num}}(\mathrm{AM\_P}) = 0.170019$, 기대값 $\mathbb{E}[\mathrm{AM\_P}] = 143.16$ ($\mathrm{SD} = 10.90$), 계획값 `(143, 699, 99158)` 이다 (`[직접 재현]`, `V5`).
- 사전등록 14 · 27번 줄의 `(SE 99,158 · AM_P 134 · AM_S 708)` 는 `B1`/개발 `B2` 시드 `32452843` 의 단일 확률 실현값을 옮겨 적은 것이며(`docs/reviews/mixer_b1_pair_return_20261122/README.md:12`), 독립 시드 `E0` 영수증에서도 계획 `(143, 699, 99158)` 대비 관측 `(136, 693, 99171)` 로 변동한다 (`[원자료 대조]`).
- 독립 이항 추출에서 정확히 `AM_P == 134` 가 나올 확률은 시드당 `2.62%` (3시드 동시 일치 확률 $1.805 \times 10^{-5}$ · `[직접 재현]`, `V5`) 이고, `NP = 20` 삽입 시 겹침 기각과 MPI 분할에 따라 상별 개수가 흔들릴 수 있다 (`SELF-70` · `KG50-07`). 반면 등록 관측기(`bb2f3229...`) 의 `D13` 규칙은 초기 결손 ≤ 10, ID `1..N`, 101프레임 `(id, type, radius)` 불변만 요구하며, `pair_metrics` 는 `nu != nc` 도 각 팔의 실제 `SE` 분모로 정확한 `Fraction` 차이를 계산한다 (`[직접 재현]`, `V6`).
- **권고**: 사전등록 14 · 27번 줄의 세 수는 개발 시드 기술로 읽고 **`--count-rule observer` 를 채택할 것을 강하게 권고**한다 (`registered3` 사용 시 정상 다중 시드 팔이 우연한 AM 분할 차로 탈락할 위험이 극도로 큼). 관측 · 계획 · 등록 세 수와 `equal_registered` 는 `arms/*.json` 과 `readout.json` 에 그대로 투명 기록된다.

### Q9. 산술 및 `ladder.md §3` 대조
- **정수 분자 복원 (`count_of`)**: `n ∈ [99148, 99158]` 의 모든 정수 분자 `c ∈ [0, n]` 총 **1,090,694 쌍**을 전수 검증한 결과 IEEE-754 왕복 오차 **0건** (`[직접 재현]`, `V6`). `se_frac_in_clusters` 분자는 `n_se - hist_components["1"]` 로 이중 교차 검증되며(`mixer_contact_reader.py:333-335` 에서 `hist_components["1"]` 키가 항상 생성됨 확인 · `[원자료 대조]`), 관측기 `bin_summary` 평균과 `rel_tol=1e-14, abs_tol=1e-15` 일치 검증 후 정확한 `Fraction` 으로 `C−U` 와 `precision_interval_pp` (`C_lo - U_hi`, `C_hi - U_lo`) 를 계산한다 (`[직접 재현]`, `G5–G6`, `V6`).
- **n = 3 평균 · SD · $t$ 구간 · 두 방향 규칙**: 표본 표준편차 분모 2 (`ddof=1`, `sd == 0` 안전 처리 확인), 등록 $t = 4.30265$ (사전등록 §3) 와 고정밀 분위수 구간 `ci95_exact_t_pp` (`4.302652729696142`) 를 함께 기록한다. 참고로 $\nu = 2$ 양측 95% $t$-분위수의 닫힌 해는 $\sqrt{722/39} = 4.3026527297494637$ (`scipy.stats.t.ppf(0.975, 2) = 4.3026527297494619`) 이며 `T_EXACT` 오차 $5.33 \times 10^{-11}$, `T_REGISTERED` 오차 $2.73 \times 10^{-6}$ 이다 (`[직접 재현]`, `V6`). 두 방향 동시 규칙(`hi <= -2.0` AND `lo >= +2.0`) 및 4범주(`practical / direction_only / includes_zero / opposite`) 경계 8/8 통과 (`[직접 재현]`, `V6`).
- **사전등록 40번 줄 깨짐 (`▯.0%p`)**: `preregistration.md` 원 바이트(SHA-256 `7c3fb2256beee96d50b835472b3b59cf61e633e334993ce2483f34ea195c560b`) L40–41 대조 및 `redecode_prereg.py --check == fresh` 확인 결과, L40 의 `≤ −2` 가 CP949 모지바케로 손실된 것이며 L41 은 `+2.0%p` 를 보존한다 (`[직접 재현 · 원자료 대조]`, `V6`). 따라서 손실 문자를 추측하지 않고 `ladder.md §3` 원문(`≤ −0.020`, `≥ +0.020`) 을 따른 구현이 **정확히 옳다**. (보조 플래그 `boundary_within_1e9` 만 `MXB2-READ-P3-01`.)

### Q10. 위생 및 `block.txt` / `mb2read.sh`
- **리포 공개 위생**: `9803eb24c..d64a042f2` 7개 변경 파일 전수 스캔 결과 `HYGIENE_HITS = 0`, `CR = 0` (`[직접 재현]`).
- **출력 위생**: `out/` · `out.tgz` (결정론적 `mtime=0`, `mode=0600`) 에 `$HOME`, `resume_receipt.json` 의 `run_dir`, 정상 실행 시 사용자명이 포함되지 않음을 확인(`G9–G11`, `--only G` 직접 열람). `put_x`/`scrub` 의 단독 `USER` 미검사만 `MXB2-READ-P2-03` 으로 남김.
- **`block.txt` · `mb2read.sh`**: 첫 줄 `set +H`, `!` 0건, `\t` 0건, `\r` 0건, 6,382줄 · 413,478 B · `make_block.py --check` `fresh` (md5 `d144084150882a598088c1cce9048e97`), 3파일 + 9모듈 md5 게이트 통과 후에만 `check` 실행, 임시 `HOME` 설치 + `selfcheck` → `SELFCHECK_OK`, 실패하는 `~/.bashrc` 에서도 `mb2read.sh` 정상 동작 확인 (`[직접 재현]`, `V7`).

---

## 4. 리뷰 핀 이후 1저자 결정(프롬프트 6항) 타당성 검토

1. **개정안(`amendment_resume_draft_20261208.md`) 12-08 낮 비준**: 판독 값 0건 열람 상태에서 사전 비준되었으며, `mixer_b2_readout.py` 의 `post/` 234장 단일 궤적 사용 · `post_pre_resume_*` 비혼합 · 재개 표지 자격 검사가 개정안 §3–§5 와 일치한다 (`[원자료 대조]`). **타당함**.
2. **`B2S3C = (나)` 12-08 밤 비준 (`post_runtime_matches = true` 일 때만 수락, 아니면 결측 · `'회수 시점 이탈'`)**: `B2S3C` (`job 384762`) 는 `COMPLETED 0:0`, `runner_rc = 0`, `234/234` 정준 프레임, 회수 시점(종료 후 약 35.9 h) `post_runtime_matches = true` (런타임 드리프트 0) 를 갖춘 완주 런이며, 역시 판독 값 0건 열람 상태에서 비준되었다 (`[원자료 대조]`). 구현(`--b2s3c na`) 은 `post_runtime_matches is True` 일 때만 수락하고 `False` 면 `post_runtime_not_matched` 로 결측 처리하므로 비준 결정과 의미적으로 100% 합치한다 (`[직접 재현]`, `V5`). **타당함** (`RECOVERY_ONLY` 한계는 `readout.json`/`receipt.json` 에 기록됨).
3. **남은 2플래그 권고**: `--resumed-log rlc1` + `--count-rule observer` (§3 Q3 · Q8). 최종 실행 명령 권고:
   `bash ~/mixer_b2_readout_20261208/mb2read.sh start --b2s3c na --resumed-log rlc1 --count-rule observer`

---

## 5. 닫힌 항목 / 닫지 않은 것

| 닫힌 항목 (`[직접 재현 · 원자료 대조]`) | 닫지 않은 것 (`[미확인]`) |
|---|---|
| 등록 관측기 + 승인 B 8모듈 9/9 SHA-256 일치 및 `make_qualifier` 격리 | 실제 `ibb` 판독 결과 (1저자 실행 뒤 처음 열람) |
| `stage_archive` 234장 정준 검증 · `post_pre_resume_*` 비혼합 · `ladder.py` `archive()` 정합성 | 실제 `ibb` `b2_full_result.tar.gz` 내부 `log.liggghts` · `log.resume.liggghts` 실물(표 내부 `WARNING` 유무) |
| `RLC-1` 현실적 LIGGGHTS 3.8 합성 로그 통과 및 P2 공백 4종 반례 | `ibb` 로그인/계산 노드 `myenv` 의 `numpy`/`scipy` 설치 및 실제 `squeue`/`sacct` 동작 |
| U/C 단일 필드 변조 5/5 차단 · `pair_provenance` 차단 · `B2S3C` `ga`/`na` 분기 | 다중 시드 `fr_pair.py` 원본 (리포 밖 · `source.tar.gz` 내 존재 여부) |
| 화면 블라인딩(28 `say()` 전수 + 예외 주입) · `out/`/`out.tgz` 위생 · `block.txt` 설치/selfcheck | Python 3.8 도구 실행 (`scripts/test_mixer_b2_readout.py --python <3.8>` · 본 로컬 환경은 WSL Linux Python 3.14.10 / Windows Python 3.13.17 로 76/76 검증; 3.8 76/76 은 `[요청자 보고]`) |
| 정수 분자 전수 1,090,694쌍 왕복 0오차 · `Fraction` 산술 · `t` 비교 · `ladder.md §3` 정합성 | 보조 n=4 분석 · 비행 상태(`fr.md §1`) · 혼합지수 M (이 블록 범위 밖) |

---

## 6. 돌린 명령 및 증거

- 증거 폴더(바이트 그대로): `docs/reviews/agy_mixer_b2_readout_block_evidence_20261208/`
  - `verify_mxb2_readout.py` — 순수 SYNTHETIC + 커밋 메타 결정론 검증 스크립트 (WSL Linux Python 3.14.10 2회 연속 및 Windows Python 3.13.17 1회 실행 모두 바이트 동일, `CR=0`).
  - `verify_mxb2_readout_output.txt` — 위 스크립트 표준 출력 원본.
- 실행한 주요 로컬 명령 (서버 접속 0회):
  1. `python3 docs/reviews/mixer_b2_multiseed_20261202/readout_block/make_block.py --check` → `fresh (6382 lines, 413478 bytes, md5 d144084150882a598088c1cce9048e97)` (`[직접 재현]`).
  2. `python3 docs/reviews/mixer_b2_multiseed_20261202/redecode_prereg.py --check` → `fresh` (`[직접 재현]`).
  3. `python3 scripts/test_mixer_b2_readout.py` (로컬 WSL Linux Python 3.14.10 · NumPy 2.5.4 · SciPy 1.18.1) → `RESULT 76/76 passed` (`[직접 재현]`).
  4. 임시 `HOME` 에 `block.txt` 설치 후 `mb2read.sh selfcheck` 실행 → md5 12/12 통과, `SELFCHECK_OK` (`[직접 재현]`).
  5. `MB2READ_TEST_KEEP=1 python3 scripts/test_mixer_b2_readout.py --only G` → `20/20 passed`, 생성된 `out/readout.json` · `out/receipt.json` · `out/arms/B2S3U.json` · `out/SHA256SUMS` · `out.tgz` 직접 열람 확인 (`[직접 재현]`).
  6. `python3 docs/reviews/agy_mixer_b2_readout_block_evidence_20261208/verify_mxb2_readout.py` (2회 연속 WSL Linux + 1회 Windows) → `VERIFY_MXB2_READOUT_ALL_PASS`, 3회 바이트 동일 (`[직접 재현]`).
