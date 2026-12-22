[AGY 독립 리뷰] COAT3B0R3-TOOL-V28-1222 — HOLD
요청: docs/reviews/rebuttal_coat3b0r3_tool_v28_request_20261222.md

> **표지**: Antigravity 독립 반박 (Codex verified 아님) · `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R3-LA-C2` · r2 = `3B0_R2_HOLD` · 등록 `coating_stage3b0_r3_7disk_baseline_20261216_v1` · study scope `STAGE3B0_R3_7DISK_BASELINE_NU_FIXED_C2`
> **리뷰 핀**: `bcd069816c89330652753fa73fa3b84eac4593da` (가지 `claude/stoic-knuth-NObVQ-backup` · 로컬 리뷰 가지 `agy/review-coat3b0r3-v28-1222` · 지난 리뷰 핀 `721925b6617e48bd0459d6b635ce8c29b4d1dce7`)
> **실행 환경**: Python `3.14.10` · NumPy `2.5.4` · Unicode `16.0.0` (`unicodedata.unidata_version`) · Linux `multiprocessing.get_start_method() == "forkserver"` (보조 확인용 시스템 인터프리터 Python `3.12.3` · Unicode `15.0.0`, NumPy 미설치)
> **대상 지문**: `scripts/coating_mpm_stage3b0_r3.py` (327,744 B · sha256 `3340f15cac9aabd5e58e9f5d3678563fabeb7be7e081e3bc39c22bd5543c878e`) · `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` (38,289 B · sha256 `39c8528bffab884fe0418e714763f6ff19130e14a5380e2b8b5fe4059765d769` · `md5=892a4088b845cba0ed49e81abda81a37`) · `docs/reviews/coating_stage3b0_r3_run_20261216/r3_block.txt` (38,988 B · sha256 `13aa51baa83a7d96f51933d5d1e9d350c46819f621ab5231df15764ff396b474`) · `scripts/test_coating_mpm_stage3b0_r3.py` (705,232 B · sha256 `b1a5c5d85d25caf9f9b5b79752ebf091ed7a1b8b8772e2ae72448bb2ad7d361c`) · `docs/reviews/coating_stage3b0_r3_registration_addendum_v27_20261222.md` (12,582 B · sha256 `e208fab461d733a877c5e13b5ed17960e136d850be169267a0f075281b3365e4`)
> **독립 증거**: `docs/reviews/agy_coat3b0r3_tool_v28_evidence_20261222/verify_coat3b0r3_v28.py` (32,008 B · sha256 `790f847958153518a38ccd3bc84d54d47d2fd8041980023a79580eb6d0edb7f1`) · 출력 `docs/reviews/agy_coat3b0r3_tool_v28_evidence_20261222/verify_coat3b0r3_v28_output.txt` (5,160 B · 63줄 · 2회 연속 실행 바이트 일치 · rc 0 · stderr 0 B · sha256 `43605c5bb44ae8b5c4f646502b7c8a517888324728d2c2e72fd2d52644e32b08`)
> **실행 범위 및 s404 투명 보고**: 등록 런 0 · 서버 접속 0 · 실제 제출 0 · 제한 자료 열람 0 · 동결 자산 17/17 + 보충 v25 + 등록 초안 0바이트 무변경 확인. 단, 요청서 §5 공식 재현 명령 `docs/reviews/coating_stage3b0_r3_run_20261216/v28/evidence/scripts/attack_replay.sh` 를 Python 3.14.10 에서 실행하는 중 `docs/reviews/coating_stage3b0_r3_run_20261216/v27/preattack_20261222/cx/a4_rerunenv_guard_accounting.py` 가 Python 3.14 기본 `forkserver` 로 9개 워커에 진짜 잠긴 MPM 코어를 기동시킨 사고를 6분 시점에 감지해 즉시 프로세스를 강제 종료하고 임시 폴더를 미열람 삭제했다 (완주 영수증 0건 · `a4` 출력 0 B · 관측된 `s404` 값 0건 · 아래 `R3V8A-P102`). 이후 모든 독립 검증과 증거 스크립트는 MPM 0걸음으로만 수행했다.

## 결론 · 범위

- **판정**: **HOLD** (코팅 Stage 3B-0 r3 도구 v2.8 본 발사 진입 보류 · 최소 수정 v2.9 + 초좁은 재확인 필요).
- **요약**:
  - v2.7 + v2.8 의 핵심 설계인 **쓰는 순간 해시 묶음 (`AttemptWriter` · `record_binding` · `read_attempt_files`)** 자체는 매우 탄탄하다. 지난 회차의 자기 지적 `R3V6A-P101`–`P104` · `P201`–`P203` · `P301`, `R3V27-P101`–`P102`, 그리고 `CA27-01` · `03`–`12` 는 닫혔고, 가벼운 시험 155/155 (`skipped=1`), 동결 r2 회귀 11/11, 운영자 무작위 걸음 (`docs/reviews/coating_stage3b0_r3_run_20261216/v28/evidence/scripts/operator_walk.py`) 25×25 어긋남 0, 아홉 반례 스크립트 (`docs/reviews/coating_stage3b0_r3_run_20261216/v27/evidence/scripts/nine_edits.py`) 32/32 멈춤, 단일 일꾼 공격 반례 12건 (11건 바이트 일치 · `a14` 는 호스트 정보 JSON 해시만 상이), 생성기 `--check` 핀 20/20, 동결 17 + 보충 v25 18/18 일치를 모두 확인했다 `[직접 재현]`.
  - 그러나 v2.8 이 새로 넣은 길에서 **요청서 Q2 · Q3 · §4 HOLD 규칙을 직접 깨는 새 P1 2건** (`R3V8A-P101` · `R3V8A-P102`) 을 직접 재현했다 `[직접 재현]`:
    1. **`R3V8A-P101` [P1 — 도구 본체]**: v2.8 의 시작 못 한 팔 첫 실행 경로 `first_run_refusal` (`scripts/coating_mpm_stage3b0_r3.py` L4455–L4476) 과 `rerun_allowed` (L4491–L4496) 가 `record_binding` (`_record_faults`) 해시 검사를 **전혀 수행하지 않는다**. `AttemptWriter` 로 정직하게 쓴 뒤 해시 파일은 건드리지 않고 디스크에서 기록만 고치거나 지우면 (`RECORD_HASH_MISMATCH` · `RECORD_MISSING_AFTER_WRITE` · `RECORD_HASH_ABSENT`), `--rerun-check` · `--run` 가드 · 실행기 (`docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh`) 의 `rerun` 이 **실행 중인 발사 잡과 동시 실행 · 옛 핀 · 다른 소프트웨어 환경 · 환경 교체 기록 · 이미 훼손된 묶음 · 비등록 폴더 단독 상태**를 모두 통과시켜 `FIRST_RUN_ALLOWED attempt=1` (`rc=0`) 및 실제 `sbatch` 제출까지 허용한다.
    2. **`R3V8A-P102` [P1 — 공식 재현 스크립트 · `CA27-13` 잔여]**: 요청서 §5 공식 재현 명령 `docs/reviews/coating_stage3b0_r3_run_20261216/v28/evidence/scripts/attack_replay.sh` 가 돌리는 `docs/reviews/coating_stage3b0_r3_run_20261216/v27/preattack_20261222/cx/a4_rerunenv_guard_accounting.py` (L27–L30) 가 `fake_arm()` 아래 `--workers 9 --arms all` 을 그대로 `ProcessPoolExecutor` 에 넘겨, Linux 기본 시작 방식이 `forkserver` 로 바뀐 Python ≥ 3.14 에서 대역 패치와 `s404` 지킴이를 잃고 **관문 시드 `s404` 7팔 포함 9팔 전체의 진짜 잠긴 MPM 코어 적분을 즉시 시작**한다 (`CA27-13` · `R3T-P111` 과 같은 부류). (설령 증거 스크립트 결함인 `R3V8A-P102` 를 P2 로 보더라도 도구 본체 `R3V8A-P101` 단독으로 **HOLD** 다.)
  - 비차단으로 새 P2 3건 (`R3V8A-P201`–`P203`) 과 P3 1건 (`R3V8A-P301`) 을 기록한다.

