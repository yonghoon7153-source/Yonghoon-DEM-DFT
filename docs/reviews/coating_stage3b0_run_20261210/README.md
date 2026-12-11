# 코팅 2D MPM Stage 3B-0 (7원판 `W_ad = 0` 기준선 · 7팔 · v2.3.2) 비식별 실행 블록

> **`DEVELOPMENT_DATA_ONLY`** · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false`
> **사전등록 근거**: `docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md` (v2.3.2 · `COAT3B-IMPL3-1211` 잔여 `IM-02·03·05` 및 비차단 `I3-N01·N02` 마감 + 1저자 `IM07-Q1` 재비준 반영 · `se_se_normal_mode = "com_centerline"`)
> **상태**: 실행 블록 · 중립 18파일 코드 번들 준비 완료 — **Codex 최종 초소형 재확인 리뷰(`COAT3B-IMPL4-1211`) `3B-0 GO` 및 1저자 명시적 발사 `GO` (`--confirm-first-author-go --confirm-dft-notified`) 전 발사 금지**

## 1. 파일 및 체크섬

- 러너 스크립트: `s3b0_run.sh` (범용 비식별 — `RUN_MODE=local` [`HOST_ROLE=cpu_workstation`] 또는 `RUN_MODE=slurm` [`HOST_ROLE=cpu_cluster`, `--qos=cpu-60`, `--time=36:00:00`]; `IM-05` Slurm 명령 종료코드 + 비정수/결손/과잉열 CPU 토큰 차단 + `bundle` `PY_VENV` 필수화 및 압축 전/후 7팔 `arm_id` + `verify_stage3b0_summary_consistency` [scope 표지 `physics_result=False` · 3관문 엄격 `bool` 일치 · `evaluate_stage3b0_suite` 완결 재계산] + `bundle-partial` 분리, `IM-09` `--owner=0 --group=0 --numeric-owner`)
- 설치·점검 블록: `s3b0_block.txt` (`30,024 B` · md5 `a102367f45fb54b727fed4a92ce48788` · 18개 비식별 파일 SHA-256 핀 · 본문 `!` 0건 · 장비 별칭 0건)
- 블록 생성·검증기: `scripts/make_coating_stage3b0_block.py` (`--check` / `--make-code-tgz <path>`, 중립 tar 메타데이터 `uid=0/gid=0/root/root`)

## 2. 7팔 행렬 (단계별 올림 정수 · `V2-B02`)

| 팔 ID | `c` (`grid`) | `dt` | `seed` | 단계별 걸음 수 | 역할 |
|---|---:|---|---:|---:|---|
| `S3B0_C36_MU50_DT36H_S202` | 36 (600) | `dt_CFL(36)/2` | 202 | `69,310` | `COAT3A1-RES-P2-01` 단독 `36c DT2` |
| `S3B0_C36_MU50_DT36_S202` | 36 (600) | `dt_CFL(36)` | 202 | `34,656` | 격자 사다리 + `s202 W*=0` 기준 |
| `S3B0_C36_MU50_DT36_S101` | 36 (600) | `dt_CFL(36)` | 101 | `34,656` | `s101 W*=0` 대조 |
| `S3B0_C24_MU50_DT24H_S202` | 24 (400) | `dt_CFL(24)/2` | 202 | `46,208` | `24c dt` 사다리 (`½×`) |
| `S3B0_C24_MU50_DT36_S202` | 24 (400) | `dt_CFL(36)` | 202 | `34,656` | 격자 사다리 (`24c`) |
| `S3B0_C24_MU50_DT24_S202` | 24 (400) | `dt_CFL(24)` | 202 | `23,105` | `24c dt` 사다리 (`1×`) |
| `S3B0_C18_MU50_DT36_S202` | 18 (300) | `dt_CFL(36)` | 202 | `34,656` | 격자 사다리 (`18c`) |

## 3. 사용 순서 (대상 `cpu_cluster` 또는 `cpu_workstation` — 발사 승인 뒤)

1. 코드 번들 생성 (18파일 중립 tar · 장비 별칭 0건):
   `python3 scripts/make_coating_stage3b0_block.py --make-code-tgz stage3b0_code.tgz`
2. 대상 기계에서 `stage3b0_code.tgz` 를 `~/coating_stage3b0_run_20261210/code` 에 풀고 `s3b0_block.txt` md5 확인 뒤 점검만 실행(`check` 는 발사 안 함):
   - 워크스테이션(`local`): `PY_VENV=<venv_python> RUN_MODE=local HOST_ROLE=cpu_workstation bash ~/s3b0_block.txt`
   - 클러스터(`slurm`): `PY_VENV=<venv_python> RUN_MODE=slurm HOST_ROLE=cpu_cluster bash ~/s3b0_block.txt`
3. **`V2-B02` 2단계 건식 속도 실측 (비접촉 36c + 접촉 활성 12c/36c, 프로브 4/4 fail-closed 검증)**:
   `PY_VENV=<venv_python> RUN_MODE=<local|slurm> HOST_ROLE=<cpu_workstation|cpu_cluster> bash ~/coating_stage3b0_run_20261210/s3b0_run.sh dry-bench`
4. 1저자 발사 GO + DFT 사전 알림 확인 뒤 발사:
   `PY_VENV=<venv_python> RUN_MODE=<local|slurm> HOST_ROLE=<cpu_workstation|cpu_cluster> bash ~/coating_stage3b0_run_20261210/s3b0_run.sh start --confirm-first-author-go --confirm-dft-notified`
5. 완료 뒤 회수 번들 생성(`SHA256SUMS.txt` 자기 해시 제외 · `env_host.json` 비식별 · 중립 tar 소유자 · 10파일 및 `evaluate_stage3b0_suite` 완결·요약 정합 재검증 · `bundle_class=verified_complete`; 미완결/부분 회수 진단 시에는 별도 `bundle-partial` 로 `stage3b0_partial_receipt.tgz` 생성):
   `PY_VENV=<venv_python> RUN_MODE=<local|slurm> HOST_ROLE=<cpu_workstation|cpu_cluster> bash ~/coating_stage3b0_run_20261210/s3b0_run.sh bundle`
