# 수영 3D 가압 → 탈압 (언로딩 단면용 런) — 잡 434737 (GPU 런) · 435128 (CPU 단면) 회수 기록 (2026-12-21)

> ⚠ **옛 접촉 규칙의 숫자 (표지 2026-12-28)** — 이 폴더의 숫자는 알갱이 사이의 틈을 재지 않는 옛 접촉 규칙으로 누른 침대에서 나왔다.  그 규칙에서는 알갱이가 이웃에 닿기 전에 멈춰 가짜 틈이 남고, 답이 격자를 따라 움직인다 (작은 침대에서 확인 · `docs/data/suyoung_3d_gap_only_20261228/README.md` · 원장 `SELF-262` · `SELF-263`).  판정과 숫자는 그대로 두되 전극의 값으로 쓰지 않는다.  새 규칙의 값은 `docs/reviews/suyoung_3d_stage4_grid_20261224/registration_draft.md` 의 계산에서 낸다.

> **표지** — `DEVELOPMENT_DATA_ONLY / ULSEC_M3_8C_UNLOAD_SECTION_GRID_UNCONVERGED_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `grid_converged: false` · 끝 표지 *"통과 — 개발 자료 · 격자 미수렴 · 물리 판정 아님"*.
> **실행 근거** — 계획 `docs/reviews/suyoung_3d_unload_section_20261221/plan.md` · 실행 안내 `docs/reviews/suyoung_3d_unload_section_20261221/README.md` · 블록 `docs/reviews/suyoung_3d_unload_section_20261221/ulsec_block.txt` (md5 `618093aefcc867497d95f1595472c8ae`) · 실행기 `docs/reviews/suyoung_3d_unload_section_20261221/ulsec_run.sh` · 생성기 `scripts/make_suyoung_3d_ulsec_block.py` · 잠근 생산자 `scripts/suyoung_3d_am_benchmark.py` (고치지 않음 · 서버 코드 대조 4 파일 OK = `return_434737/out_ulsec/code_check.txt`).
> **이 폴더가 말하지 않는 것** — 물리 결과 · 격자 수렴 · 실험과의 비교.  되튐 값 (아래) 은 개발 자료이고 판정에 쓰지 않는다.

## 1. 잡

| 칸 | 값 | 근거 |
|---|---|---|
| 잡 | 434737 · `ulsec_8c` · COMPLETED · 걸린 시간 02:37:46 (한도 12:00:00) · 종료 0:0 | `return_434737/sacct_434737.txt` |
| 자원 | RTX 3090 1 장 · CPU 20 · 노드 1 | 같은 줄 |
| 팔 | `ulsec_m3_mu25_v0025_8c_s101` · 8 셀 · 시드 101 | `return_434737/out_ulsec/end_check.json` |

## 2. 끝 판정 (서버 `endcheck` · `collect`)

| 칸 | 값 |
|---|---|
| 부류 | **PASS** · end_rc 0 · 자동 재제출 없음 (`auto_resubmit: false`) |
| 영수증 상태 | `AM_3WAY_PASS` · `reached_target` true · `detached` true · `detach_stabilization_complete` true · `recontact_after_detach` false |
| 시간 · 메모리 | wall_s 9,448 · run_s 9,424.1 · ru_maxrss 5,275,628 kB |
| 걸음 | steps_load 162,260 |
| 되튐 (개발 자료) | springback_pct 10.905 |
| 영수증 sha256 | `cc95c9ea2161635197a40138e5ff63f7a1b7f033d2e31aeaf5db69732ade60df` |
| 상태 파일 | **서버에 남김** · 267,066,228 B · sha256 `546de3e90c48b55d14f7f7aff3b34e921b7e4e5a974be9c747e6e2bb67005b57` · 영수증 값과 같음 (`return_434737/state_npz_record.txt` · match=yes) |

## 3. 반입

- 받은 묶음 `ulsec_return_434737.tgz` · 39,666 B · sha256 `c5614acf3aa3dbf7825d6aa06aac6a6b8717f6a8df84c23241a0a3419046e414` (1저자 12-21 16:2x 첨부).
- 17 개 모두 보통 파일 · 절대 경로 · `..` 없음 → 새 임시 폴더에 풀고 (`python3 -I` · tarfile `filter='data'`) `SHA256SUMS` 16/16 OK (본 폴더에서 다시 대조해도 같음).
- 위생 검사 = 실행 계정 · 호스트 이름 · 홈 · 노드 이름 · 주소 0 건 (맞은 것은 sbatch 안의 bash 배열 `@` 하나).
- 상태 파일 (`.npz`) 은 묶음에 없다 (`collect_manifest.json` `state_npz_in_tarball: false`).

## 4. 다음

- 서버 단면 블록 (`--no-render` · CPU 큐) → 작은 결과 넷 (`summary.json` · `section_data.npz` · `void_fraction_z.csv` · `caption.txt`) 회수 → PC 에서 `--render-from` 으로 그림.  도구 = `scripts/suyoung_3d_unload_section.py` (`9668dfed6` · 시험 30/30) · 안내 `docs/reviews/suyoung_3d_unload_section_20261221/TOOL.md`.
- 단면 블록의 입력 관문 = 영수증 sha256 `cc95c9ea…` · 상태 파일 sha256 `546de3e9…` (`--expect-sha256`).
- ✅ 12-21 17:4x — 서버 단면 CPU 블록 반입 (cherry-pick `f6c141f5a` · `96e5584c6` · 본 트리 새 시험 10/10 · `--check` = CHECK_OK) · 실행기 `docs/reviews/suyoung_3d_unload_section_20261221/section_run.sh` md5 `240099d227810314d5456e22e518955e` · 붙일 블록 `section_block.txt` md5 `741c5596a172381b6ea6676727bbf0bb` · 코드 묶음 `section_code.tgz` (리포 밖 · 단면 도구 하나 · 81,948 B · sha256 `6ee39696b08c0eef32e50b934ee8aad85248cd4f2041b6e6983040a7aa9a34ee` · `scripts/make_suyoung_3d_ulsec_section_block.py --make-code-tgz` 로 본 트리에서 다시 만들어 같은 바이트) · 잡 = cpu · cpu-60 · CPU 2 · 8G · 1 h · 끝 판정 기준 = `docs/reviews/suyoung_3d_unload_section_20261221/SECTION_RUN.md` (런 전에 적음) · [미확인] CPU 노드에서 `gpu-venv` · 홈 저장소 · CPU 속도 · 다음 = 1저자 실행 (명령 = 채팅) → 회수 → PC 렌더.

- ✅ 12-21 18:4x — 단면 잡 435128 실행 · 회수 · 반입 = 아래 §5.

## 5. 단면 잡 435128 (CPU · 12-21) — 회수 · 반입

| 칸 | 값 | 근거 |
|---|---|---|
| 잡 | 435128 · `ulsec_sec` · COMPLETED · 01:33 (한도 01:00:00) · 종료 0:0 · cpu 2 · 노드 1 · 최대 RSS 3,185,100 K | `section_return_435128/sacct_435128.txt` |
| 끝 판정 (`endcheck` · `collect`) | **PASS** · end_rc 0 · 사유 0 · 파일 판정 PASS · 큐 없음 · 자동 재제출 없음 · 표지 = 개발 자료 · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `grid_converged: false` · 끝 표지 *"통과 — 개발 자료 · 격자 미수렴 · 물리 판정 아님"* | `section_return_435128/section_job/end_check.json` |
| 입력 관문 | 영수증 sha256 `cc95c9ea…60df` · 상태 파일 sha256 `546de3e9…5b57` (267,066,228 B) = §2 값과 같음 | `section_return_435128/ulsec_section/summary.json` `inputs` |
| 도구 관문 | PRODUCER · T7 · T8 (PASS) · STRUCT · T1 (칸 4,633,600 대조 · 칠하기 전 빠진 번호 0) · T2 모두 통과 · 그린 y 칸 = 80 (주) · 40 · 120 (SI) | 같은 파일 `gates` · `y_indices` |
| 결과 넷 | `summary.json` · `section_data.npz` (1,781,686 B · sha256 `7ffc4970…` = summary 의 `section_data_sha256`) · `void_fraction_z.csv` · `caption.txt` | `section_return_435128/ulsec_section/` |
| 값 (개발 자료 · 판정에 안 씀) | 층 높이 (µm) = 처음 18.041 · 유지 끝 10.696 · 탈압 뒤 11.862 · 되튐 10.905 % (영수증) · 칸 지도 공극률 (a) 0.5693 · (b) 0.2751 · (c) 0.3464 ↔ 영수증 0.5639 · 0.2645 · 0.3367 · 그리지 못하는 것 = 누적 소성 변형 (추적 안 함) · 응력 (F 저장 안 함) | 같은 파일 · `caption.txt` |
| 서버 쪽 판 · 시간 | python 3.10.20 · numpy 1.26.4 (그림 없음 = `--no-render`) · 총 89.5 s (관문 3.2 · T1 다시 칠하기 44.8 · T2 처음 상태 41.3) · 최대 RSS 3,289 MB | 같은 파일 `versions` · `timing_s` · `peak_rss_mb` |

- 받은 묶음 `section_return_435128.tgz` · 148,218 B · sha256 `65d435dea60a28cd67c725a6f906f40023eee09d33f883b5cc61c741643b7e8f` (1저자 12-21 18:4x 첨부) · 18 개 모두 보통 파일 · 소유자 0:0 · 이름 비움 · 절대 경로 · `..` 없음 → 새 임시 폴더에 풀고 (`python3 -I` · tarfile `filter='data'`) `SHA256SUMS` 17/17 OK (본 폴더에서 다시 대조해도 17/17).
- 위생 검사 = 실행 계정 · 호스트 이름 · 홈 · 노드 이름 · 주소 · IP 꼴 0 건 (글 파일 17 · `section_data.npz` 는 문자열 배열 0 · 바이트 안 '@' 는 숫자 배열 잡음).
- **그림 (초안)** = `section_render_draft_20261221/` — 이 컨테이너에서 `--render-from` (결과 넷의 리포 밖 사본 · rc 0 · 3 s) · 맑은 고딕 · Aptos 가 없어 **'초안' 칩** (도구 규칙 · `summary.json` `chips` · `figure_report.fonts_missing`) · 그림 넷 (`section_main.{png,svg}` · `section_si.{png,svg}`) + 다시 그릴 때 바뀐 `summary.json` · `caption.txt` (반입 원본 `section_return_435128/ulsec_section/` 은 바이트 그대로).  렌더로 확인 = 세션이 두 PNG 를 열어 봄 (위 · 오른쪽 축선 없음 · '0' · 범례 축 밖 · 두 칩 · 출처 줄).
- 마지막 그림 = 맑은 고딕 · Aptos 가 있는 PC 에서 같은 `--render-from` (결과 넷을 빈 폴더에 복사한 뒤 · 그 폴더의 `summary.json` · `caption.txt` 가 다시 써진다) → '초안' 칩이 빠진다 (TOOL.md L17–L18 · L76).
- ✅ **마지막 그림 (12-21 19:2x KST)** = `section_render_final_20261221/` — 1저자 PC (WSL · 리포 가지 `b391557fa` 의 결과 넷 + 도구를 `git show` 로 빈 폴더에 · matplotlib 3.11.2 = PNG 글 덩이 · 기본 python3 인지 집 폴더 venv 인지 [미확인]) 에서 `--render-from` → `fonts missing: none` (맑은 고딕 · Aptos 찾음) → '초안' 칩 빠짐 · 받은 묶음 `ulsec_final_render.tgz` sha256 `23956abd9db8c62740bdff46b3cb7f27b34bfcf861822bd1b12eeaf6f7b254da` (422,362 B · 보통 파일 6 · 소유자 0:0 · 이름 없음) · 파일 여섯 = `section_main.{png,svg}` · `section_si.{png,svg}` · `summary.json` · `caption.txt` (바이트 그대로) · 위생 0 건 (글 파일 넷 · PNG 글 덩이 = matplotlib 판 줄뿐) · `summary.json` 의 초안 판 대비 차이 = `chips` · `draft_mark` · 글꼴 칸 (`fonts_missing` [] · `hangul_font` 맑은 고딕) 뿐 · `section_data_sha256` 그대로 (`7ffc4970…`) · 렌더로 확인 = 세션이 두 PNG 를 열어 봄 (한글 = 맑은 고딕 · 칩 = '개발 자료 · 격자 미수렴' 하나 · 위 · 오른쪽 축선 없음 · 범례 축 밖 · 출처 줄).  개발 자료 · 판정 아님 그대로.