---

## 1. Q1 닫힘 판정

### 1-1. 지난 회차 자기 지적 (`R3V6A-*` 9건)

| 원장 ID | 판정 | 고친 자리 · 근거 |
|---|---|---|
| `R3V6A-P101` (`wrapped_cause` `MemoryError` 신뢰) | **닫힘** *(쓴 뒤 고침 범위)* | `AttemptWriter` L2116 · `record_binding` L2186 · `load_out` L5157 · `resolve_suite` L4402. 아홉 반례 스크립트 (`docs/reviews/coating_stage3b0_r3_run_20261216/v27/evidence/scripts/nine_edits.py`) 1a–1d 4/4 `RECORD_HASH_MISMATCH` → `3B0_R3_TECH_HOLD` · `--verify-out` rc 2 · 정식 묶음 rc 2 `[직접 재현]`. (도구 쓰개로 직접 훼손 작성은 요청서 §3 범위 밖) |
| `R3V6A-P102` (`exception.type` 꼴 누락 · TECH 요약 노출) | **닫힘** *(쓴 뒤 고침 범위)* | 위와 같은 쓰는 순간 해시 묶음. 아홉 반례 스크립트 8/8 `RECORD_HASH_MISMATCH` → `3B0_R3_TECH_HOLD` · `--verify-out` rc 2 · 정식 묶음 rc 2 `[직접 재현]` |
| `R3V6A-P103` (비-dict `core_result_raw` · `core is None` 상위 칸) | **닫힘** *(쓴 뒤 고침 범위)* | 위와 같은 쓰는 순간 해시 묶음. 아홉 반례 스크립트 3/3 `RECORD_HASH_MISMATCH` → `3B0_R3_TECH_HOLD` · `--verify-out` rc 2 · 정식 묶음 rc 2 `[직접 재현]` |
| `R3V6A-P104` (공백 · 줄바꿈 · `U+2028` · `U+3000` 열쇠 교체 통과) | **닫힘** *(쓴 뒤 고침 범위)* | 위와 같은 쓰는 순간 해시 묶음 + 보충 v27 §2 명시 (`CA27-05`). 아홉 반례 스크립트 6/6 `RECORD_HASH_MISMATCH` → `3B0_R3_TECH_HOLD` · `--verify-out` rc 2 · 정식 묶음 rc 2 `[직접 재현]` |
| `R3V6A-P201` (`POST_LOOP` `postloop_derived` 대조 공백) | **닫힘** *(쓴 뒤 고침 범위)* | 쓰는 순간 해시 묶음 (`test_134` 통과 · 155/155 OK `[직접 재현]`) |
| `R3V6A-P202` (`core is None` 관측기 전역 상한 공백) | **닫힘** *(쓴 뒤 고침 범위)* | 쓰는 순간 해시 묶음 (`test_134` 통과 · 155/155 OK `[직접 재현]`) |
| `R3V6A-P203` (Python ≥ 3.14 PEP 649 `__annotate__` 누락) | **닫힘** | `module_code_names` L1735–L1736. Python `3.14.10` 에서 잠긴 코어 15파일을 `compile(..., dont_inherit=True)` 로 대조해 주석 달린 파일 7개 확인 · 누락 `{}` (0건) `[직접 재현]`. *(참고: 지난 v2.6 판정문에서 6개로 센 까닭은 스크립트 상단 `from __future__ import annotations` 가 `compile()` 에 상속돼 `dont_inherit=True` 가 없었기 때문이며, `docs/reviews/coating_stage3b0_r3_run_20261216/v27/notes.md` L51 의 7개가 정확하다 `[직접 재현]`)* |
| `R3V6A-P301` (`_name_form` 예약어 · ZWNJ/ZWJ 허용) | **닫힘** | `_name_form` L1741–L1745 (`v.isascii() and v.isidentifier() and not keyword.iskeyword(v)`). Python `3.14.10` (Unicode `16.0.0`) 에서 `None` · `True` · `False` · `class` · `def` · `a\u200cb` · `a\u200db` · `a\u200bb` · `Value Error` · `123` 전부 `False`, `ValueError` · `_ok1` 만 `True` `[직접 재현]` |
| `R3V6A-P302` (실행기 `exact_state` `+` 접미사 거부) | **열림 (기록만 · wontfix 수용)** | `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` L195–L215 무변경 · `docs/reviews/coating_stage3b0_r3_run_20261216/v27/notes.md` §3 기록 확인 `[원자료 대조]`. fail-closed 이므로 서버 실제 `sacct` 출력 꼴 확인 전까지 수용 타당 `[추론]` |

