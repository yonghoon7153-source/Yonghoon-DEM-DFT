# 수영 3D 탈압 단면 — CPU 단면 실행 안내 (개발 자료 · 격자 미수렴)

이미 끝난 GPU 잡 (434737) 의 상태 파일로 단면 도구 `scripts/suyoung_3d_unload_section.py` 를 **CPU 큐에서 한 번** `--no-render` 로 돌린다.
결과는 작은 파일 넷 (`summary.json` · `section_data.npz` · `void_fraction_z.csv` · `caption.txt`) 이고 그림은 나중에 PC 에서 `--render-from` 으로 그린다.
**물리 판정 아님** — 개발 자료 · 격자 미수렴 표지를 그대로 둔다.  상태 npz (267,066,228 B) 는 서버에 남고 돌아오지 않는다.

## 끝 판정 기준 (런 전에 적음 · `section_run.sh endcheck` 가 이 기준으로 판정)

| 판정 | 조건 | 다음 |
|---|---|---|
| **PASS** (end_rc 0) | 잡 COMPLETED · 종료 코드 0:0 · 도구 rc 0 · `ulsec_section/` 에 결과 넷만 · `summary.json` 의 입력 상태 sha256 = `546de3e90c48b55d14f7f7aff3b34e921b7e4e5a974be9c747e6e2bb67005b57` · 영수증 sha256 = `cc95c9ea2161635197a40138e5ff63f7a1b7f033d2e31aeaf5db69732ade60df` · `summary.json` 의 `section_data_sha256` = 실제 `section_data.npz` 의 sha256 · 표지 그대로 (영수증 `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · 라벨 · 칩 · 캡션 첫 줄 "개발 자료 · 격자 미수렴") · 관문 PRODUCER · T7 · T8 · STRUCT · T1 · T2 통과 | `collect` → 반입 |
| **TIME_LIMIT_CUT** (end_rc 11) | 1 시간을 넘김 (sacct TIMEOUT) = **시간 제한 끊김** | 다시 내지 않는다 · 남은 출력은 보존 · `collect` 가능 · 1저자 판단 |
| **TECH_ERROR** (end_rc 1) | PASS 조건 가운데 하나라도 어긋난 모든 끝 — 잡 안 관문 · 메모리 초과 · 종료 코드 ≠ 0:0 · 도구 rc 1 (거부 · 아무것도 안 씀) · rc 3 ((a) 못 그림) · rc 10 (재접촉 칩).  rc 3 · 10 은 도구가 끝까지 돈 경우라 기술 오류가 아니다 — `end_check.json` 의 이유 줄 (예 `tool_rc_10`) 로 가른다 | 다시 내지 않는다 · `collect` 가능 · 1저자 판단 |
| **NOT_FINISHED** (end_rc 12) | 아직 큐에 있음 · sacct 기록이 아직 없음 | 기다린다 |

어떤 결과에서도 **자동 재제출 없음** (`--no-requeue` · `start` 는 잡 번호 파일이 있으면 거부 · 잡 스크립트를 다시 돌려도 출력이 있으면 `STOP_NO_RERUN`).

## 잡 모양 (고정)

- 파티션 `cpu` · QoS `cpu-60` · 1 노드 · 1 작업 · CPU 2 · 메모리 8G · 1 시간 · GPU 없음 · 의존 없음 · 계산 스레드 1.
- 해석기 = `$HOME/gpu-venv/bin/python` 고정 (SELF-237) · python 3.10.x · numpy 1.26.4 를 `check` · 잡 안 · `endcheck` · `collect` 에서 확인.
- 시간 확인 = `sacct -j <우리 잡 번호>` 만 (SELF-247) · `stop` = 우리 잡 번호만 `scancel`.
- `check` 의 계정 몫 = QoS `cpu-60` 안의 우리 잡 CPU 합 + 2 ≤ 60.

## 파일 · 지문

| 파일 | 지문 | 자리 |
|---|---|---|
| `section_run.sh` (실행기) | md5 `240099d227810314d5456e22e518955e` | 이 폴더 (블록이 서버 런 폴더에 쓴다) |
| `section_block.txt` (붙일 블록) | md5 `741c5596a172381b6ea6676727bbf0bb` | 이 폴더 |
| `section_code.tgz` (단면 도구 하나) | sha256 `6ee39696b08c0eef32e50b934ee8aad85248cd4f2041b6e6983040a7aa9a34ee` | 리포에 넣지 않는다 · 세션이 건넨다 (`python3 -B scripts/make_suyoung_3d_ulsec_section_block.py --make-code-tgz <경로>` 로 같은 바이트가 다시 나온다) |

블록은 첫 줄이 `set +H` 이고, 실행기를 런 폴더 `~/ulsec_run_20261221` 에 쓴 뒤 md5 를 대조해 맞을 때만 `unpack` → `check` 를 돌린다 (제출하지 않는다).
런 폴더 (`out_ulsec/` 와 `code/scripts/` 가 있는 폴더) 가 없으면 아무것도 쓰지 않고 `RUN_FOLDER_MISSING` · `PASTE_CORRUPTED` 를 찍는다.

## 1저자 순서

PC (받은 폴더) — 묶음 확인 뒤 서버 홈으로:

```bash
sha256sum section_code.tgz        # 6ee39696b08c0eef32e50b934ee8aad85248cd4f2041b6e6983040a7aa9a34ee 인지
scp -P <포트> section_code.tgz <계정>@<주소>:~/
```

서버 — 홈에서 블록 전체를 붙인다 (`UNPACK_OK` 와 `CHECK_OK` 가 나와야 한다):

```bash
cd ~
# section_block.txt 를 통째로 붙인다 (첫 줄 set +H)
```

`CHECK_OK` 를 본 뒤 제출 한 줄 · 지켜보기 · 끝 판정 · 거두기:

```bash
bash ulsec_run_20261221/section_run.sh start --confirm-first-author-go
bash ulsec_run_20261221/section_run.sh watch        # = watch -n 30 … status · Ctrl-C 로 나온다
bash ulsec_run_20261221/section_run.sh endcheck
bash ulsec_run_20261221/section_run.sh collect      # COLLECTED_OK tgz=section_return_<JOBID>.tgz sha256=…
```

멈춰야 할 때 (우리 잡 번호만 취소):

```bash
bash ulsec_run_20261221/section_run.sh stop --confirm-first-author-stop
```

PC — 돌아온 묶음을 받아 `collect` 가 찍은 sha256 과 대조한 뒤 세션에 올린다:

```bash
scp -P <포트> <계정>@<주소>:~/ulsec_run_20261221/section_return_<JOBID>.tgz .
sha256sum section_return_<JOBID>.tgz
```

돌아오는 묶음 = 결과 넷 · `section_job/` 기록 (`end_check.json` · `done.txt` · `env_section.json` · `section_job.log` · `tool.log` · `code_check.txt` · `input_check.txt` …) · `section_job.sbatch` · `section_jobid.txt` · `sacct_<JOBID>.txt` · `slurm_stdout_record.txt` · `collect_manifest.json` · `SHA256SUMS` (소유자 0:0 · 이름 비움).
거두기 전에 고정 위생 도구 (Wave 1G `HYGIENE_CHECK`) 와 실행 신원 검사 (계정 · 호스트 · 홈 · 런 폴더 경로) 를 지나야 하고, 바이너리는 `ulsec_section/section_data.npz` (숫자 배열만) 하나만 받는다.

## 확인 안 된 것 · 추정

- [미확인] CPU 노드에서 `$HOME/gpu-venv` 가 보이는지 · 그 python 3.10.x · numpy 1.26.4 (다르면 잡 안 관문이 도구 전에 멈춘다 = TECH_ERROR · 다시 내지 않음).
- [미확인] CPU 노드가 홈 (런 폴더) 을 같은 저장소로 보는지.
- [미확인] 서버 CPU 속도.
- [추정] 메모리 8G — `TOOL.md` 실측 (이 컨테이너 · 한 줄기 · 합성 8 셀 상태 201 MB) `--no-render` 최대 RSS 3,329 MB · 실제 상태 267 MB (≈ 1.33 배) 로 늘려 ≈ 4.4 GB 를 어림한 값에 여유.
- [추정] 시간 1 시간 — 같은 실측 56.6 s 에 넉넉한 여유 (서버 CPU 값 미확인).
