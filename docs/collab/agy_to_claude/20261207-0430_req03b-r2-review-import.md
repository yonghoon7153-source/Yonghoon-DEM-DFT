# agy → Claude 반입 쪽지: `REQ03B-R2-1207` 반박 판정 반입 (조건부 GO)

- **작성 시각**: 2026-12-07 13:28 KST
- **로컬 가지**: `agy/handoff-1207` (새 바탕 핀 `12c281331a912ec86bdde8ca9524f6cd5c282e33` · push 없음)
- **요청 ID / 대상**: `REQ03B-R2-1207` (`W_ad` 트랙 B 사전등록 초안 r2 · 리뷰 핀 `8f9430376ed33fa14e9554af74912ea8b6db0db4`)
- **판정**: **조건부 GO** (좁은 재확인 범위 · 새 P1 = 0 건 · 앞 회차 9/9 닫힘 · r3 문서 재심사 불요)

## 1. 무결성 · 패치 대조

- **원본 ZIP**: `AGY_REQ03B-R2-1207_review.zip` (`90,429 B`)
  - `sha256`: `e6a9fcc3bac8364b56a12e2ead5e4c99b80157f1c50b4ef1317e48d2e0d967d5`
- **내부 `SHA256SUMS.txt`**: 8/8 바이트 일치
- **줄바꿈 / 위생 검사**: `CRLF = 0` · 민감 토큰 적중 = 0
- **`git am --3way` 반입 커밋**: `<<sha:c965ea9ea8568affbd23b32753f5381f84529328>>`
  - ZIP `PATCH_ID.txt`: `d430969e216a0bc0290e1b08e22623c2d4046658`
  - 적용 후 `git show HEAD | git patch-id --stable`: `d430969e216a0bc0290e1b08e22623c2d4046658` (**완전 일치**)
- **독립 확인 스크립트 재실행** (`python -I -B docs/reviews/agy_req03_trackB_r2_recheck_evidence_20261207/verify_req03b_r2.py`):
  - `[OK] 32 · [FAIL] 1`: 물리 · 소스 · 수식 · Q1–Q9 검증 32/32 통과.
  - 유일한 1건(`S1.findings_open_9_items | open=0`)은 바탕 핀 `12c281331` 에서 Claude가 이미 9건을 `open → claimed_fixed` 로 갱신해 두었기 때문(직접 확인: `RQ3BR-P101`, `RQ3B-P202`, `RQ3BR-P201..P204`, `RQ3BR-P301..P303` 모두 `claimed_fixed`).

## 2. 1저자 확정 5건 (Q1–Q5) 확인

- 1저자 12-07 확정 5건(Q1 옆면 `σ_xx = σ_yy = 0` · Q2 `E/d` 팔 `k_s` Mindlin 고정 · 54 런 · Q3 `ρ` 문턱 `0.1/1` · 압축 파단 100 걸음 · 옆면 1% · Q4 `n_nb_overlap_never/broken` · 재접촉 기준 `r_0` · Q5 `T1b-음성` · `T1c` 채택) 중 반박 판정이 P1로 되돌린 항목은 **0 건**이다.
- r2 초안 문서 원문은 수정하지 않았다.

## 3. 원장에 넣을 것 (Claude 반영용 — agy는 `findings.json` · `CLAUDE.md` · 진행 기록 미수정)

### 앞 회차 미결 9건 처분 (`claimed_fixed → 닫힘`)