### 1-2. v2.7 정직한 길 신설 2건 (`R3V27-*`) 및 독립 공격 검토 13건 (`CA27-01`–`13`)

| 원장 ID | 판정 | 고친 자리 · 근거 |
|---|---|---|
| `R3V27-P101` (영수증 뒤 끝 기록 끊김 / SIGTERM) | **닫힘** | `_on_sigterm(signal.SIG_IGN)` L5756/L5771 · `record_binding` `open_end` L2219 · `classify_attempt` L3692–L3696. `Q1_R3V27_P101_OPEN_END`: `3B0_R3_PASS` · `record_note=RUN_RECORD_ENDING_CUT_READ_FROM_THE_RECEIPT` · `--verify-out` rc 0 · 정식 묶음 rc 0 + `test_135`/`137`/`143` 통과 `[직접 재현]` |
| `R3V27-P102` (영수증 쓰기 중 메모리 · 디스크 부족) | **닫힘** | `WRITE_RESERVE_BYTES` 예약 L5738 · `_run_one_worker` L5772–L5793 (`STORAGE` · `MEMORY`) · `make_summary` L6043. `a8` 3,264 조합 거짓 해시 경보 0 + `test_136`/`138`/`143` 통과 `[직접 재현]` |
| `CA27-01` (뒤 `status` 조회로 `--run` 거절 · 미시작 제출 1회 소모) | **닫힘** | 실행기 (`docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh`) `SUBMIT_ACC` L469 · `submission_over` L473 · `record_submission` L493 · `do_start`/`do_rerun`/`do_rerun_env` · 도구 `load_accounting` `--accounting` L5142/L6028. `a3` 일치 · 운영자 무작위 걸음 25×25 어긋남 0 · `test_144`–`147` 통과 `[직접 재현]`. *(단 `a4` 재현 스크립트는 Py3.14 에서 `R3V8A-P102` 주의)* |
| `CA27-02` (시작 저장 실패 시 팔 닫힘 · 시작 못 한 팔 첫 실행 길) | **부분** | `_undo_start` L5701 · `_run_one_worker` L5736–L5748 (`a8` · `a11` · `a11b` · `a16j` · `test_149`–`150` 통과 `[직접 재현]`). **미닫힘 둘**: ① 새로 연 `first_run_refusal` 이 해시 검증을 생략해 무허가 첫 실행 구멍을 만듦 (**새 P1 `R3V8A-P101`**), ② 시작 중 `SIGKILL` 로 남은 빈 `attempt_1/` 는 `make_bundle(partial=True)` 가 누락해 서버와 회수본의 재실행 답이 반대 (**새 P2 `R3V8A-P203`**) |
| `CA27-03` (`--no-requeue` 부재) | **닫힘** | `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` L450 `#SBATCH --no-requeue` · `a6` 일치 · `test_148` 통과 `[직접 재현]` |
| `CA27-04` (256 KB 예약 탈취 예외 공시) | **닫힘** | `docs/reviews/coating_stage3b0_r3_registration_addendum_v27_20261222.md` §4 표 1행에 예외 명시 확인 `[원자료 대조]` |
| `CA27-05` (보충 §1 · §2 지키는 방법 명시) | **닫힘** | 보충 v27 §1 L14 · §2 L21 에 "꼴 검사가 아니라 쓰는 순간의 해시로 지킨다" 명시 확인 `[원자료 대조]` |
| `CA27-06` (옛 핀 `TECH_TOOL` 뒤 같은 핀 재실행 → 새 핀 통과) | **닫힘** | `_resolve_pin_block` L4062–L4065 (`TECH_TOOL_RERUN_IN_SAME_PIN` 닫음). `Q1_CA27_06_PIN_CLOSE` · `c1` · `c2` (23,100 이력 거절 실행 소실 0) · `test_151`/`128` 통과 `[직접 재현]` |
| `CA27-07` (요약 유실 · 다른 도구 판 요약으로 정식 묶음 불가) | **닫힘** | `rewrite_summary` L5205 · `_summary_of_another_tool` L5220 · `make_bundle` L5598–L5605 · 실행기 `do_summary` L894. `Q1_CA27_07_SUMMARY` · `a13` · `a14` · `test_152` 통과 `[직접 재현]` |
| `CA27-08` (실행 중 `code/` 교체 금지 운영 문장) | **닫힘** | `docs/reviews/coating_stage3b0_r3_run_20261216/v28/notes.md` §3 L44 · §11 L120 확인 (본 세션 README 반영 대기 `[원자료 대조]`) |
| `CA27-09` (`earlier_job_states` 우선 규칙 보충 명시) | **닫힘** | 보충 v27 §3 L34 · §4 표 7행 명시 확인 `[원자료 대조]`. *(단 훼손 `attempt_2` 의 전파 차단은 새 P2 `R3V8A-P201`)* |
| `CA27-10` (회계 회차 빈 파일 시작) | **닫힘** *(겹친 조회 한계 공시)* | `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` L848 `rm -f "$ACC_ROUND"` · `a9` 일치 · `test_153` 통과 `[직접 재현]`. 겹친 두 `status` 순서는 `docs/reviews/coating_stage3b0_r3_run_20261216/v28/notes.md` §5 L56 공시 한계로 수용 |
| `CA27-11` (미닫힘 시도 영수증 삭제 한계 공시) | **닫힘** | 보충 v27 §3 L35 한계 ② 명시 확인 `[원자료 대조]` |
| `CA27-12` (`record_note` · 해시 파일 공백 · 첫 실행 명령) | **닫힘** | 보충 v27 §4 표 2행 · 4행 · 6행 명시 확인 `[원자료 대조]` (첫 실행 길 구현 잔여는 `CA27-02` 와 동일) |
| `CA27-13` (관문 시드 `s404` 적분 차단) | **부분** | `run_smoke` L2026–L2027 `GATE_SEED` 거부 (`Q1_CA27_13_RUN_SMOKE_404` 엔진 미접촉 `ValueError`) · `docs/reviews/coating_stage3b0_r3_run_20261216/v27/evidence/scripts/honest_sets.py` L60–L61 제어 시드 `(101, 202)` 고정 확인 `[직접 재현]`. **미닫힘**: 요청서 §5 공식 `docs/reviews/coating_stage3b0_r3_run_20261216/v28/evidence/scripts/attack_replay.sh` (`a4`) 가 Python ≥ 3.14 `forkserver` 에서 대역 패치를 잃고 `s404` 7팔을 진짜 코어로 적분 (**새 P1 `R3V8A-P102`**) |

