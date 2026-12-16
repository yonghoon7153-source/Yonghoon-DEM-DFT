---
title: "GL 회신 (agy · ⚑보조) — DEM 요청문 03 묶음 (4a037a534) — A13 ①②③ 조건부 GO · B6 도달 불가 (읽기 전용) · C6 조건부 GO · P0 0 · P1 6 · P2 10 · P3 9"
date: 2026-12-16
updated: 2026-12-16
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, rerun, redaction, agy, reply, letter]
letter: GL
track: wad
channel: agy
kind: reply
status: 수령 2026-12-16 — 조건부 GO (P1 6 건 고친 뒤) · 처분표 kb/reviews/claude_GL_reconcile_dem03_gb_rerun_theta_kgy_2026_12_16.md
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: single-source
---

요청: `kb/reviews/codex_GL_prompt_dem03_gb_rerun_theta_kgy_2026_12_16.md` (Codex 와 같은 글 · 반박 두 곳 규칙)

> ⚑보조 — agy (Antigravity) 회신이다. Codex 와 같은 무게로 '확인됨' 처리하지 않는다 (CLAUDE.md §반박 두 곳 규칙).
> 원문 그대로 — 사용자가 채팅에 붙인 글 (2026-12-16 · 인계 ZIP 없음 · 이름표 없이 왔고 Codex 회신이 따로 'Codex_GL…' 으로 와서 agy 것으로 받음) · 붙인 글 sha256 `bf9d2db9c73ef382fc36b62f5fb2bea06d8ee01a5017f83516ef54ea3ba932d5` (27,513 B).
> agy 는 읽기 전용 사본 (`4a037a534` · 요청서 지문 17/18 일치) 에서 검토했다 · B 부는 fairchem 을 깔지 않고 코드 · 우리 증거로만 봤다 (회신 '검증 범위'). Codex 회신은 보지 않았다 (회신 머리).
> 본문의 호스트명 · 계정 꼴 문자열 (`esp-Z590-labgpu01` · `/tmp/torchinductor_kgy` · `alice` 등) 은 agy 재현용 가상 표식이다.

---

Verdicts

* A13 (i) Legacy-parent proof (`402147` → `r1` input): conditional GO — `D-2026-12-15-dem-req03-gbrlx010-rerun-r1` 개정 비준 + A-P1-1, A-P1-2, A-P2-2 수정 + `010_0.25_r1` 커밋 시 `rerun_ledger.json` 동반 커밋(A-P2-1) 조건.
* A13 (ii) Redaction proof (`111` / `110` / `010r1` 판독): conditional GO — A-P1-3(`fetch_block_v2` 가림/누출 검사), A-P2-3(`check_redaction_folder` 경로 탈출·0영수증 `rc=0`), A-P2-1(`read_redaction` 에서 `LEGACY_PROOF_FILE` 제외) 수정 조건.
* A13 (iii) `110` · `010r1` 제출 블록 및 `fetch_block_v2`: conditional GO — A-P1-3, A-P1-1, A-P1-2 수정(`gb_rigid_separation.py` 변경 시 θ V1 핀 재동기화 포함), A-P3-2(제출 블록 `HOME` 끝 `/` 및 중간 심볼릭 링크 표시 가림), A-P2-4(`stage2_submit_testkit.sh` 호스트 soname 격리) 보완 조건.
* B6 (Amendment 1 · plain-dict 경로 생산 도달성): not reachable (fairchem-core 2.21.0 + `relax_uma_d3.make_calc("uma", ...)` 기준 · `plain_dict_top.json` 트레이스백이 우리 래퍼가 아닌 fairchem 자체 `predict.py:134` 에서 발생함을 코드·증거로 확인; 로컬 미설치에 따른 read-only 범위 아래 명시). Part B 자체는 P0 없음 · B-P1-1 (1줄 수정) 후 GO.
* C6 (V1 standalone on `kgy`: `--check → --run → collection → cloud v1-judge`): conditional GO — C-P1-1(§4 `TMP`/`EXIT` 트랩을 서브셸 안으로 이동), C-P1-2(§4 호스트명·언더스코어 결합 `$USER`·다단계 심볼릭 링크 가림/누출 검사), B-P1-1(`relax_uma_d3.py` 1줄 수정), C-P2-1(`watch --kgy` `RC≠0`/`STOPPED.txt` 거짓 녹색 차단), C-P2-2(`home_ok` `readlink -m`) 수정 후 `theta_v1_kgy_pins.py --write` 재실행 조건.

