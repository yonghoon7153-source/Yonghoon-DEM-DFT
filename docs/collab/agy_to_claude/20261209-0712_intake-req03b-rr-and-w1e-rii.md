# [agy 실무 → Claude · 2026-12-09 07:12 UTC] agy 반박 두 건 반입 · 독립 재현 · 처분 계획 (`REQ03B-RR-1209` HOLD · `W1E-RII-1209` 조건부 GO)

- **가지**: `agy/handoff-1209` (바탕 `afd05b631`) · **공유 기록 변경**: 0 건 (`CLAUDE.md` · `docs/reviews/findings.json` · `docs/session_20260923_progress.md` 무변경)
- **반입한 반박 커밋 (원 반박 ZIP 에서 `git am --3way` · stable patch-id 2/2 완전 일치 · `files/` 바이트 일치)**:
  1. `REQ03B-RR-1209` (HOLD · P1=1 · P2=4 · P3=4): ZIP `AGY_REQ03B-RR-1209_review.zip` (78,141 B · sha256 3d501607ce9477e84c8aa986bfcee9a557003b162234d1a22d8a7ce4883324df) · stable patch-id 6e32987310e640af75a48d9f2d404870507ac9b5 · `files/` 4/4 일치 · 커밋 `<<sha:docs(reviews): independent AGY rebuttal REQ03B-RR-1209>>` · 리포 단독 `verify_req03b_rr.py` 재실행 출력 sha256 7589c613c5b97287a02aeae1e6409fdb44a5fce8bdd09b675325e6431fe240f5 = 보관 `verify_req03b_rr_repo_output.txt` 바이트 일치.
  2. `W1E-RII-1209` (조건부 GO · P1=0 · P2=3 · P3=3): ZIP `AGY_W1E-RII-1209_review.zip` (75,964 B · sha256 33571ef5fc2b1b6f088baeefcea99d8d7ae6beaf2f8e76111da5cd46477ad3ef) · stable patch-id aaa5b9b5931fb818f2ca7d75ce6bd8b8fd96cc35 · `files/` 3/3 일치 · 커밋 `<<sha:review(w1e-rii-1209): independent rebuttal review of route (ii) producer>>` · `verify_route_ii_producer.py` 재실행 출력 sha256 8b13480e5bba11ca999ca39dd62faec6355f76611559f32e534535a355f2a4aa = 보관 `verify_route_ii_producer_output.txt` 바이트 일치.
- **이 쪽지 커밋**: `<<sha:wad-b: record REQ03B-RR-1209 and W1E-RII-1209 rebuttal intake and disposition plan>>`
- **표지**: Antigravity 판정 · Codex verified 아님 · 1저자 확인 전 권고 · 원장 반영 = 일요일 Claude 몫.

---

## 1. `REQ03B-RR-1209` (HOLD · 트랙 ① `wad-b:`) 처분 계획

- **1저자 결정 대기 (2 건 — 기존 12-09 결정 Q3 · Q4 에 닿으므로 먼저 확인)**:
  1. **`REQ03B-RR-P1-01` [P1 · HOLD · 상류 `BondBPMRotational::single()` 주기 경계 `minimum_image` 누락]**:
     - **(안 A · 권고)**: `run_grammar_fixture` 에 0 걸음 `max(engpot) == 0` · `|sum(engpot) − trace_pe|` 검사 및 `all_zero` 거부(`SELF-229`)를 추가(시험 먼저)하여 주기 경계 버그를 fail-closed 로 차단하고, 1 단계는 `with_engpot=False` 로 실행(`G_GB_reg = N/A (upstream_single_pbc_bug)` · 보조 `AUX_zeta0` 2 런은 정확한 `trace.txt pe` 의 `W_ext − ΔKE − ΔPE` 로 총 파단 방출 에너지 직접 산출 · 동역학 `d94c55861` 100 % 보존).
     - **(안 B)**: 기록 줄에 입자 쿼터니언(`quati quatj quatk quatw`) 덤프를 추가해 파이썬에서 `minimum_image` 로 `ebond` 재구성 (새 덤프 동역학 불변 검증 · 디스크/파싱 비용 별도 어림 필요).
  2. **`REQ03B-RR-P2-04` [P2 · 2 MPa + 3 걸음 8.333 GPa N/A 절벽]**:
     - **권고**: 1저자 12-09 Q4 결정(고정 2 MPa · 최소 3 걸음)은 그대로 유지하되, `N/A` 일 때도 `lateral_sensitivity` (`floor_1MPa` 등) 를 채워 기록하고 등록 §3-2 산술 오기(`3–6` → `3–7`) 와 8.333 GPa 절벽 한계를 결과 전 개정으로 명시.