*(참고: Codex 몫 `R3V6C-P101`–`P108` · `P201`–`P202` · `P301` 은 이번 요청서 기준 자기 지적은 아니나, 아홉 반례 32/32 · `c1`/`c2` · `a3`/`a9` · `test_127`–`154` 통과로 핵심 수정 동작은 함께 확인했다 `[직접 재현]`.)*

---

## 2. 새 결함 (P1 · P2 · P3)

모든 새 결함의 결정론적 재현 명령 (리포 루트 · 읽기 전용 · MPM 0걸음 · `s404` 적분 0 · 2회 바이트 일치):

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 USER=tester python3 -B \
  docs/reviews/agy_coat3b0r3_tool_v28_evidence_20261222/verify_coat3b0r3_v28.py
```

### P1 (2건 — 차단)

#### `R3V8A-P101` [P1] v2.8 `first_run_refusal` · `rerun_allowed` · `--run` 가드가 쓰기 시점 해시 (`record_binding`) 를 전혀 검사하지 않아 쓴 뒤 고친 기록으로 무허가 첫 실행 · 실행 중 중복 실행 · `sbatch` 제출까지 통과시킨다
- **자리**: `scripts/coating_mpm_stage3b0_r3.py` `launch_runs` L4439–L4444 · `first_run_refusal` L4455–L4476 · `rerun_allowed` L4491–L4496 · `run_attempt_problems` L4568–L4578.
- **원인**: 대상 팔에 시도가 없을 때 (`if not atts:` L4492) `rerun_allowed` 가 `resolve_suite` 를 부르기 전에 곧바로 `first_run_refusal` 만 불러 `{"allowed": True, "next_attempt": 1}` 을 반환한다. `first_run_refusal` 은 (1) 다른 팔 시도의 `_record_faults(a)` 를 한 번도 보지 않고, (2) `_att_pin(a) not in (None, cur)` (L4471) · `_att_key(a) is not None` (L4474) 로 `None` (파손 JSON) 을 건너뛰며, (3) `launch_runs` (L4444) 가 `_att_rr(a)` 가 비어 있는 시도를 조용히 제외하고, (4) `inp` 에 등록 밖 폴더 (`UNEXPECTED_ARM_FOLDER`) 가 들어 있어도 거절하지 않는다.
- **반례 7종** (`docs/reviews/agy_coat3b0r3_tool_v28_evidence_20261222/verify_coat3b0r3_v28_output.txt` SECTION `[2]` `[직접 재현]` — 모두 `AttemptWriter` 로 기록을 쓴 뒤 **해시 파일은 그대로 두고 디스크의 기록만 수정 · 삭제**):
  1. `P101_2A_RUNNING_LAUNCH`: 발사 잡 `100` 이 **아직 실행 중** (회계 파일에 `999 COMPLETED` 만 있음). 기존 8팔의 실행 기록 (`RUN_RECORD_NAME`) 의 `job_id` 만 `"999"` 로 고침 (해시 파일 무변경 → 8건 `RECORD_HASH_MISMATCH`).
  2. `P101_2B1_CLOSED_DELETE_RR`: 실행 중 `arm0` (`job 100`) · 완료 `arm1` (`job 200`) 에서 `arm0` 의 실행 기록 파일 삭제 (`RECORD_MISSING_AFTER_WRITE`).
  3. `P101_2B2_UNCLOSED_DELETE_RR`: 미닫힘 `STARTED` 상태 `arm0` (`job 100`) 의 실행 기록 파일 삭제 (`record_binding` 은 미도달 끊김 `faults=[]` 로 보고 `launch_runs` 가 `arm0` 을 탈락시킴 — `_record_faults` 검사만 추가해서도 못 막는 사례).
  4. `P101_2C_E2E_RUNNER`: 기존 8팔이 **옛 핀 (`111…`) + 다른 소프트웨어 환경 (`Python 3.10.20`) + `env_change_reason="env_up"`** 로 실행됨. 실행 기록과 영수증 (`RECEIPT_NAME`) 만 현 핀 · 현 환경 · `env_change_reason=None` 으로 고침 (해시 파일 무변경 → 16건 `RECORD_HASH_MISMATCH`) 뒤 실행기 `rerun --arm S3B0R3_C48_MU50_DT48H_S404` 실행.
  5. `P101_2D_HASH_ABSENT`: `arm0` 의 `attempt_1` 해시 노트 파일 (`RECORD_HASHES_SUFFIX`) 삭제 (`RECORD_HASH_ABSENT` → `evaluate_r3` 는 이미 `3B0_R3_TECH_HOLD`).
  6. `P101_2E_CORRUPT_OLD_PIN`: 옛 핀 · 옛 환경의 `arm0` 첫 시도 실행 기록을 `{corrupt` 로 깨뜨림 (`_att_pin=None`, `_att_key=None` 이 되어 L4471/L4474 통과).
  7. `P101_2F_UNEXPECTED_FOLDER_ONLY`: 등록 팔 실행 0건 · 비등록 폴더 `UNREGISTERED_FAKE_ARM/attempt_1` 만 존재.
- **기대 vs 실제**:
  - **기대** (요청서 Q2 · Q3 · `docs/reviews/coating_stage3b0_r3_run_20261216/v27/notes.md` §4-1 · 도구 L3621): 훼손된 기록 · 비등록 폴더 · 실행 중 잡에서는 `--rerun-check` `rc=2` 거부, 실행기 `rerun` `rc=2` 미제출, `--run` 가드 `run_attempt_problems` 비어 있지 않음.
  - **실제 (v2.8)**: 7종 **전부 `--rerun-check` `rc=0` `FIRST_RUN_ALLOWED attempt=1`, `--run` 가드 `run_attempt_problems == []`**! 특히 `P101_2C_E2E_RUNNER` 는 실행기 `rerun` 이 **`rc=0` `SUBMITTED_RERUN`** 으로 실제 `sbatch` 를 1회 제출하고 (`sbatch_calls=1`), 제출된 잡의 `--run` 가드까지 `[]` 로 통과시킨다 (`evaluate_r3` 는 `3B0_R3_TECH_HOLD`).
- **최소 수정 방향**: `first_run_refusal` 맨 앞에서 ① `if any(k not in spec_by_id() for k in inp): return "UNEXPECTED_ARM_FOLDER"`, ② `if any(_record_faults(a) for a in runs): return "RECORD_DAMAGE_IN_SUITE"`, ③ `if any(not _att_rr(a) for a in runs): return "RUN_RECORD_MISSING_OR_UNREADABLE"` (L4471/L4474 도 `_att_pin(a) != cur` · `_att_key(a) is None or software_key(_att_key(a)) != now` 로 `None` 허용 제거) 를 모두 거부한다.

#### `R3V8A-P102` [P1] 요청서 §5 공식 재현 스크립트 `docs/reviews/coating_stage3b0_r3_run_20261216/v28/evidence/scripts/attack_replay.sh` (`a4`) 가 Python ≥ 3.14 기본 `forkserver` 에서 대역 패치를 잃고 관문 시드 `s404` 7팔을 진짜 잠긴 MPM 코어로 적분한다
- **자리**: `docs/reviews/coating_stage3b0_r3_run_20261216/v28/evidence/scripts/attack_replay.sh` L30 · `docs/reviews/coating_stage3b0_r3_run_20261216/v27/preattack_20261222/cx/a4_rerunenv_guard_accounting.py` L27–L30 · `scripts/coating_mpm_stage3b0_r3.py` L6041 (`ProcessPoolExecutor(max_workers=w)`). (같은 `fake_arm()` + `--workers > 1` 패턴이 `docs/reviews/coating_stage3b0_r3_run_20261216/v27/preattack_20261222/cx/e2e_runner.py`, `docs/reviews/coating_stage3b0_r3_run_20261216/v27/preattack_20261222/cx/t0_smoke.py`, `docs/reviews/coating_stage3b0_r3_run_20261216/v27/preattack_20261222/cx/a1_start_smalldisk.py`, `docs/reviews/coating_stage3b0_r3_run_20261216/v27/preattack_20261222/cx/a1b_start_smalldisk_hold.py`, `docs/reviews/coating_stage3b0_r3_run_20261216/v27/preattack_20261222/cx/a2_end_fulldisk.py`, `docs/reviews/coating_stage3b0_r3_run_20261216/v27/preattack_20261222/cx/a5_pool.py` 에도 존재 `[원자료 대조]`.)
- **원인**: `scripts/test_coating_mpm_stage3b0_r3.py` 의 `test_138` (L9651) 과 `_v28_job` (L10064) 은 Linux Python 3.14 의 `multiprocessing` 기본 시작 방식이 `fork` → `forkserver` 로 바뀌어 `mock.patch` 가 워커에 상속되지 않음을 알고 `--workers 1` 로 강제했다. 그러나 요청서 §5 공식 재현 명령은 `a4` 스크립트를 그대로 실행하며, `a4` 는 제출 배치의 `--workers 9 --arms all` 을 수정 없이 `drv.main` 에 넘긴다. 그 결과 `forkserver` 워커 9개가 `fake_arm` 대역 패치와 `test_63` `s404` 지킴이 없이 `coating_mpm_stage3b0_r3` 를 새로 import 하여 **관문 시드 `s404` 7팔 (`R1`–`R6` · `R9`) + `R7` · `R8` 전체의 진짜 MPM 적분 (52,660–210,635 걸음)** 을 실행한다.
- **기대 vs 실제**:
  - **기대** (`docs/reviews/coating_stage3b0_r3_run_20261216/v28/evidence/scripts/attack_replay.sh` L5 · `docs/reviews/coating_stage3b0_r3_run_20261216/v28/notes.md` §7 L82 · 1저자 12-16 Q1 · `CA27-13`): 공식 재현 스크립트는 어느 Python 판에서 돌려도 MPM 걸음 0 · `s404` 적분 0 이어야 한다.
  - **실제 (Python `3.14.10`)**: `P102_FORKSERVER_MOCK_DROP` (`start_method=forkserver`, `parent=MOCKED`, `workers=['ORIGINAL', 'ORIGINAL']`) · `P102_STATIC` (`attack_replay_runs_a4=True`, `a4_rewrites_workers=False`, `driver_uses_default_pool=True`, `test_v28_job_forces_w1=True`) 로 MPM 0걸음 재현 `[직접 재현]`. 또한 실제 공식 스크립트 실행 중 `a4` 에서 9개 `forkserver` CPU 워커가 99% CPU 로 기동된 것을 확인해 6분 시점에 강제 종료 · 미열람 삭제했다 (`a4` 출력 0 B · 완주 영수증 0건).
- **등급 까닭 (요청서 §4)**: 서버 Python 3.10.20 (`fork`) 에서의 도구 본체 결함은 아니지만, 선례 `CA27-13` · `R3T-P111` · `SELF-246` 이 모두 "시험 · 증거 스크립트의 비승인 `s404` 적분" 을 **P1** 로 다뤘고, 이번 회차 요청서 §5 공식 재현 명령을 Python 3.14 환경에서 그대로 실행하면 즉시 `s404` 적분이 시작되므로 **P1** 로 올린다. (1저자가 증거 스크립트 결함을 P2 로 분류하더라도 `R3V8A-P101` 단독으로 HOLD 다.)
- **최소 수정 방향**: `docs/reviews/coating_stage3b0_r3_run_20261216/v28/evidence/scripts/attack_replay.sh` 및 `docs/reviews/coating_stage3b0_r3_run_20261216/v27/preattack_20261222/cx/common.py` 의 `fake_arm` 에서 비-`fork` 시작 방식일 때 `--workers 1` 로 강제하거나 `fake_arm` 안에서 `concurrent.futures.ProcessPoolExecutor` 를 단일 프로세스 대역으로 패치하고, 공용 로더에 `test_63` 급 `s404` 코어 진입 차단 지킴이를 둔다.

### P2 (3건 — 비차단 · v2.9 동시 정리 권고)

1. **`R3V8A-P201` [P2] `load_out` (L5184–L5187) 이 해시 훼손된 `attempt_2` 실행 기록의 `earlier_job_states` 를 정직한 `attempt_1` 로 전파한다** (`docs/reviews/agy_coat3b0r3_tool_v28_evidence_20261222/verify_coat3b0r3_v28_output.txt` `P201_TAMPERED_EARLIER_STATES` `[직접 재현]`):
   - 반례: `attempt_1` 에서 `arm0` 이 `STARTED` + `100 COMPLETED` (`TECH_TOOL`, 환경 교체 불가 `OLD_RUN_TECH_TOOL`) 인 상태에서, `attempt_2` 실행 기록만 쓴 뒤 수정해 `earlier_job_states: {"100": "TIMEOUT"}` 을 넣음 (해시 파일 무변경 → `RECORD_HASH_MISMATCH`).
   - 기대: 훼손된 `attempt_2` 의 내용을 `attempt_1` 에 반영하지 않음 (`environment_change.eligible=False`).
   - 실제: `load_out` L5185 가 `not ent["binding"]["faults"]` 를 검사하지 않아 `evaluate_r3` 의 TECH 요약에서 `environment_change.eligible` 이 `False` → **`True`** 로 뒤집히고 `old_run.R1.class` 도 `TECH_TOOL` → **`TECH_RESOURCE`** 로 변조됨 (최종 판정은 `resolve_suite` L4402 덕에 `3B0_R3_TECH_HOLD` 유지이므로 P2).
   - 수정: L5185 를 `if not ent["binding"]["faults"] and _job_states_ok(states):` 로 1줄 수정.
2. **`R3V8A-P202` [P2] `--verify-out` (L5956) 이 깨지거나 잘린 요약 파일 (`SUMMARY_NAME`) 에서 미포착 `JSONDecodeError` 로 비정상 종료한다** (`docs/reviews/agy_coat3b0r3_tool_v28_evidence_20261222/verify_coat3b0r3_v28_output.txt` `P202_VERIFY_OUT_CORRUPT_SUMMARY` `[직접 재현]`):
   - 반례: 요약 파일에 `{truncated json` 기록 후 `--verify-out` 실행.
   - 기대 (`make_bundle` L5609–L5613 과 동일): `rc=2`, stdout 에 `{"pass": false, "errors": ["summary_unreadable:JSONDecodeError"]}`.
   - 실제: `rc=1`, stdout 빈 문자열, stderr 에 `json.decoder.JSONDecodeError` traceback (fail-closed 이고 손상 요약 기준 §4 에 따라 P2).
   - 수정: L5956 을 `try/except Exception as exc:` 로 감싸 `errs.append(f"summary_unreadable:{type(exc).__name__}")` 추가.
3. **`R3V8A-P203` [P2] `make_bundle(partial=True)` (L5578–L5585) 가 시작 중 `SIGKILL` 로 남은 빈 `attempt_1/` 폴더를 누락해 서버와 회수본의 재실행 답이 반대가 된다** (`docs/reviews/agy_coat3b0r3_tool_v28_evidence_20261222/verify_coat3b0r3_v28_output.txt` `P203_PARTIAL_EMPTY_DIR` `[직접 재현]`):
   - 반례: 8팔 정상 + `arm9/attempt_1/` 빈 디렉터리 (`docs/reviews/coating_stage3b0_r3_run_20261216/v28/notes.md` §5 L54 공시 `SIGKILL` 창) 상태에서 `make_bundle(partial=True)` 실행 후 압축 해제.
   - 기대: 회수본도 서버와 같은 사유 (`NO_RECEIPT_NO_RUN_RECORD`) 와 재실행 거부 (`rerun_allowed=False`) 를 유지.
   - 실제: 서버는 `NO_RECEIPT_NO_RUN_RECORD` · `rerun_allowed=False`, 압축을 푼 회수본은 빈 디렉터리가 빠져 `ARM_ABSENT` · **`rerun_allowed=True (next_attempt=1)`** (`CA27-02` `a11b` 의 `SIGKILL` 잔여 · 두 쪽 모두 판정은 `3B0_R3_TECH_HOLD` 이고 실제 재실행은 서버 폴더에서 돌므로 P2).
   - 수정: `make_bundle(partial=True)` 가 파일 0개인 `attempt_<n>/` 디렉터리도 `tarfile` 에 빈 디렉터리 엔트리로 보존 (또는 호스트 메타데이터에 기록하고 v2.8 노트 §5 에 공시).

### P3 (1건 — 관찰)

1. **`R3V8A-P301` [P3] `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` L624–L625 `chk_rc=$?` 가 파이프 뒤 `head -n 1` 의 종료코드 `0` 을 받아 거부 줄에 `(rc=0)` 을 출력한다** (`docs/reviews/agy_coat3b0r3_tool_v28_evidence_20261222/verify_coat3b0r3_v28_output.txt` `P301_RERUN_PIPE_RC` `[직접 재현]`): `case "$chk"` 가 `RERUN_ALLOWED*|FIRST_RUN_ALLOWED*` 만 허용하므로 fail-closed 동작 자체는 안전하나, 운영자 혼동 방지를 위해 임시 변수로 먼저 받아 종료코드를 보존하는 편이 깔끔하다.

---

## 3. 요청서 §1 질문 (Q2–Q5) 답변

### Q2 (정직한 길 및 v2.8 새 길 3종)

- **해시 묶음의 정직한 실행 호환성**: 끊김 · `SIGTERM` · `MemoryError` · 디스크 가득 · 시간 만료 · 다중 일꾼 · 재실행 · 새 핀 · 환경 교체 · 정식/부분 묶음 · 폴더 이동 평가에서 해시 묶음이 정직한 실행을 잘못 막는 사례는 발견되지 않았다 (`155/155` 가벼운 시험 · 운영자 무작위 걸음 25×25 어긋남 0 · `a8` 저장 실패 3,264 조합 거짓 해시 경보 0 · `Q1_R3V27_P101_OPEN_END` `open_end=True` 정식 묶음 `rc=0` · `Q1_CA27_07_SUMMARY` 자동 요약 재작성 `rc=0` `[직접 재현]`).
- **v2.8 이 더한 길 셋 평가**:
  1. **제출마다의 회계 사본 (`--accounting`)**: `a3` · 운영자 무작위 걸음 · `test_144`–`145` 로 정직한 재실행이 뒤 `status` 실패에 막히지 않음을 확인 `[직접 재현]`. 이중 실행 구멍 없음.
  2. **미시작 제출 재제출 (`submission_over` · `record_submission`)**: 발사 · 팔별 재실행 · 환경 교체 표지 모두 이번 회차의 회계 사본 (`SUBMIT_ACC`) 이 종료 상태를 확인하고 시도 폴더가 없을 때만 재제출 허용 (운영자 무작위 걸음 · `test_146`–`147` 확인 `[직접 재현]`).
  3. **시작 못 한 팔 첫 실행 (`first_run_refusal`)**: 정직한 실행 경로 (`a16j` · `test_150`) 는 작동하나, **해시 검증 · `run_record` 존재 검사 · 비등록 폴더 차단이 누락되어 `R3V8A-P101` [P1] 의 무허가 실행 · 실행 중 중복 실행 구멍을 만들었다** `[직접 재현]`.

### Q3 (기록을 읽는 모든 길의 해시 검증 행렬)

`AttemptWriter` 로 정직하게 쓴 뒤 해시 파일은 그대로 두고 디스크에서 기록을 고친 (또는 지운) 경우를 8개 경로 전체에서 직접 시험했다 (`docs/reviews/agy_coat3b0r3_tool_v28_evidence_20261222/verify_coat3b0r3_v28_output.txt` SECTION `[2]` · `[4]` `[직접 재현]`):

| 읽는 길 | 기존 팔 훼손 (`arm0` 1바이트 수정) | 미시작 팔 존재 시 다른 팔 훼손 (`arm9` 없음) | 판정 |
|---|---|---|---|
| `--evaluate-only` | `3B0_R3_TECH_HOLD` (`RECORD_HASH_MISMATCH`) | `3B0_R3_TECH_HOLD` | 해시 확인 OK |
| `--verify-out` | `rc=2` · `pass=False` | `rc=2` · `pass=False` *(깨진 요약 시 `P202` traceback)* | 해시 확인 OK |
| `--rerun-check` | `rc=2` · `NEXT_ACTION_CLOSED_TECH_HOLD` | **`rc=0` · `FIRST_RUN_ALLOWED attempt=1` (우회!)** | **실패 (`R3V8A-P101`)** |
| `--env-change-check` | `rc=2` · `ENV_CHANGE_REFUSED` (`OLD_RUN_TECH_TOOL`) | `rc=2` · `ENV_CHANGE_REFUSED` (`AN_ARM_HAS_NO_FIRST_ATTEMPT`) | 해시 확인 OK |
| `--rewrite-summary` | `rc=0` · 새 요약 `3B0_R3_TECH_HOLD` | `rc=0` · 새 요약 `3B0_R3_TECH_HOLD` | 해시 확인 OK |
| `--make-bundle` (정식) | `rc=2` · `STOP` (`record_damage`) | `rc=2` · `STOP` | 해시 확인 OK |
| `--make-bundle --partial` | `rc=0` · `BUNDLED_PARTIAL record_faults=1` | `rc=0` · `record_faults>0` *(단 빈 dir 누락 `P203`)* | 해시 확인 OK |
| `--run` 가드 (`run_attempt_problems`) | `rc=2` · `RERUN_NOT_ALLOWED` | **`probs == []` (우회 · 실행 허용!)** | **실패 (`R3V8A-P101`)** |

추가로 `load_out` (L5184–L5187) 은 훼손된 `attempt_2` 실행 기록의 `earlier_job_states` 를 해시 검사 없이 `attempt_1` 로 전파한다 (`R3V8A-P201`).

### Q4 (보충 v27 검증 · 등록 줄 번호 · 고칠 문장 제안)

- **§1 · §2 · §3 과 등록 L346 · L350 · L363 정합성**: 두 창 문안을 합친 §1 (L350) · §2 (L363) 와 쓰는 순간 묶음 §3 (L346 · L350) 은 등록 본문과 어긋나지 않으며, `CA27-05` · `09` · `11` 반영으로 도구 실제 동작 ("꼴 검사가 아니라 쓰는 순간의 해시로 지킴", `earlier_job_states` 우선, 미닫힘 영수증 삭제 한계 ②) 과도 일치한다 `[원자료 대조]`.
- **§4 표 8행이 인용한 등록 줄 번호 검증**: `docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md` 원문과 대조한 결과 인용된 등록 줄 10개 (`L336`, `L341`, `L342`, `L343`, `L346`, `L350`, `L351`, `L357`, `L363`, `L368`) 가 **10/10 모두 정확히 일치**한다 (`docs/reviews/agy_coat3b0r3_tool_v28_evidence_20261222/verify_coat3b0r3_v28_output.txt` SECTION `[6]` `Q4_LINES_MATCHED=10/10` `[직접 재현 · 원자료 대조]`).
- **빠진 어긋남 · 고칠 문장 제안**:
  1. 보충 v27 §4 표 6행 ("시작을 적지 못한 팔 … 조건 셋"): 실제 코드는 조건 넷 (환경 교체 기록 없음 포함) 이며, 현재 v2.8 코드에는 `R3V8A-P101` 때문에 훼손된 다른 팔 기록이 조건 셋을 무력화하는 결함이 있다. v2.9 에서 `R3V8A-P101` 을 고친 뒤 표 6행에 **"기존 기록 훼손 · 비등록 폴더 · 환경 교체 기록 없음"** 을 조건으로 함께 명시하는 편이 정확하다.
  2. `docs/reviews/coating_stage3b0_r3_run_20261216/v28/notes.md` §5 L54 ("빈 시도 폴더가 남고 전처럼 TECH-도구로 닫힌다"): `R3V8A-P203` 을 고치기 전까지는 부분 묶음에서 그 빈 폴더가 빠져 회수본이 반대 답을 낸다는 문장이 빠져 있으므로, v2.9 수정 또는 §5 한계 보완이 필요하다.
  3. `docs/reviews/coating_stage3b0_r3_run_20261216/v28/notes.md` §7 L82 · `docs/reviews/coating_stage3b0_r3_run_20261216/v28/evidence/scripts/attack_replay.sh` L5 ("MPM 걸음 0"): Python ≥ 3.14 에서는 사실과 다르므로 (`R3V8A-P102`) v2.9 수정이 필수다.

### Q5 (다음 차례 — r2 HOLD 봉인 확인 → 서버 `--check` · 사전 측정 → 1저자 발사 승인)

- 현재 상태로는 **바로 넘어가지 않고 (HOLD)**, **초소형 수정 v2.9 (시험 먼저 · 동결 17 + 등록 초안 0바이트)** 뒤 초좁은 재확인을 거치는 것이 맞다:
  1. **필수 (차단 P1 2건)**: ① `first_run_refusal` 에 `UNEXPECTED_ARM_FOLDER` · `_record_faults` · `not _att_rr(a)` 거부 및 `None` 핀/열쇠 허용 제거 (`R3V8A-P101`), ② `docs/reviews/coating_stage3b0_r3_run_20261216/v28/evidence/scripts/attack_replay.sh` 및 `docs/reviews/coating_stage3b0_r3_run_20261216/v27/preattack_20261222/cx/common.py` 의 `fake_arm` 비-`fork` 다중 워커 차단 + `s404` 코어 진입 지킴이 (`R3V8A-P102`).
  2. **동시 정리 권고 (P2 3건 · P3 1건 · 합쳐 ~15줄)**: `load_out` L5185 `not ent["binding"]["faults"]` (`R3V8A-P201`), `--verify-out` L5956 `try/except` (`R3V8A-P202`), `make_bundle(partial=True)` 빈 `attempt_<n>/` 보존 (`R3V8A-P203`), `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` L624–L625 `chk_rc` 보존 (`R3V8A-P301`).
- v2.9 초좁은 재확인 GO + 1저자의 보충 v27 §4 여덟 읽기 확인 이후 → r2 HOLD 봉인 확인 (등록 Q13) → 서버 Python `3.10.20` `--check` (`threadpoolctl` · 실제 `sacct` 출력 꼴 · 자동 재제출 설정 확인 포함) → 사전 측정 → 1저자 발사 승인 순서로 진행한다.

---

## 4. 닫지 않은 것 · 돌린 명령 요약

### 닫지 않은 것 · `[미확인]`
- 본 리뷰에서 새로 연 차단 P1 2건 (`R3V8A-P101` · `R3V8A-P102`) 및 비차단 P2 3건 (`R3V8A-P201`–`P203`) · P3 1건 (`R3V8A-P301`).
- 요청서 §0 · 보충 v27 §3 · `docs/reviews/coating_stage3b0_r3_run_20261216/v28/notes.md` §5 공시 범위 밖 / 한계: 기록과 해시를 함께 고치거나 지운 경우, 미닫힘 시도 영수증 삭제 (`CA27-11`), 256 KB 예약 탈취 (`CA27-04`), 겹친 두 `status` 놓임 순서 (`CA27-10`), `exact_state` `+` 접미사 거부 (`R3V6A-P302`).
- `[미확인]`: 무거운 `test_39` (요청자 보고: v2.7 통과 · v2.8 관측기/감싸개 0줄 변경 `[요청자 보고]`), 변이 71개 재실행 (요청자 보고: 69/71 잡힘, 대조 N10·N11 생존 `[요청자 보고]`), 서버 Python 3.10.20 · NumPy 1.26.4 실환경 실행, 실제 Slurm `sacct` 출력 꼴 및 `--no-requeue` 동작, 1저자의 보충 v27 §4 여덟 읽기 최종 확인.

### 돌린 명령 요약

| 검사 | 환경 · 실행 요약 | 결과 |
|---|---|---|
| 생성기 `--check` (`scripts/make_coating_stage3b0_r3_block.py --check`) | Python `3.14.10` · NumPy `2.5.4` · Unicode `16.0.0` | `CHECK_OK` · `md5=892a4088b845cba0ed49e81abda81a37` · pins=20 · rc 0 `[직접 재현]` |
| 동결 17 + 보충 v25 대조 (`docs/reviews/coating_stage3b0_r3_run_20261216/v28/evidence/frozen17_v28.txt` 대조) | 리뷰 핀 `bcd069816` | `18/18` sha256 일치 · 등록 초안 `e75a0ef7…` 0바이트 무변경 `[직접 재현]` |
| 운영자 무작위 걸음 (`docs/reviews/coating_stage3b0_r3_run_20261216/v28/evidence/scripts/operator_walk.py 25 25 7`) | 진짜 실행기 + 가짜 Slurm · Python `3.14.10` | `25 walks x 25 steps, seed 7 ... broken 0` · rc 0 `[직접 재현]` |
| 쓴 뒤 고친 9반례 (`docs/reviews/coating_stage3b0_r3_run_20261216/v27/evidence/scripts/nine_edits.py`) | Python `3.14.10` · NumPy `2.5.4` | `32 of 32 edited sets stopped in every path` · rc 0 `[직접 재현]` |
| 공격 반례 12건 (단일 일꾼: `a3` · `a6` · `a8` · `a9` · `a11` · `a11b` · `a13` · `a14` · `a16` · `a16j` · `c1` · `c2`) | Python `3.14.10` · `docs/reviews/coating_stage3b0_r3_run_20261216/v28/evidence/attack/` 대조 | 11/12 바이트 일치 · `docs/reviews/coating_stage3b0_r3_run_20261216/v28/evidence/attack/a14.txt` 는 호스트 메타데이터 sha256 만 호스트 차이로 상이 (`a4` 는 `R3V8A-P102` 확인 후 제외) `[직접 재현]` |
| 가벼운 시험 묶음 (`S3R3_SKIP_HEAVY=1 USER=tester python -B -m unittest scripts.test_coating_mpm_stage3b0_r3`) | Python `3.14.10` · NumPy `2.5.4` · 스레드 1 | `Ran 155 tests in 1000.689s — OK (skipped=1)` `[직접 재현]` |
| 동결 r2 회귀 (`USER=tester python -B -m unittest scripts.test_coating_mpm_stage3b_r2`) | Python `3.14.10` · NumPy `2.5.4` · 스레드 1 | `Ran 11 tests in 76.300s — OK` `[직접 재현]` |
| 독립 결정론 반례 스크립트 (`docs/reviews/agy_coat3b0r3_tool_v28_evidence_20261222/verify_coat3b0r3_v28.py`) | 2회 연속 실행 (`-B`, 스레드 1, MPM 0걸음) | `BYTE_IDENTICAL_OK` · rc 0/0 · stderr 0/0 B · 63줄 `[직접 재현]` |