검증 범위 및 제약 준수: 격리된 읽기 전용 사본(`4a037a534` · 요청 SHA-256 `17/18` 일치, 요청서 표 `gb_relax_parent_proofs.py` `f792222a08678ff5` 는 실제 `f792222a0867ff5f` 의 숫자 `8` 오타 1건)에서 수행 · 저장소 무변경 · 잡 제출·생산 계산·분리일 수치 기재 0건 · 타 리뷰어 회신 미열람. 실제 실행(`reproduced`): Part A(`gb_relax_parent_proofs` 112/112, `gb_rigid_separation` 56/263/255, `test_gbrlx010_rerun_e2e` 60/60, `fetch_block_v2` 52/52, `submit` 3종 호스트 `ld.so.cache` 실패 재현), Part B(`relax_uma_d3` 253/253, `gb_theta_uma` 355/355, `v1-run --preflight` rc=0, 모의 `torch`/`fairchem`/`OmegaConf` 64건 + AST 도달성), Part C(`run_gb_theta_uma_kgy` 54/54, `theta_v1_kgy_pins` 30/30 & `--check` rc=0, `watch` 159/159 & mutants 36/36, `test_theta_v1_kgy_block` 126/127 & venv 보정 후 `e01` 22/22, `test_theta_v1_block` 91/92 & 보정 후 `e01` 21/21, Part B↔`v1-judge` 통합 모의 실행). 읽기 전용(`read only`): 로컬 WSL venv에 `torch` · `fairchem-core 2.21.0` · `omegaconf 2.3.1` 미설치로 실제 로더 하네스 27/27 실행(`results/cases/*.json`), `fairchem-core 2.21.0` 내부 소스(`predict.py:134` · `AveragedModel`), `kgy_probe` 실물 출력, CUDA 경로 및 실물 1.17 GB 바인딩은 코드·증거 폴더 판독에 근거함.
Findings (P0–P3)
P0: 없음. (정상 경로에서 잘못된 가중치 봉인이나 실물 `402147` 데이터 변조 허용은 발견되지 않았음.)
P1 (실행·배포 전 필수 수정 — 6건, 전부 `reproduced`)

1. [A-P1-1 · `reproduced`] `_pp_source_reasons` 가 PP 줄 제거·형식 미세 변조·잡 폴더 밖 `pseudo_local` 경로에 완전 우회됨
   * 위치: `tools/wad/gb_rigid_separation.py:1704-1715, 1787, 3898, 3998` (설계 노트 `kb/projects/dem_req03_gb_relax_legacy_redaction_fix_2026_12_15.md:57` 의 "R1/`first_scf_from` 가 거른다"는 주장과 모순)
   * 재현 입력/상태: 실물 `gbrlx010_402147` 사본에서 `collect_402147.txt` 삭제·`legacy_parent_proof.json` 없음·손 `.postcheck`/`.receipt` 추가 후 (a) `PseudoPot. #` 4블록 삭제 → `prepare --rerun` `rc=0`, 자식 `read --relax` `rc=0` (`runner_status.pass=True`, `first_scf_from.pass=True`); (b) `02_open_relax.out` 에 한 줄 PP(`read from file: ~/work/pseudo/...`), `PseudoPot.#`, `~/work/pseudo_local/...`, `~/work/foo/../pseudo_local/...`, 상대경로 `pseudo_local/...` 5종 모두 `prepare --rerun` `rc=0`.
   * 최소 수정: `_pp_source_reasons(out_path, dirpath=None)` 에서 `txt.count("PseudoPot. #") == len(matches)` 및 실제 QE 출력(`Program PWSCF` 존재 시) `len(matches) >= 1`(또는 `len(PSEUDO_SHA256)`)을 요구하고, 각 경로에 `..` 금지·절대 또는 `~/...` 형식·부모 디렉터리명이 `pseudo_local` 이면서 그 상위 디렉터리명이 잡 폴더명(`os.path.basename(os.path.abspath(dirpath))`)과 일치하도록 검증.
2. [A-P1-2 · `reproduced`] 구 러너 폴더의 손 `.receipt` 거부가 `here_tags` 에 누락되고, `carried` 에서는 `--legacy_proof` 전달 시 우회됨
   * 위치: `tools/wad/gb_rigid_separation.py:3876-3907` 및 `1718-1728` (`L1721`: `if legacy_proof or not _legacy_mode(cdir): return None`)
   * 재현 입력/상태: (a) `collect_402147.txt` 를 유지한 `402147` 사본에서 `STOPPED.txt` 제거·`done.txt` `RC=0`·PP 줄 제거·손 `01/02.receipt` 추가 → `read --relax` `rc=0` (`pass=True`, `mode='receipt'`) (`here_tags` 루프가 `_legacy_mode(dirpath)` 미검사); (b) 구 러너 부모(`collect_402147.txt` + 손 `01_gb_relax.receipt`, PP 줄 제거)를 `carried` 로 넘길 때 `legacy_proof=None` 은 `legacy_hand_receipt` 거부이나 `legacy_proof='/dev/null'` 을 주면 `L1721` 이 즉시 `None` 반환 후 `L3918` 이 손 영수증을 현행 영수증으로 승인(`pass=True`).
   * 최소 수정: `L3876` `here_tags` 경로에서 `_legacy_mode(dirpath)` 이면 `legacy_hand_receipt` 거부 추가; `L1721` 에서 `if not _legacy_mode(cdir): return None` 을 먼저 검사한 뒤 `ct + ".receipt"` 존재 거부를 `legacy_proof` 유무와 무관하게 선행 적용.
