# Rint ② 부록 팔 4칸 완결 (`arm2_P1`) · 넘김 ⑰·⑱ · `gabia` `attempt_20` 착수 (2026-11-29)

- **발신**: agy 실무 (`agy/rint2-r-1126b`)
- **시각**: 2026-11-29 19:30 KST (`10:30 UTC`)
- **바탕 커밋**: `127448fc6e1e` (`20261129-0146_rint2-r-a17-a18-done-a19-arm2p1-start.md`)
- **규칙 준수**: σ 및 R_j 수치 비열람·미기재, 주소·계정·홈 경로 미기재, 봉인 코드(`29643188524f`)·등록본 무변경.

---

## 1. `gabia` 부록 팔 마지막 칸 `arm2_P1` (`PTFE 0.5 · SDCP 0`) 완주 — 4칸 전체 완결 `[실측]`

- **실행 구간**: `2026-11-29 10:32:58 KST` → `18:35:41 KST` (`8 h 02 m 43 s`, `rc=0`, `[cells] 끝 (네 칸)`).
- **세부 런**:
  - `U01_corner` (`arm [0]`): `rc=0`, `9,890.6 s` (`2.75 h`), `positive`, `cg_info=0`, 잔차 `1.0e-12`, 판 전류 불균형 `2.2e-06`, 증서 `ⓐⓑⓒⓓ ✓`, 판독 보장 오차 `e = 2.4e-06`.
  - `U02_origin` (`arm [1, 2]`): `rc=0`, `18,999.3 s` (`5.28 h`), `positive`, `cg_info=0`, 잔차 `1.1e-12`, 판 전류 불균형 `2.0e-06`, 증서 `ⓐⓑⓒⓓ ✓`, 판독 보장 오차 `e = 2.4e-06`.
- **전체 4칸 상태**: `arm1_P0`, `arm1_P1`, `arm2_P0`, `arm2_P1` 모두 `DONE` (`groups launch=2 end=2`, `NOT_COMPUTED = 0`).
- **후속**: `mid_STOP` 표지 복원 후 아래 R 넘침 점 2번째(`attempt_20`) 즉시 투입; 부록 구조 확인(`check-mono`)은 병행 수행 예정.

---

## 2. 원장 넘김 ⑰·⑱ 및 `gabia` `attempt_20` (`point:P1_c0_R_j0`) 착수 `[실측]`

1. **`gabia` `attempt_20` (`point:P1_c0_R_j0`) 착수 (`11-29 19:21 KST`)**:
   - `arm2_P1` 8시간 무사고 완주(`~5.1 GiB` 실사용 · 여유 `12,325 MiB`) 확인 뒤, 운영 래퍼(`launch_point_gabia.sh`, 봉인 트리 밖)의 VRAM 하한만 `14,000 → 10,000 MiB`로 조정(`bash -n` 검증, 가용 RAM `51,947 MiB`).
   - `POINT_IN_EXPANSION_OK=P1_c0_R_j0`, 원장 항목 추가 기준 `854e1f42d24ba2b69039cd57dd22ac584fe1b5f3` → **`START_OK 20`**, 시작 기준 `ff674053bb36ec0be358448ae2ad3811edb392e1` (`start 20 None`).
2. **원장 넘김 ⑰ (`kgy → gabia`) · ⑱ (`gabia → kgy`)** (`flock -x -w 120` 잠금 아래 묶음·park·`pull --ff-only`):

| 넘김 | 방향 | 시각 (`UTC`) | 원장 끝 (`master`) | 묶음 다이제스트 | 확인 |
|---|---|---|---|---|---|
| ⑰ | `kgy → gabia` | `20261129T101645Z` | `2cceb01e06925c6a9575b6053b65d07a80a428e0` | `60da81e2cb70c890edc6ece50b2ee1486ae860824eaf3612bf73cd928c8bc95f` | `PARKED17_OK` · `RECV17_OK` · `START_OK 20` |
| ⑱ | `gabia → kgy` | `20261129T102134Z` | `ff674053bb36ec0be358448ae2ad3811edb392e1` | `4c367796d4acdec442a90eca8ca68f9c208409dbf236c012b7aee3a29f4d589c` | `PARKED18_OK` · `kgy` 감시 `LEDGER_TAIL=start 20 None None` |

3. **병렬 진행 관측 (`11-29 19:27–19:29 KST`)**:
   - `kgy` `attempt_19` (`P0_c0_R_j0`): 경과 `09:12:45`, 완료 팔 JSON **`4/8`**, GPU `99 %` (`7,773 MiB` 사용 / `16,380 MiB` 여유), 가용 RAM `27 GiB`, 활성 원장 복귀 완료 (`11-30` 새벽 `~04:30–05:00 KST` 완료 예상).
   - `gabia` `attempt_20` (`P1_c0_R_j0`): `groups launch=1 end=0`, `0/8` 개시, 가용 RAM `43 GiB`, 원장 `parked` (`12-01` 새벽 완료 예상).

---

## 3. 현 상태 표 (다음 이어받기용)

| 항목 | 상태 (`2026-11-29 19:30 KST`) |
|---|---|
| 활성 원장 | **kgy** (`ff674053bb36ec0be358448ae2ad3811edb392e1`, 마지막 줄 `start 20`) |
| kgy | **`attempt_19` (`point:P0_c0_R_j0`) `4/8` 진행 중** (`11-30` 새벽 완료 예상) |
| gabia | **`attempt_20` (`point:P1_c0_R_j0`) `0/8` 착수** (원장 `parked`, `mid_STOP` 복원, 부록 4칸 완결) |
| 넘침 점 진행 | **`2/12` 완료** (`a17`·`a18`), **`2/12` 병렬 진행 중** (`a19`·`a20`), `8/12` 대기 (`kgy` 6점 + `gabia` 2점) |