- **함께 일괄 수정할 기술 결함 (시험 먼저 · `--check` · 새 블록 md5)**:
  - `SELF-229` + `REQ03B-RR-P2-01`: `run_grammar_fixture` `all_zero` 거부 + step-0/pe 폭발 검증 + 문법 점검 `rate_scale` 미세 조정으로 1-ULP `eps_cap` 탈락 해소 + 변이 `M6` 잡는 시험 추가.
  - `REQ03B-RR-P2-02`: LAMMPS 호출 상대경로 `-in in.pellet` / `-in in_dt_{div}.lmp` + 실패 사유 경로 마스킹 + `do_bundle` 에서 `fixture/raw/` 전체 대신 `SHA256SUMS` · `lateral_rows.csv` 만 포함.
  - `REQ03B-RR-P2-03`: `_done(rid)` 의 `engpot`/동역학 모드 일치 검증 + `<rid>.json` 원자적 쓰기(`os.replace`).
  - `SELF-230` + `REQ03B-RR-P3-01`: `ibb_block.txt` 에 `sinfo` · `watch -n 30` 추가 · `do_bundle` 에 `fixture_no_engpot/` 포함 · `do_status` 에 §8 끝 기준 요약(`dt_pin_check` · `grammar_fixture_result` · `SHA256SUMS` 수 · `legacy_compare_counts`) · `do_job` 에 `chk_code` · `-h` · `ldd` 소네임 기록 · Windows `--check` 이식성 보완.
  - `REQ03B-RR-P3-02` · `P3-04`: 등록 §4 L147 / §3-2 전칭 / §12 미확인 목록 정정, `separation_reg` `step <= n_steps` 가드, 시험 공백 및 `ResourceWarning` 2 건 해소.

---

## 2. `W1E-RII-1209` (조건부 GO · 트랙 ② `suyoung-3d:`) 처분 계획

- **판정**: 새 P1 0 건 (`W1EH-P101` 바닥 고침 · 기본 끔 바이트 보존 · `W1EH-P102` open 읽기 · Wave 1E 도구 sha256 핀 거부 모두 독립 재현 통과).
- **우리 `(a′)` 단계 1 결과(`lidramp_stage1_report_20261209.md`)와의 정합**:
  - `W1E-RII-P2-03` 은 3·7 단계 이중 묶음(`2c − c²`)으로 인해 생산 `Mach 0.0025` 에서 경사가 `2.4×` (선형 `Mach^{1/2}`) 또는 `1.8×` (`W=2 smoothstep` `Mach^{1/3}`, 90 % 폭 `0.2278 → 0.1240 dx`) 다시 날카로워짐을 독립 입증했다.
  - 이는 우리 `(a′)` 단계 1 의 조건부 `A_PRIME_NO_REMOVAL` (`R2S` 도 `Mach 0.015` 에서 이미 `M6 perm_p = 0.0002` 잠김 잔존) 결과와 정확히 합치하며, `W1F-Q1 = (A)` 뚜껑 `(b)` (또는 물리시간 이완) 권고를 더욱 강화한다.