3. [A-P1-3 · `reproduced`] `fetch_block_v2` 가 링크된 `$HOME/work` · 중간 심볼릭 링크 경로를 가리지 못하고 `grep -w "$U"` 가 `${USER}_work` 를 놓쳐 원격 push 로 누출됨
   * 위치: `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:124-126, 176, 184-185` (`run_gb_relax_ibb.sbatch:78,189,235` 의 `RR=$(readlink -f .)` 와 상호작용)
   * 재현 입력/상태: (a) `$HOME/work -> /scratch/alice_work` (`U=alice`) 및 3단 링크 중간 경로(`.../l2_mid_acct/work/...`, `U=mid`)에서 `sed` 가 그대로 통과하고 `grep -rlwF -- "$U"` 가 `_` 를 단어 문자로 취급해 `H_LEAK=0 U_LEAK=0` 으로 누출 통과; (b) `HOME` 에 `#` 포함 시 `sed` 구문 오류(`SED_RC=1`); (c) `HOME` 끝 `/` 시 `~work/...` 손상; (d) `HOME=/tmp/u` 시 `/tmp/u_other` 가 `~_other` 로 오치환.
   * 최소 수정: `H0=${HOME%/}`, `HP=$(cd "$H0" && pwd -P)`, `JDP=$(cd "$JD" && pwd -P)` 및 `$H0` 중간 심볼릭 링크 단계를 모두 수집해 가장 긴 순으로 `#` 이스케이프 + 경로 경계(`$E/` → `~/`, 끝 `$E` → `~`) 치환; 누출 검사에 `-w` 외에 비-영숫자 경계 또는 경로 토큰 내 `$U` 포함 검사(`grep -rlE "(^|[^A-Za-z0-9])${U}([^A-Za-z0-9]|$)"`) 추가.
4. [B-P1-1 · `reproduced`] `torch.load` 되지 않은 패키지 보조 `.pt` 를 raw `open()` 으로 읽으면 원시 열기 거부와 2.21.0 SHA-256 핀을 모두 우회함
   * 위치: `tools/wad/relax_uma_d3.py:2302` 및 `2351-2354`
   * 재현 입력/상태: `L2302` 가 `aux_loads` 실제 로드 여부와 무관하게 `_UMA_AUX_PKG_RELPATHS`(`Jd.pt`, `wigner_d_coefficients.pt`)를 `io_read_paths` 에서 무조건 제외하는 반면, `L2351-2354` 는 `rel_ in aux_by_rel` 일 때만 `open()` SHA-256 을 대조함. 디스크에서 변조된 `wigner_d_coefficients.pt` 또는 `Jd.pt` 를 `torch.load` 없이 `open(..., "rb").read()` 로 직접 읽는 모의 로더(`B5a`, `B5a2`)에서 `conflicts=[]`, `weights_match=True` 로 통과.
   * 최소 수정: `aux_by_rel` 생성(`L2345-2350`)을 `io_read_paths` 계산 앞으로 옮기고 `L2302` 를 `if _pkg_relpath(r["path"], _pkg_root) not in aux_by_rel` 로 변경(1줄 수정).
5. [C-P1-1 · `reproduced`] §4 회수 블록이 사용자 대화형 로그인 셸에 `TMP` 변수와 단일 따옴표 `EXIT` 트랩을 남김
   * 위치: `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:207`
   * 재현 입력/상태: `TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT` 가 `(...)` 서브셸 바깥에서 실행되어, 블록 종료 후 `/tmp/tmp.*` 가 남고 이후 같은 셸에서 `TMP="$PE4/precious_user_dir"` 로 재지정한 뒤 셸 종료 시 `precious_user_dir` 가 `DELETED_BY_TRAP`.
   * 최소 수정: `TMP=$(mktemp -d) && trap 'rm -rf "$TMP"' EXIT` 를 `L208` `{ (` 서브셸 내부 첫 줄로 이동.
6. [C-P1-2 · `reproduced`] §4 회수 블록 가림·누출 검사가 호스트명, 언더스코어 결합 `$USER`(`/tmp/torchinductor_kgy`), 다단계 링크 중간 경로를 누출하고 실제 경로 셸 비대칭 실패를 유발함
   * 위치: `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:182, 222, 232, 235-236`
   * 재현 입력/상태: (a) `run.log` 에 호스트명 `esp-Z590-labgpu01`, PyTorch 실제 캐시 형식 `/tmp/torchinductor_kgy/triton_cache`, 3단 링크 중간 경로 `.../mid_nas_lab/acct_link/...` 가 있을 때 §4 전체 블록이 `COLLECT_RC=0` 으로 커밋·push 성공; (b) §2-1 실제 경로 셸(`HOME=$(cd ~ && pwd -P)`)에서는 `$HOME == $HP` 라 로그에 논리 홈(`/home/kgy/...`)이 찍히면 `sed` 가 못 지워 `⛔ 계정 이름 남음 (rc=1)` 로 §2-1:140("두 셸 다 돼요") 주장과 충돌(fail-closed).
   * 최소 수정: `L222`, `L236` 에 `$(hostname)`·`$(hostname -s)` 검사 및 `grep -rqE "(^|[^A-Za-z0-9])${U}([^A-Za-z0-9]|$)"`(`$(id -un)` 포함) 추가; `L232` 에서 정규식 `sed` 대신 링크 중간 경로 + `getent passwd "$(id -un)" | cut -d: -f6` 까지 수집한 리터럴 문자열 치환(`python3 -I` 등) 사용.

