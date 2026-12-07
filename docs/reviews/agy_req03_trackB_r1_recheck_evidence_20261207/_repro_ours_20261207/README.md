# 우리 트리 재현 — agy 좁은 재확인 REQ03B-R1-1207 (12-07)

- 트리 = 작업 가지 `6be75e610` + 이 판정 반입 (git am · stable patch-id `f5a1760fa44cc6214f95addc10fd256d38274544` = ZIP 의 `PATCH_ID.txt` 와 같음 · 들어온 파일 5 = ZIP 사본과 바이트 같음 5/5).
- 리뷰 핀 `bca208ed6` ↔ 이 트리: 스크립트가 읽는 입력 다섯 (초안 · r1 확인 스크립트와 그 출력 · agy r0 스냅숏 · B3 요약) 에 차이 0 (`git diff --stat` 빈 출력).
- 돌리기 전 확인 = 표준 라이브러리만 · 파일 쓰기 · 하위 프로세스 · 네트워크 없음 (스크립트 전문 읽음).  작업 디렉터리 = 리포 밖 빈 폴더 · 리포 파일은 스크립트 자리 기준으로만 읽는다 (`python3 -I -B`).

| 무엇 | 명령 | 결과 |
|---|---|---|
| agy 확인 스크립트 | `python3 -I -B docs/reviews/agy_req03_trackB_r1_recheck_evidence_20261207/verify_req03_trackB_r1.py` | rc 0 · 81 줄 · stderr 0 · 두 번 돌려 같음 · agy 출력 (`../verify_req03_trackB_r1_output.txt`) 과 **바이트 같음 (차이 0 줄)** → `verify_req03_trackB_r1_output_ours.txt` |
| 우리 r1 확인 스크립트 (agy 판정문 §1 이 재현한 것) | `python3 -I -B docs/reviews/w_ad_req03_trackB_r1_evidence_20261207/check_req03b_r1.py` | rc 0 · `[OK] 95 · [FAIL] 0` · 149 줄 · 저장 출력 (`check_req03b_r1_output.txt` · sha256 앞 16 `ed9fc922e2ad5ae8`) 과 **바이트 같음** → `check_req03b_r1_output_ours.txt` |
| LAMMPS 발췌 ↔ 상류 원문 (새 P1 `REQ03B-R1-P1-01` 의 근거) | 상류 lammps/lammps 의 098ffdefa525 판 (리포 밖 저장소) 다섯 파일을 리포 밖에 받아 `python3 -I -B check_lammps_excerpt_vs_upstream.py ../lammps_098ffdefa525_bpm_excerpt.json <받은 폴더>` | rc 0 · 다섯 파일 줄 수 같음 · 발췌 20 조각 = 상류 원문과 **글자 같음 20/20** (`NNN: ` 줄 번호 접두를 뺀 뒤 · 접두 번호도 범위와 맞음) → `lammps_excerpt_vs_upstream_ours.txt` |

- 발췌의 `sha256` 칸: 네 파일은 줄끝을 CRLF 로 바꾼 바이트의 sha256 (agy = Windows 체크아웃 추정) · `pair_granular.cpp` 하나는 LF 그대로의 sha256 — 다섯 다 상류와 내용은 같다 (줄끝만 다름).
- 상류 `bond_bpm.cpp` 를 직접 읽어 확인한 것 (판정문 §2 의 1 · 2): 생성자가 `BPM_DUMMY_SPECIAL_*` 더미 fix 를 늘 만들고 (80–81 행), `init_style()` 은 `!ignore_special_flag && break_flag` 이고 `overlay/pair no` 이면 그 더미를 `UPDATE_SPECIAL_BONDS` fix (`BPM_UPDATE_SPECIAL_BONDS`) 로 바꾼다 (134–173 행) · `ignore_special_flag = 1` 은 `break_flag == 0 && overlay_flag == 0` 일 때뿐 (332–334 행).  파단 뒤 다음 걸음에 Hertz 가 켜진다는 나머지 사슬 (fix 의 `pre_force` · `pair_granular` 의 `special_lj`) 은 발췌 글자 대조까지만 했다 (LAMMPS 실행 0 건 · [미확인]).
- 한정: 판정문의 Hertz 수치 (`F_H` · `U_H`) 는 agy 스크립트 산술의 재현이다 — 손 검산 한 점 (a 0.25 µm · W 0.43: δ_rem 128.80 nm · F_H 389.3 µN · F_H/f_rc 11.9) 이 같다.  `canepa_bicrystal_vacuum_check.json` (공개 저장소 24 GB + 24 슬랩 진공 검사) 은 agy 스냅숏을 스크립트가 읽기만 한 것이고, 공개 저장소 원본에서 다시 뽑지는 않았다 [미확인].