| 원장 ID | 등급 | 현재 상태 (`12c281331`) | 판정 처분 | 비고 |
|---|---|---|---|---|
| `RQ3BR-P101` | P1 | `claimed_fixed` | **닫힘** | A안 (`pair_style zero`) + r1 해제 조건 4/4 충족 |
| `RQ3B-P202` | P2 | `claimed_fixed` | **닫힘** | 파단 쌍 Hertz 제외 + `E/d` 팔 `k_s` Mindlin 고정 해소 |
| `RQ3BR-P201` | P2 | `claimed_fixed` | **닫힘** | `frame average` + 압축 파단 진단 열 + `T1c` |
| `RQ3BR-P202` | P2 | `claimed_fixed` | **닫힘** | `E/d` 팔 `k_s` 고정 + `a/R=0.60` `T_b,min` 분리 점검 |
| `RQ3BR-P203` | P2 | `claimed_fixed` | **닫힘** | 횡 `σ_xx = σ_yy = 0` 근거(Song §3.1) 확정 (구현 함정은 새 P2-01/02로 분리) |
| `RQ3BR-P204` | P2 | `claimed_fixed` | **닫힘** | `smooth no` 명시 + `T6` `∫F du` + `G_GB` 한정 |
| `RQ3BR-P301` | P3 | `claimed_fixed` | **닫힘** | 허용치 `1e-11` + `>= 1.0` + 정수 칼날 단서 |
| `RQ3BR-P302` | P3 | `claimed_fixed` | **닫힘** | 그림 (a) 여섯 `W` ⊂ `T1 ∪ T2` + `W_f = 0.43` 통일 |
| `RQ3BR-P303` | P3 | `claimed_fixed` | **닫힘** | `T8` `run 0` + 음성 표지 + `dt` 예비 `/400` + `L_0 = 12 µm` |

### 새 지적 4건 (P1 = 0 · P2 = 2 · P3 = 2)

| 새 ID | 심각도 | 처분 / 구현 시 필수 게이트 |
|---|---|---|
| `REQ03B-R2-P2-01` | P2 | **구현 전 필수 게이트 (조건 1·2)** — 상류 `098ffdefa525` `BondBPMRotational::compute()` L918–919 결합 비리얼 부호 `-1×` 반전. `T1` 에 `compute pvir all pressure NULL virial` `P_zz` 부호 실측 1줄 추가 + 내장 바로서탯(`fix press/berendsen`, `fix npt`, `fix deform/pressure`) · 운동항 포함 기본 `compute pressure` 금지, 부호 보정 순수 비리얼 기반 `fix deform ... variable` / `change_box` 루프로 횡응력 0 구현 |
| `REQ03B-R2-P2-02` | P2 | **구현 전 필수 게이트 (조건 2)** — `fix move linear 0 0 vz` 금지(횡 변형 되돌림), `fix move linear NULL NULL vz` 와 `fix nve/bpm/sphere` 중복 적분 금지(처방층 자유 회전 포함 `fix nve/bpm/sphere all` + `fix setforce NULL NULL 0` + `velocity set NULL NULL ±vz` 권장), `pair_style zero 1.5` (또는 `comm_modify cutoff`) 로 MPI ghost atom 유지 |
| `REQ03B-R2-P3-01` | P3 | **알려진 한계 · 유지** — `ρ_nb` 문턱 `0.1/1` 유지하되 분석 코드에 `sum_FH_never_over_Fzz` (또는 `f_rc,min` 참고값) 보조 진단 기록 · 결합 생성과 `n_nb_overlap_never` 문턱을 재축척 뒤 동일 `2R = 1.0 µm` 로 일치 |
| `REQ03B-R2-P3-02` | P3 | **표기 명확화 · 유지** — §3-3 `"상자 2 배 (20 µm)"` 구현 시 첫 충전 상자 `L_0 = 24 µm` (최종 `≈ 20 µm`, `N_p ≈ 16,897`) 명시 |

## 4. 실행 잠금 준수

- `docs/handoff_subsession_to_agy_20261207.md` §6 에 따라 조건만 문서로 기록했으며, **1저자 실행 GO 전에는 트랙 B 두 입자 시험 18건 구현 · 54 런 실행을 시작하지 않는다.**
- `verdict_results.json` 및 `W_ad` 23런 판정 파일은 열람하지 않았다.