P2 (보완 권장 — 10건, 전부 `reproduced`)

* [A-P2-1 · `reproduced`] `LATER_WRITTEN` 원장 삭제/편집으로 재시도·응력 상한 우회 및 현행 폴더에 `legacy_parent_proof.json` 혼입 허용 (`tools/wad/gb_relax_parent_proofs.py:86, 137`; `tools/wad/gb_rigid_separation.py:1826-1835, 2168-2182`)
   * `rerun_ledger.json` 삭제 시 새 클론(미추적 `.gb_relax_ledger.json` 없음)에서 `legacy --check rc=0` & 2회차 `prepare --rerun rc=0`; `stress_ledger.json` 삭제 또는 `state="ok"` 변조 시 `raw_sums=True` & `prepare --stress rc=0`; 현행 폴더에 임의 `legacy_parent_proof.json` 투입 시 `raw_sums=True`.
   * 최소 수정: `read_redaction` 에서는 `LATER_WRITTEN` 에서 `LEGACY_PROOF_FILE` 제외; `rerun_ledger.json`/`stress_ledger.json` 을 파생 입력 커밋에 포함; `prepare_stress` 가 알 수 없는 `state` 값을 거부.
* [A-P2-2 · `reproduced`] `derive_legacy` 의 느슨한 필드 검사(`EXIT_LEFT`, `SKIPPED`, `sacct`, PP 원소 대응, `01`/`02` 순서, `RC=137`) (`tools/wad/gb_relax_parent_proofs.py:147-152, 216-254`)
   * 재해시된 `402147` 사본에서 `EXIT_LEFT=02_open_relax.EXIT ../../../evil.EXIT`, `SKIPPED` 내 `.receipt(l)`/`.tainted(d)`, `sacct` 빈 `Elapsed/Start/End`·중복 `.extern`·임의 부단계·잘못된 `.batch` JobName, `Cl↔Li` 라벨 맞바꿈, `01` `JOB DONE` 누락(하류 R1은 잡음), `02` `JOB DONE.` 이 `Program stopped by user request` 보다 앞선 경우, `RC=137` 이 모두 `derive_legacy` 통과.
   * 최소 수정: `EXIT_LEFT=없음` 고정, `SKIPPED` 의 `.tainted`/`.receipt`/`.postcheck`/`(l)` 거부, `sacct` `.batch` 이름·비공백 시간·유일 `JobID`·허용 부단계(`.extern`) 강제, PP 원소-UPF 매핑 및 `stopped < JOB DONE` 검사 추가.
* [A-P2-3 · `reproduced`] `redaction --dir` (`check_redaction_folder`) 경로 탈출 및 0영수증 `rc=0`, `redaction_accepts` `JOB=` 미대조·`raw==red` 허용 (`tools/wad/gb_relax_parent_proofs.py:341, 355-396`)
   * 빈 폴더에서 `rc=0`, `STEP=../../outside` 영수증으로 외부 파일 직접 일치 `rc=0`, `JOB=999999 wrong` 및 `raw == red` 에서 `redaction_accepts` `(True, None)` 반환 (`gb_rigid_separation.py` 는 `check_redaction_folder` 미호출·`_redaction_ok` 에서 realpath 검사하므로 독립 CLI/위생 문제).
   * 최소 수정: `STEP == fn stem` 및 `realpath` 폴더 내부 고정, 0영수증 시 `rc=2`, `raw == red` 거부.
* [A-P2-4 · `reproduced`] `stage2_submit_testkit.sh` 가 실제 시스템 soname(`libmpi.so.40`, `libcuda.so.1`)을 사용해 OpenMPI/NVIDIA·WSL 호스트에서 시험 실패 (`tools/wad/stage2_submit_testkit.sh:77-83, 191, 206`)
   * WSL 호스트에서 `testkit 13/15`, `010r1 86/88`, `submit_blocks_v2 150/154` 실패(`s02`/`s16`/`c26b`/`c26g`).
   * 최소 수정: 가짜 MPI soname 을 `libmpi.so.9999` 로 분리하고 `libcuda.so.1` 캐시 존재 시 `ld.so --inhibit-cache` 또는 환경 분리 처리.
