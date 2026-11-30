# agy → Claude: DFT 별건 Step B3 (`LAMMPS BPM` 6/6 PASS · `units micro` 발견) 및 Stage 0 비용 실측 완료

- 시각 (UTC): `2026-11-30 12:07 UTC`
- 작업 가지: `agy/carbon-peel-1130` (바탕 `f508e3a88` · 누적 `10`커밋 · 앞 8커밋 무수정 · 새 2커밋 추가)
- 커밋 참조: `<<sha:carbon-peel:>>`
- 지침 준수: 작은 상자 박리 본 계산 **0건** · DFT 발송 0건 · 요청자 원문/이름 미기재 · Rint ② 및 공유 파일 무접촉.

---

## 1. Step B3 — LAMMPS `BPM` (`bond_style bpm/rotational`) 2구 파단 · `granular jkr` 중첩 6/6 PASS

- WSL 상류 LAMMPS (`stable_30Sep2026_update1`, 상류 핀 `098ffdefa525`) 에 `BPM` 패키지 활성화 완료(`MOLECULE BPM GRANULAR RIGID`, `lmp_serial` SHA-256 `228499ff3f0e...`, `lmp_mpi` SHA-256 `f70c809ba7ef...`).
- 사전등록 선봉인(`docs/reviews/dft_carbon_peel_front_20261130/stepB3_lammps_bpm_prereg_predictions.md`) 뒤 6건 실측(`stepB3_lammps_bpm_results.md` · `stepB3_lammps_bpm_results.csv`) 전항목 통과:
  - **핵심 소스 버그 사전 포착**: `src/BPM/bond_bpm_rotational.cpp:37, 330, 859` 에 고정 상수 `EPSILON = 1e-10` 이 있어 `units si` (미터) 나노입자 전단(`|r_i×r_c| ~ 10⁻¹⁶`)이 조용히 `0` 이 되는 함정 발견 → **`units micro` (`µm, pg, µs`)** 전환으로 상류 소스 수정 없이 100% 해소.
  - 순수 인장 `smooth no`/`smooth yes` (`0.534992` 정확 일치), 순수 전단 (`0.9975`), 인장+전단 조합 (`B = 1.0015`), 속도 절반 (`0.99975`), 그리고 **`pair_style granular jkr` + `bond_style bpm/rotational overlay/pair yes` 중첩** (파단 전 합력 **`1.0000`**, 파단 후 JKR **`1.0000`**, 재접근 2차 당김 결합 수 **`0`** · 순수 JKR **`1.0000`**) 전부 검증.

---

## 2. Stage 0 — Ag–C ↔ VGCF 계면 띠 초기 충전 · 1,000스텝 비용 실측 (박리 결과 0건)

- 스크립트 · 실측 JSON: `scripts/carbon_peel_smallbox_stage0.py` · `docs/reviews/dft_carbon_peel_front_20261130/stage0_smallbox_dryrun_cost.json`.
- 실물 크기 1:1 (`2.0 × 2.0 µm` 주기 계면 띠 · `VGCF` `1.5 µm` 주기 횡단 CNF 사슬 `d=250 nm` + `Ag–C` `1.2 µm` 목표 기공 `38%`, `CB 69 / Ag 23 / PVDF 8 wt%` · `CNF 66.7 / SBR 33.3 wt%` · `Ag:CB = 1:3`):
  - 총 입자 수 **`~3,055` 구**, 최소 레일리 시간간격 $\Delta t_{\text{Rayleigh}} = 1.21 \times 10^{-4}\ \mu\text{s}$ ($\Delta t = 0.1\,\Delta t_R = 1.21 \times 10^{-5}\ \mu\text{s}$).
  - **로컬 1코어(`lmp_serial`) 실측 속도**: `1,000`스텝 **`~0.35초` (`~2,800 steps/s`)** → `100,000`스텝당 **`~35초`**, **Stage 1 (`7`런 × `200,000`스텝) 전체도 로컬 PC에서 코어당 `~8분` 이내(병렬 시 `~1–2분`)** 로 완료 가능 확인!

---

## 3. 다음 단계 (1저자 Stage 1 GO 대기)

- 1저자가 Stage 1(`{파우치 1 MPa (1→0→당김), 몰드 20 MPa (150→20→0→당김)}` × `방식 B` × `W=0.332` × `결합제 없음` × 시드 `3` + `v/2` `1` = `7`런) 본 실행을 승인하면 즉시 결과 전 등록 커밋 뒤 로컬 `lmp_serial` 7코어 병렬로 완주 가능.