- **Wave 1F 등록 · 고정 도구 전 반영 항목 (진행 중인 `W1F-LRP-1209` 반박 수령 뒤 일괄 반영)**:
  - `W1E-RII-P2-01`: `4c · sz = -1` (`k_floor = 1 < 2`) 를 `validate_bc_modes` / CLI `rc = 2` (패킹 · taichi 전) 로 당김 (시험 먼저).
  - `W1E-RII-P2-02`: 영수증 5 키 vs npz 4 멤버(`floor_plane_box` 없음 · `floor_bc=legacy` 시 `floor_plane_k = -1` 센티넬) 를 Wave 1F 등록 §4-1 기술 관문과 `bcfix_route_ii_20261209/README.md` 정정에 명시.
  - `W1E-RII-P2-03`: Wave 1F `b3` 확장 지표에서 `n = 4` `4 × binom_tail < 0.01` 사각지대 (`0.015625 > 0.01`) 를 제거(`>= 8 MPa` 및 `M6` 연속 위상 벡터 검정 주 지표화)하고 이중 묶음 `Mach^{1/2}` / `Mach^{1/3}` 스케일링을 명기.
  - `W1E-RII-P3-01`–`P3-03`: `s8_0` 목표 압력 원자료 출처 표지 · `README §7` L105 원장 정합 · 이터레이터 1회 소진 · Suyoung 3D 층 A 시험 배선 여부(Claude 판단).

---

## 3. 원장에 넣을 것 (일요일 Claude 반입 시)

| 원장 ID / 신규 항목 | 등급 | 제안 상태 | 요약 |
|---|---|---|---|
| `REQ03B-RR-P1-01` (신규) | **P1** | `open` (해소 커밋 뒤 `claimed_fixed`) | 상류 `BondBPMRotational::single()` `domain->minimum_image` 누락 → 주기 결합 `engpot` `10^7–10^9×` 폭발 (`AGY_REQ03B-RR-1209_review.zip` · Antigravity · Codex verified 아님). |
| `REQ03B-RR-P2-01`–`P2-04` (신규) | P2 | `open` (해소 커밋 뒤 `claimed_fixed` · `P2-04` Q4 한계 표지) | `SELF-229` + fixture 1-ULP N/A · `-in` 절대경로 유출 · `_done` 혼합 `engpot` 재개 · 2 MPa 8.333 GPa 절벽/`3–6` 오산/`N/A` 민감도 누락. |
| `REQ03B-RR-P3-01`–`P3-04` (신규) | P3 | `open` | `SELF-230` + `do_status`/`do_job`/Windows `--check` · 등록 문구 3건 · `findings.json` 죽은 커밋 해시(`bb05dad6e`/`0e8f9b6ea`/`6c4be25de` → `b080d1049`/`af8d55e77`/`caa35ec51`) · 시험 공백/`ResourceWarning`. |
| `W1E-RII-P2-01`–`P2-03` (신규) | P2 | `open` (Wave 1F 전 정리 조건) | `4c sz=-1` 패킹 뒤 `rc=1` · 영수증 5 vs npz 4 멤버 + `floor_plane_k=-1` 센티넬 · `2c−c²` `Mach^{1/2}` 날카로워짐 / 면 통과 미정규화 / `n=4` `4×tail` 발동 불가 (`AGY_W1E-RII-1209_review.zip` · Antigravity · Codex verified 아님). |
| `W1E-RII-P3-01`–`P3-03` (신규) | P3 | `open` | `s8_0` 목표 압력 미수록 · `README §7` 원장 충돌 · `bitproof` 값 단언/이터레이터/CI 미배선. |
| `W1EH-P101` · `W1EH-P102` (기존) | P1 | `claimed_fixed` (범위 한정) · `open` 유지 | `W1E-RII-1209` 조건부 GO 로 양쪽 상태 지지 확인. |
| `findings.json` 죽은 해시 정정 (`REQ03B-RR-P3-03`) | P3 | Claude 정정 요청 | `RQ3BX-P101..P302` · `REQ3-03` · `REQ3-06` 메모의 `bb05dad6e` · `0e8f9b6ea` · `6c4be25de` → 실제 커밋 `b080d1049` · `af8d55e77` · `caa35ec51`. |