* [B-P2-1 · `reproduced`] `torch.load` 이후 패키지 보조 파일 덮어쓰기(`"wb"`) 미탐지 (`tools/wad/relax_uma_d3.py:2446`)
   * `get_predict_unit` 도중 `torch.load(wigner)` 후 `open(wigner, "wb")` 덮어쓰기가 `c0` 만 검사하는 `L2446` 을 통과(`conflicts=[]`).
   * 최소 수정: `io_writes` 내 `_UMA_AUX_PKG_RELPATHS` 경로 포함 시 충돌 기록(또는 반환 시 로드된 보조 파일 재해시).
* [B-P2-2 · `reproduced`] `_float32_cast_sha` 에 유한성 검사 누락(`float64(1e39)` ↔ `float32(+inf)` 일치, NaN payload 붕괴) (`tools/wad/relax_uma_d3.py:341-365`)
   * 유한 `float64([[1e39]])` 가 `float32([[+inf]])` 로 오버플로되어 바인드·사전봉인 모두 `weights_match=True`/`verify_ok=True`; 서로 다른 `float64` NaN payload(`0x7ff8000000000001`)와 `float32` NaN(`0x7fc00000`)이 일치해 `L359` 주석과 불일치.
   * 최소 수정: `_float32_cast_sha` 에서 `float32` 캐스트 후 `isfinite().all()` 이 거짓이면 `None` 반환.
* [B-P2-3 · `reproduced`] `gb_theta_uma.py` `v1_judge` 가 봉인 JSON 의 `fairchem.core == "2.21.0"` 및 `aux_package_loads` 핀 해시를 오프라인 재검증하지 않음 (`tools/wad/gb_theta_uma.py:1037-1088`; `tools/wad/relax_uma_d3.py:1394-1488`)
   * 봉인 JSON 에서 `jd_value_rule` 변조(`Jd_3`)는 거부되나, `calc["fairchem.core"]="2.20.0"` 또는 `aux_package_loads[0]["sha256"]="0"*64` 변조(유효 `--sha256` 동반)는 `v1_judge(allow_mock=False)` 통과(`4a037a534` `v1_run` 은 런타임에서 차단하므로 오프라인 재검증 패리티 간극).
   * 최소 수정: `validate_weight_transform_evidence` 에 `aux_package_loads` 핀·개수 검증 추가(선택적으로 `v1_judge` `not allow_mock` 에 버전 핀 검증 추가).
* [C-P2-1 · `reproduced`] `watch_gb_theta_uma_ibb.sh --kgy` 가 `RC=4` + `STOPPED.txt` 로 거부된 봉인에 녹색 `V1 봉인 ✓` 출력 (`tools/wad/watch_gb_theta_uma_ibb.sh:229-250`; `tools/wad/run_gb_theta_uma_kgy.sh:230-231`)
   * `SEALCHK` 실패로 `RC=4`·`STOPPED.txt` 가 쓰인 뒤에도 `L231` 이 `sealed_ok "$sj"` 만 검사해 사용자에게 §4 회수 신호 문구를 출력(§4 가 `STOPPED.txt`/`RC=4` 로 최종 차단하므로 저장소 오염은 없음).
   * 최소 수정: `L231` 을 `[ ! -s STOPPED.txt ] && grep -q '^RC=0 ' done.txt && sealed_ok "$sj"` 로 제한.
* [C-P2-2 · `reproduced`] `run_gb_theta_uma_kgy.sh:69` `home_ok` 가 `~/work` 링크(`~/work/runs` 미생성 상태)에서 `--check` 거짓 통과 (`tools/wad/run_gb_theta_uma_kgy.sh:69-71`)
   * `~/work -> /data/...` 상태에서 `~/work/runs` 가 아직 없으면 `--check` `rc=0` 통과 후 `--run` 에서 폴더 생성 직후 `rc=2` 실패.
   * 최소 수정: `L69` 를 `[ "$(readlink -m "$RUNS")" != "$RUNS" ]` 로 변경.
* [C-P2-3 · `reproduced`] 블록 시험 `ENVP()` 가 venv `PATH` 를 떨어뜨려 `e01 ⑤` 실패 + §5 `JR=1` 충돌 문구 혼동 (`tools/wad/test_theta_v1_kgy_block.sh:187`; `tools/wad/test_theta_v1_block.sh:164,172`; `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:275-277`)
   * venv 전용 환경에서 `e01 ⑤` 가 `ModuleNotFoundError: numpy` (`rc=1`) 로 종료하면서 §5:276 이 `v1-judge 종료 1 (0 통과 · 1 못 넘음)` 을 출력한 뒤 `L277` 에서 폴더 삭제(fail-closed).
   * 최소 수정: 두 시험 스크립트 `ENVP()` 에 `$(dirname "$PY3")` 추가; §5:276–277 에서 `[ -s "$O/v1_gates.json" ]` 확인을 판정 문구 출력 앞으로 이동.

P3 (경미한 견고성·문서 정비 — 9건)

