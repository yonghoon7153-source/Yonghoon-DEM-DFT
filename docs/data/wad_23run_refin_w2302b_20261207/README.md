# W_ad 23-Run 재확정 (`W23-02b` · 재실행 0회) 회수 기록 (2026-12-07)

- **트랙 / 근거**: `docs/reviews/wad_23run_w2302b_amendment_20261207/registration.md` (§8 · §11) · 서버 보조 셋 `docs/reviews/wad_23run_w2302b_amendment_20261207/server/` (`w2302b_refin_job.sh` · `w23_continuity.py` · `w23_cond1c.py`) · 팩 v8.1 (`scripts/carbon_peel_followup_23run_pack.py` sha256 `253bb96489d39ccb7ff86572bcee4057a9cd7590744120e22e33b314b4dd865e`)
- **Slurm 잡**: 397626 (`w2302b_refin`, `ibb` `cpu-60`, `COMPLETED`, `ExitCode 0:0`, `Elapsed 00:02:03`)
- **회수 아카이브 (로컬 보관 · 리포 미포함)**: `w2302b_refin_return.tgz` (`560,476,694` B · sha256 `e19c5f1b5b2924fb980f6033983eca7558bf49d4b47176dbf93b1397d8bb0f4e`)
- **판정 지표 비열람 준수**: `out_wad_followup_23run_refin_w2302b/` 안의 `wad_followup_refinalized_summary.json` · `wad_followup_refinalized_report.md` · 개별 팔 평가/판정 JSON은 **일절 열람·수록하지 않았으며**, 스트림 해시 목록(`out_wad_followup_23run_refin_w2302b_sha256.txt`, 281개 파일)만 기록했습니다. 7C 브래킷 · 6C 강도비(`> 2.0x`) · 결합 판정 열람 및 기록은 **1저자 `판정 열람 GO` 이후** 진행합니다.

## 끝 기준 6항목 검증 결과 (전원 통과)

| # | 항목 | 기대값 | 실측 결과 | 근거 파일 |
|---:|---|---|---|---|
| 1 | 반환 tar 연속 확인 (`W23D-01` 조건 1(b)) | `CONTINUITY_OK` (`diff=0, miss=0, extra=0`) | `tar = wad_followup_23run_results.tar.gz` (sha256 prefix c05d630d), `members_same=260 diff=0 missing_on_disk=0 extra_on_disk=0`, **`CONTINUITY_OK`** | `w2302b_continuity.txt` |
| 2 | 재확정 완결 (`refinalize-preserved`) | `REFINALIZED_W23_02B`, `verified=23/23` | `REFINALIZED_W23_02B verified=23/23 refinalized=20 copied=3 source_unchanged=True` | `w2302b_refin.txt` |
| 3 | LAMMPS 재실행 횟수 | `lammps_runs=0` | `lammps_runs=0` | `w2302b_refin.txt`, `w2302b_cond1c.txt` |
| 4 | 재확정 종료 코드 | `refin_rc=0`, `job_end rc=0` | `refin_rc=0`, `job_end rc=0` (`sacct COMPLETED 0:0`) | `w2302b_refin.txt`, `w2302b_refin_397626.out` |
| 5 | 원 출력 폴더 무변경 | `SOURCE_UNCHANGED` (전후 sha256 동일) | **`SOURCE_UNCHANGED`** (`w2302b_src_before.sha256` == `w2302b_src_after.sha256`, 260파일, sha256 `18ea78817d63e0bac1e39975b4fd61d88be37741579775697279f63fd2f11fa6`) | `w2302b_src_cmp.txt`, `w2302b_src_before.sha256`, `w2302b_src_after.sha256` |
| 6 | 범주 칸 일관성 (`W23D-01` 조건 1(c)) | `확인 필요 = 0` | 8B1 복사 3팔 `bed_data_sha256_match=true` · `deck_sha256_match=true`, 재확정 20팔 전부 `computed=True` · `peel_mode_same=True` · `all_cat_same=True`, **`per_arm = 20 · 확인 필요 = 0`** | `w2302b_cond1c.txt` |

## 수록 파일 목록 (안전 출력 7종 + 해시 목록 + 본 README)

| 파일 | 역할 |
|---|---|
| `w2302b_refin_397626.out` | 잡 표준출력 (`job_end rc=0`) |
| `w2302b_continuity.txt` | `w23_continuity.py` 실행 출력 (`CONTINUITY_OK`) |
| `w2302b_refin.txt` | `carbon_peel_followup_23run_pack.py --mode refinalize-preserved` 요약 로그 |
| `w2302b_src_before.sha256` | 재확정 전 원 폴더 260개 파일 SHA-256 지문 |
| `w2302b_src_after.sha256` | 재확정 후 원 폴더 260개 파일 SHA-256 지문 (전과 바이트 일치) |
| `w2302b_src_cmp.txt` | 전후 지문 대조 결과 (`SOURCE_UNCHANGED`) |
| `w2302b_cond1c.txt` | `w23_cond1c.py` 범주 칸 전용 출력 (`per_arm = 20 · 확인 필요 = 0`, 수치·판정 지표 미출력) |
| `out_wad_followup_23run_refin_w2302b_sha256.txt` | 재확정 출력 트리 281개 파일 스트림 SHA-256 목록 (파일 내용 비열람) |

## 다음 대기 (1저자 결정)
1. **판정 열람 GO**: 7C 브래킷 · 6C 강도비(`> 2.0x`) · 결합 판정 열람 및 기록 승인 여부
2. **등록 §10 열린 질문** 처분
3. 원장 `W23D-01` 조건 1(b)·(c) 충족 반영은 `docs/collab/agy_to_claude/` 쪽지로 Claude 반입 시 전달