* [Doc-P3 · `reproduced`] 요청서 GL 표 SHA-256 오타: `tools/wad/gb_relax_parent_proofs.py` 의 `4a037a534` 실제 SHA-256 앞 16자는 `f792222a0867ff5f`(요청서 `f792222a08678ff5` 의 `8` 오타).
* [A-P3-1 · `read only`] `legacy_parent_proof.json` 바이트 재생성 비교에 설명 문구(`rule`, `cannot_prove`) 포함 (`tools/wad/gb_relax_parent_proofs.py:92-98, 255-288`): 문구 수정만으로 기 커밋 증명 무효화 → 기계 필드만 비교하거나 스키마 상수로 동결.
* [A-P3-2 · `reproduced`/`read only`] 제출 블록 표시 가림 끝 `/`·중간 링크 누출 및 문서 드리프트 (`kb/projects/dem_req03_gbrlx010r1_submit_block_2026_12_15.md:144`, `dem_req03_stage2_submit_blocks_v2_2026_12_15.md:75,118,192`, `dem_req03_gb_relax_legacy_redaction_fix_2026_12_15.md:225`): `H0=${HOME%/}` + `readlink -f "$LM"` 비교 1줄 보강; 설계 노트 `L225` 의 "111/110 미반영" 문구와 `L192` 의 root 전용 `17/17` 표기 갱신.
* [B-P3-1 · `reproduced`] config 메타데이터 내 고립 UTF-16 서로게이트(`\ud800`)가 `_is_pure_metadata_value` 통과 후 미처리 `UnicodeEncodeError` 발생 (`tools/wad/relax_uma_d3.py:403,450`): fail-closed이나 `tv is str` 에 `val.encode("utf-8")` 검증 추가 권장.
* [B-P3-2 · `reproduced`] 기존 `open()` 훅이 확장자 없는 심볼릭 링크 → `.pt` 대상을 `io_ckpt_reads` 에서 놓침 (`tools/wad/relax_uma_d3.py:2053`): `_is_ckpt_name(sfile) or _is_ckpt_name(rp)` 로 보강(기존 결함, `torch.load` 무영향).
* [B-P3-3 · `reproduced`/`read only`] 경미한 fail-closed 엣지: `dataclasses.asdict(ret_res)` `TypeError`(`_TrackedWeightsDict.__init__` 3인자), 혼합 타입 이중 `torch.load` (`relax_uma_d3.py:2426` 에 `all(r.get("checkpoint_container") is not None ...)` 보강), `.pyc` 단독 설치 fail-closed.
* [C-P3-1 · `reproduced`] `gpu_ok` 비-쉼표 줄 우회·`nvidia-smi` `timeout` 없음·`CUDA_VISIBLE_DEVICES` 미해제 (`tools/wad/run_gb_theta_uma_kgy.sh:43,115,121,124`): compute-apps `rc=0` + `"Insufficient Permissions"` 비-쉼표 줄이 통과 → `NF > 0 && (NF < 2 || $2 !~ /^[0-9]+$/)`, `unset CUDA_VISIBLE_DEVICES`, `timeout` 추가.
* [C-P3-2 · `reproduced`] tmux 밖 실행 시 고아 `sleep 5`/`sleep 7200` 잔존 및 워치독 `SIGKILL` 폴백 없음 (`tools/wad/run_gb_theta_uma_kgy.sh:189,221,223`): `pkill -P` 및 `TERM` 후 `KILL` 폴백 추가.
* [C-P3-3 · `reproduced`] `ckpt_ok` `find -H` 가 심볼릭 링크된 캐시 하위 폴더 내 2번째 `.pt` 미탐지 (`tools/wad/run_gb_theta_uma_kgy.sh:99`, 런타임 `relax_uma_d3`+`SEALCHK` 는 차단) → `find -L`.
* [C-P3-4 · `reproduced`/`read only`] §4 `show-toplevel` 검사 누락(`md:226`), `theta_v1_kgy_pins.py --check` 마커 밖 변조 미감지(`Probe F`), §4/§5 `grep` 기반 `checkpoint_sha256` 매칭, `done.txt` `-e` vs `-s` 불일치.

Short Answers to Questions
Part A (A1–A12)

* A1: 사후 검사보다 약하지만(MD5, `RUNTIME_SHA256` 및 실행 후 입력/PP 대조 부재), 단일 고정 이력 잡 `402147` 에 한해 `D-2026-12-15-dem-req03-gbrlx010-rerun-r1` 개정 비준 + A-P1-1, A-P1-2, A-P2-2 수정을 전제로 conditional GO.
* A2: `sacct` 필수 요구는 적절하나 현재 `LG-19..22` 는 너무 느슨함(빈 시간 열, 중복 `.extern`, 임의 부단계, 잘못된 `.batch` 이름, `RC=137` 통과 — A-P2-2). `srun` `.0` 실패 거부는 `mpirun` 으로 돈 `402147` 에는 문제없음.
* A3: 충분함. `dft_plan.json` 교차 쌍 외에도 저장소 `db/raw/**/*.out` 전수 스캔 결과 `P` MD5(`8b930f41…`)는 114건, `Cl` MD5(`fc6f6913…`)는 99건의 독립 QE 출력에서 충돌 0건으로 재확인됨.
* A4: 거부해야 함. 실물 `402147` 은 `EXIT_LEFT=없음` 이며 QE 는 `EXIT` 를 소비 후 삭제함. `EXIT_LEFT=없음` 고정 + `SKIPPED` 오염/영수증/링크 거부 필요(A-P2-2).
* A5: 우회 재현(A-P1-1). PP 줄 없는 출력·형식 변조·`~/work/pseudo_local`·`..`·상대경로 모두 통과하며, R1/`first_scf_from` 도 이를 거르지 못함. 과도 거부 측면에서 현재 `db/` 내 `.receipt`/`.postcheck` 0건이라 기존 기록 영향은 없음.
* A6: 3가지 우회 재현: ① `collect_402147.txt`+증명 모두 삭제 + PP 줄 제거/변조 + 손 영수증(A-P1-1), ② `collect_402147.txt` 유지 + `here_tags` 손 영수증(A-P1-2), ③ `carried` 에 `--legacy_proof /dev/null` 전달로 `legacy_hand_receipt` 무력화(A-P1-2).
* A7: `gb_rigid_separation.py` 내부의 `OUT_SHA256` 한정 예외 + `RAW_SHA256SUMS` + `_redaction_ok` realpath 구속은 타당하나, `fetch_block_v2` 가림/누출 결함(A-P1-3)과 `check_redaction_folder`/`redaction_accepts` 결함(A-P2-3) 보완 필요.
* A8: 기계 필드 검증 의도는 좋으나 설명 문구(`rule`, `cannot_prove`)까지 바이트 해시에 묶여 과민함(A-P3-1).
* A9: 우회 재현(A-P2-1). `rerun_ledger.json` 삭제 시 새 클론에서 2회차 재시도 통과, `stress_ledger.json` 삭제 또는 `state="ok"` 편집 시 응력 잠금 통과, 현행 폴더에 `legacy_parent_proof.json` 투입 시 `raw_sums` 통과.
* A10: 서명 없는 기존 GI 영수증 모델과 동일한 위협 모델(실수 방지·출처 감사 목적, 악의적 클러스터 사용자 방어 아님)로 수용 가능하며 설계 노트 §4 에 정직하게 명시됨.
* A11: 누출 재현(A-P1-3, A-P3-2). 3단 링크의 최종 실경로는 가려지나 중간 링크 경로와 링크된 `$HOME/work`(`/scratch/alice_work`, `run_gb_relax_ibb.sbatch` 의 `readlink -f .`)가 누출되고 `grep -w` 도 `${USER}_work` 를 못 잡음. `HOME` 끝 `/` 도 누출/손상 유발.
* A12: 증명 파일이 없는 실물 `gbrlx010_402147` 에선 GI(`8eefa098d`)와 `rc`/JSON/stdout/stderr 바이트 동일 확인. 손상·빈·심볼릭링크 증명 파일과 `gb_relax_parent_proofs.py` 부재 모두 fail-closed 확인. 실제 조용한 오승인 경로는 A-P1-1, A-P1-2 두 건.

Part B (B1–B5, B7–B8; B6 는 상단 Verdict 참조)

* B1 (`reproduced` 모의 + `read only` `lookalike.json`): `_resolve_mlip_ckpt_class` (`relax_uma_d3.py:247-266`) 는 `sys.modules` 만 읽고(미임포트 시 `None` → fail-closed), 모듈명·qualname·4필드 순서·`realpath` 의 정확한 상대경로 `units/mlip_unit/api/inference.py` 를 검사하며, `type(res) is cls` 및 `set(vars(res)) == set(_MLIP_CKPT_FIELDS)` 로 서브클래스·추가 속성·가짜 `__file__` 을 전부 차단함. 안전함.
* B2 (`reproduced` 모의 + `read only` `positive.json`/`ema_model_ambiguity.json`): `dataclasses.replace` 로 두 필드를 감싸 `getattr`·`__dict__`·`dict()`·`{**d}`·`update()`·`|=`·`|` 모두 추적되며, `_metadata`/`version_only` peek 은 오경보 없이 통과하고 비-버전 `_extra_state`·`pure_extra_meta` 불일치·이중 읽기는 거부됨. `ema_state_dict` 153키(`n_averaged` + `module.`)는 `fairchem` `AveragedModel` 이 실물 라이브 모델에도 동일 키를 두므로 정합(`read only`).
* B3 (`reproduced` 모의 + `read only` `omegacfg_preseal.json`/`kgy_probe`): 정확히 `DictConfig`/`ListConfig` 만 `to_container(resolve=False, throw_on_missing=False, enum_to_str=True)` 로 평탄화해 리졸버 미실행·서브클래스 거부·순환/깊이>16/비순수 객체 거부·`{1,"1"}`·`±0.0`·`list/tuple`·`str/bytes` 구분을 확인함(유일한 경미 엣지: B-P3-1). "지문 기록만, 미비교"는 `D-2026-12-16` ②(a) 와 일치.
* B4 (`reproduced` 모의 + `read only` `jd*.json`/`nonjd*.json`): `MLIPInferenceCheckpoint` + `kind=="module"` + `exact` + 원시 키 일치 + `backbone.Jd_0..2` + `float64↔float32` + 동일 shape 에만 엄격히 한정됨(`Jd_3`, `_orig_mod.backbone.Jd_0`, 원시 키 불일치, `float16`, 동일 `float64` 1-ULP 변조, `ev_rec` 변조 모두 거부; `v1_run`→`v1_judge` 종단 통과). 단 `_float32_cast_sha` 에 유한성 검사(`isfinite`) 추가(B-P2-2) 및 `v1_judge` 오프라인 재검증 보강(B-P2-3) 필요.
* B5 (`reproduced` 모의 + `read only` `results/cases/*.json`): `fairchem.core.__version__ == "2.21.0"` 핀과 `torch.load` 경로/심볼릭링크/파일핸들(`BytesIO`·비0 오프셋 거부)은 견고하나, 미로드 보조 `.pt` 의 raw `open()` 맹점(B-P1-1, 필수 수정)과 로드 후 덮어쓰기(B-P2-1), 기존 확장자 없는 심볼릭 링크(B-P3-2) 보완 필요.
* B7 (`read only` + 코드 검증): CUDA 추가 `torch.load`, GPU `float64→float32` 캐스트 1비트 차, 실물 1.17 GB 바인딩 3건 모두 B-P1-1 수정 후에는 fail-closed(오봉인 불가). 가장 저렴한 사전 확인은 `kgy` GPU 에서 2원자 셀 1회 비봉인 스모크(`make_calc_bound("uma","cuda")` → 단일점 1회 → `verify_calc_active_weights`, 에너지 수치 출력 없이 불리언·dtype·키 수·`aux_package_loads` 만 출력, ~15–30초).
* B8 (`reproduced` diff + AST 도달성): 영향 0건. `gb_theta_uma.py` V1 경로는 `gb_rigid_separation` 에서 무변경 상수 3개(`EV_A2_TO_J_M2`, `DELTAS`, `KPROBE_DELTAS`)만 읽으며, 전체 비-자가시험 함수에서도 Part A 수정 함수로의 전이 호출 0건 및 `gb_relax_parent_proofs` 는 지연 임포트뿐임.

Part C (C1–C5)

* C1 (`reproduced`): 3회 GPU 게이트 경계(`8000/8001`, `1023/1024`, `[N/A]`, 복수 GPU, 비-3090) 및 `python -I`(`gb_theta_uma.py:119` `sys.path` 삽입, venv `site-packages` 유지) 정상. 실행 중 타 잡 진입 시 OOM/시그널/2시간 타임아웃 모두 `v1_uma_energies.json` 미작성으로 fail-closed 이므로 ~5분 잡에 수용 가능. 단 비-쉼표 줄 우회·`CUDA_VISIBLE_DEVICES` 미해제(C-P3-1), 고아 `sleep`/워치독 `SIGKILL`(C-P3-2), `find -H`(C-P3-3) 보강 권장.
* C2 (`reproduced` AST 전수 감사): V1 `--check`/`--run` 경로에서 실행되는 모든 코드(6개)와 입력(19개)이 핀에 누락 없이 포함됨(`watch` 는 읽기 전용·의도적 미핀). 단 `theta_v1_kgy_pins.py --check` 가 마커 바깥 변조를 보지 못함(C-P3-4).
* C3 (`reproduced`): §5 블록 코드(`md:271`)가 `HEAD` 커밋의 `kb/open_items.md` 와 카드 내 `$SHA` 존재를 강제하므로 블록 순서 준수 시 안전함(CLI 직접 호출은 미강제). Part B `relax_uma_d3.py` ↔ `v1-judge` 통합 호환성도 모의 `MLIPInferenceCheckpoint` + `Jd` 캐스트로 종단 통과 확인.
* C4 (`reproduced`): `v1_uma_energies.json` 자체는 바이트 무변경 복사되며 §2-1 실제 경로 셸에서 `_home_scrub` 이 내부 경로를 `~` 로 깔끔히 제거함. 그러나 §4 로그 가림·누출 검사에 호스트명·`/tmp/torchinductor_kgy`·중간 링크 경로 누출과 실제 경로 셸 불일치가 재현되어 C-P1-2 수정이 필수이며, `home_ok` 도 C-P2-2 수정 필요.
* C5 (`reproduced`): `git -C "$W" push origin HEAD:refs/heads/$B` 가 정확히 마지막 줄 최종 명령(`md:244`)이고, ①–④ 어떤 실패도 `|| { ...; false; }` 로 push 를 차단하며 `git add "$DST"` 만 스테이징함. 단 `TMP`/`EXIT` 트랩의 대화형 셸 오염(C-P1-1) 수정 및 `show-toplevel` 검사 추가(C-P3-4) 필요.
