# [agy 반박 요청] REQ03B-RR-1209 — 요청문_03 트랙 B 재실행 1 단계: 결과 전 등록 · 러너 diff (`d94c55861` → 고친 판) · ibb 블록 (2026-12-09)

- 요청 ID = `REQ03B-RR-1209` · 받는 쪽 = agy 반박 창 (독립) · 반박 리뷰 · **결과 전** (재실행 런 0 · 서버 실행 0).
- 리뷰 핀 = 가지 `claude/sdcp-dem-manuscript-si-pqwtv8` (서브 세션 작업 가지) 의 커밋 — 이 요청서와 리뷰 대상이 모두 들어 있는 커밋 · SHA 는 1저자가 붙여 넣는 첫 프롬프트에 적는다 (아래 명령의 `<PIN>` = 그 SHA).  핀 뒤에 바뀐 파일은 보지 않는다.  이 요청서는 그 가지에만 있다 (본 가지 `claude/stoic-knuth-NObVQ` · 백업 가지에는 없다) — 그 핀에서 본다 (relay §2).
- **Codex 반박 창 = 지금은 보내지 않는다** (1저자 12-09 오후 *"codex는 지금 토큰이 안열려서 내가 나중에 하라고 할때 하라고"*).  1저자가 하라고 할 때만 같은 요청서를 Codex 반박 창에 보낸다 — 그때 판정문 · 증거 · 가지 · ZIP 이름은 아래 §7 의 `agy` 자리를 `codex` 로 바꾼 것 (첫 프롬프트가 정함) · 서로의 판정문은 열지 않는다 · Codex 쪽에는 원자료 ZIP AGY_REQ03B-TRACES-1208 이 없다 — 그 ZIP 이 필요한 칸 (질문 1 (가) · 9 (가)) 은 '원자료 없음 [미확인]' 으로 두고 리포의 코드 · 시험 · 기록으로 판정한다 (1저자가 같은 ZIP 을 주면 같은 범위로 쓴다).
- 편성 · 근거 = 1저자 12-09 *"다 권고대로"* = 등록 §13 Q1–Q12 권고대로 → **Q12 = GO 전에 등록 · 러너 diff 를 agy 반박 창에**.  Codex = 1저자가 하라고 할 때만 (바로 위 줄).  이 재실행은 기업 과제 요청자에게 갈 숫자의 바탕이고, 앞선 agy 판정 REQ03B-XCHK-1208 의 P1-01 을 고친 러너로 돈다.
- ⚠ **독립성 한정**: 바탕 (12-07 54 런 · 원자료 ZIP AGY_REQ03B-TRACES-1208 · 원 러너 판 `d94c55861` = agy 실무 판을 반입한 것) = agy 실무 · 앞선 교차검증 REQ03B-XCHK-1208 (P1-01 · P2-01–03 · P3-01–02) = agy 반박 창.  이번에 볼 것 (러너 고침 · 시험 · 등록 · 블록 · 반입 기록 커밋 `dcab47968`) = Claude 쪽 조수가 만들었다.  → 고친 쪽 ≠ 리뷰 쪽이지만 바탕 런과 원 지적은 같은 앱이다.  판정문 첫머리에 이 한정을 적어 달라.  원장에는 agy 표지 (Antigravity 판정 · Codex verified 아님) 로 적는다.
- HOLD = 재실행이 내놓을 보고 숫자 · 판정을 틀리게 만들 **새 P1 만** — 예: 등록 정의를 코드가 다르게 구현 · 결과를 보고 규칙을 고를 여지 · 멈춰야 할 때 안 멈춤 · 판정이 원리적으로 서지 않음.  P2 · P3 = 알려진 한계 (원장에 적고 계속).
- **열지 말 것** = 12-07 54 런의 팔별 강도 · 에너지 · 탄성 값 (σ_init · σ_peak · G 열 · E_eff · nu_eff · 요약 중앙값 · 쌍 비) · 결과 README 의 집계 줄 · W_ad 23 런 재확정 ③ 판정 지표 · Rint σ (verdict_results.json) · 다른 리뷰어의 판정문.  **등록 규칙 (문턱 · 창 · N/A) 을 판단할 때 12-07 값을 쓰지 않는다** — 결과 전 등록을 결과를 보고 고른 꼴로 만든다.  값 없이 셀 수 있는 것 (같음 / 다름 수 · 불 값 · sha256 · 칸 이름 · 줄 수) 만 쓴다.  꼭 값이 필요하면 먼저 1저자에게 묻는다.

---

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 (이 요청) | 닫지 않는 것 |
|---|---|
| 러너 기본 모드 = `d94c55861` 판과 바이트 같음 (덱 · pellet.data · 주 JSON) — 54 런 전부 (질문 1) | 실행 · 결과 · 판정 (1저자 GO 뒤 ibb) |
| 재실행 모드가 더하는 것 = 기록 줄 다섯 · `-log` 인자 · 원 출력 남김뿐 · 동역학 줄 그대로 (질문 2) | 진짜 LAMMPS 로만 보이는 것 — 문법 점검 · 결정성 쌍 · 옛 54 런 대조 (잡 안에서 처음 · 로컬 문법 점검은 선택 · 질문 2 (라)) |
| engpot 이 이 결합 꼴에서 뜻 있는 양인가 · G_GB_reg · 장부가 설 수 있는가 (질문 3) | 2 단계 동역학 고침 (vz_lin 분모 · 제어기 침대 부피) — 1 단계 결과 뒤 따로 등록 (Q11) · 켜기 옵션 코드는 기본 끔만 확인 |
| P1-01 고침 = 등록 횡 판정 (E_eff 창 잠금 · 고정 2 MPa · 침대 부피 · 앞 · 뒤 두 줄 · 최소 3 걸음 · N/A) 의 구현 = 등록 §3-1 · §3-2 · 반례 (질문 4) · 판정을 낼 수 있는 범위 (질문 5) | 요청자 문장 · 원고 숫자 · Song 대조 (1저자) |
| 등록 정의 나머지 (일 · 100 걸음 기록 · 압축 · 분리 · G_GB_reg · 장부 · 판독 넷 · 속도 열 · 높이 셋) 의 구현 = 등록 §3-3–§3-6 (질문 6 · 7) | 12-07 54 런 값 · REQ03B-XCHK-1208 의 닫힌 지적 다시 열기 (원장 `RQ3BX-P101`–`P302` 는 재실행 뒤 닫는다) |
| 운영 규칙 (dt 핀 · 문법 점검 · 같은 궤적 대조 · 결정성 · 기술 실패 · 다시 제출 · 멈춤 · 끝 기준) = 등록 §3-8 · §4–§9 (질문 8–10) | 두 입자 러너 원 출력 (등록 §0 범위 밖) |
| ibb cpu-60 블록 위험 · 묶음 (리포 반입) 의 공개 위험 (질문 11) | 기계 선택 (Q1 = ibb · 같은 바이너리 · 안 돌면 원 기계 — 1저자 결정) |
| 시험의 판별력 (질문 12) · 등록 문장 · 한정어 · 미확인 목록 (질문 13) | 원장 처분 (쓰기 = Claude) |

---

## 1. 리뷰의 전제 — 1저자 12-09 답 (등록 §13 · 모두 권고대로)

| Q | 답 |
|---|---|
| Q1 기계 | 같은 바이너리 (sha256 228499ff3f0e7efa6c12d0d0a7026bcd087cb0adb643d4549e89235969e6bb67) 를 ibb 로 옮겨 check · 안 돌면 원 기계 |
| Q2 보조 zeta 0 두 런 | 같이 · 54 와 섞지 않음 |
| Q3 문법 점검 실패 | engpot 을 빼고 한 번 다시 → 통과면 engpot 없이 진행 · G_GB_reg 만 N/A |
| Q4 작은 변형 빼기 | 고정 문턱 2 MPa · 최소 고른 걸음 3 |
| Q5 E_eff 주 높이 | H_free (H_eff · H_c2c 함께 보고) |
| Q6 위치 기록 간격 | 200 걸음 |
| Q7 옛 54 와 다르면 | 새 결과로 보고 · 옛 값은 그대로 둠 |
| Q8 `thermo 0` | 유지 |
| Q9 디스크 여유 문턱 | 60 GB |
| Q10 리포 반입 | 작은 묶음만 · 원 덤프는 ibb 보관 |
| Q11 2 단계 동역학 고침 | 1 단계 결과 뒤 따로 등록 |
| Q12 GO 전 리뷰 | 이 요청 (GO = 판정 반입 뒤 1저자) |

---

## 2. 볼 것 (핀에서)

- **등록** `docs/reviews/req03b_rerun_registration_20261209.md` — 전문.  특히 §1 (무엇을 돌리나) · §3 (산출 정의) · §4 (같은 궤적 대조) · §5 (결정성) · §6–§9 (기술 실패 · 멈춤 · 끝 · 값 여는 순서) · §12 (한계 · 미확인) · §13 (답).
- **러너 diff** = `git diff d94c55861 <PIN> -- scripts/req03_trackb_pellet_runner.py` (+987 / −11 · 고침 커밋 `b080d1049` · 끝 줄 고침 커밋 `e6de2adb3`).  매핑 `scripts/req03_trackb_bpm_mapping.py` 는 `d94c55861` 뒤 바뀌지 않았다 (`git diff --stat` 빈 출력).  핀의 러너 sha256 = d9729a1512fab4fb8b14b9b31f53e897be7cf892ba8e2a750b5b6b2a4073372b · 매핑 sha256 = 7769c6e93a41352df4f0b0b19663469293a18e7ef01500032e9597232602eff8.
  - 바뀐 옛 줄 (−11 · 모두 기본 값이면 옛 글자를 내는 갈래로 바뀜): `run_dt_energy_precheck` 넷 (머리 · 설명 · 임시 폴더 · LAMMPS 인자 · L462 이후 · keep_dir 갈래) · 런 폴더 (`_KeepDir` ↔ 임시 폴더) · `zeta_damp=0.08` → 스펙 값 · `vz_lin` 분모 (L891 이 정함) · 제어기 두 줄 → `{ctrl_block}` (L893–L899) · `dump dbon` 줄 끝 `{rec_block}` (L900 이 정함) · LAMMPS 인자 (L984).  더한 옛 자리 줄: import 둘 (contextlib · io) · 스펙 키 확인 · rerun 모드 진행 줄 · `_registered_post` 호출.
  - 새 부분: `REG_DEFS` (L544) · `group_trace_rows` (L605) · `eeff_window_registered` (L633) · `registered_lateral_qc` (L654) · `registered_work` (L715) · `iter_local_dump` (L732) · `iter_pos_dump` (L756) · `_nearest_frame` (L784) · `_registered_post` (L1288 · 판독 L1440 부근) · `build_aux_specs` (L1491) · `extract_geometry_from_zip` (L1556) · `load_dt_pin` (L1599) · `determinism_check` (L1624) · `compare_legacy_csv` (L1642) · `_fixture_geometry` (L1682) · `run_grammar_fixture` (L1710) · `_rerun_checks` (L1751) · `_main_rerun` (L1791) · CLI (L1965 부근).
- **시험**: 러너 `scripts/test_req03b_rerun_runner.py` (32 · 가짜 LAMMPS · 시험 먼저 커밋 `af8d55e77` · `caa35ec51` = 고치기 전 32 중 29 실패) · 블록 `scripts/test_req03b_rerun_ibb_block.py` (9 · 가짜 HOME · 가짜 squeue / sbatch / sacct) · 옛 트랙 B `scripts/test_req03_trackb.py` (6).
- **ibb 블록** `docs/reviews/req03b_rerun_20261209/ibb_block.txt` (2,309 줄 · 171,547 B · sha256 dc8cb72921fe98f2dc9b75318076974d1257183d9921769aaca64a2d0850edda) · 생성기 `scripts/make_req03b_rerun_ibb_block.py` (`--check` = 커밋된 블록이 소스와 다르거나 lint 가 깨지면 rc 1).
- **앞선 판정 · 계획**: agy 판정 `docs/reviews/agy_review_req03b_xchk_20261208.md` (P1-01 반례 · P2 · P3) · 수정 계획 `docs/reviews/req03b_xchk_fix_plan_20261208.md` §2 (지적별 처분 표) · §2-1 (가) (LEFM ↔ W×2 같은 입력) · §4 (Q1–Q11) · 등록 r2 `docs/reviews/w_ad_req03_trackB_prereg_draft_20261206.md` §3-1 · §3-4 · §3-5 · 덧붙임 `docs/reviews/w_ad_req03_trackB_amendment_posthoc_20261208.md` §4-5.  agy 증거 스크립트 `docs/reviews/agy_req03b_xchk_evidence_20261208/verify_req03b_xchk.py` 는 러너 줄 번호를 커밋 `3b19eb197` 에 묶는다 — 고친 러너가 아니라 그 핀에서 돌린다.
- **고정값** (리포 파일에서 계산 = 등록 §1 과 같음): dt 핀 `docs/data/req03_trackb_pellet_20261207/dt_energy_precheck.json` sha256 0cac32cce1d34dbd47643ad6615f20ae03d74a2529372ea939085acaa8bff221 · 12-07 CSV `docs/data/req03_trackb_pellet_20261207/req03_trackB_pellet.csv` sha256 00ab25854b859acd03fe20667df0b185f9cd28028fbdf8643d2f58c359c93e1e (67 칸 · 54 행) · 원자료 ZIP AGY_REQ03B-TRACES-1208 sha256 0d66f1cc509561d263e165d12f8be0ebbbb78b8a6aa7c0d263d9f218c9a065d7 (리포 밖 · 네 쪽에 있음) · LAMMPS 바이너리 sha256 228499ff3f0e7efa6c12d0d0a7026bcd087cb0adb643d4549e89235969e6bb67 (리포 밖).
- **리포 밖 (네 쪽)**: 원자료 ZIP 에서 쓸 것 = 기하 캐시 넷 (질문 1 의 54 덱 대조) · 12-07 런별 주 JSON (질문 9 (가) 의 **수만 세는** 도구 자기 시험 — 값 출력 0).  다른 파일은 열지 않는다.

---

## 3. 우리 쪽 시험 (이 핀 · 12-09 서브 세션이 직접 다시 돌림)

| 시험 | 결과 | 시간 | 환경 |
|---|---|---|---|
| `python3 scripts/test_req03b_rerun_runner.py --selftest` | 32/32 OK | 26.1 s | Python 3.11.18 · numpy 2.4.6 · 가짜 LAMMPS (`git show d94c55861` 로 옛 러너를 불러 기본 모드 4 꼴 대조) |
| `python3 scripts/test_req03b_rerun_ibb_block.py --selftest` | 9/9 OK | 6.8 s | 가짜 HOME · squeue · sbatch · sacct · LAMMPS |
| `python3 scripts/test_req03_trackb.py` | 6/6 OK | 0.04 s | — |
| `python3 scripts/make_req03b_rerun_ibb_block.py --check` | `OK block in sync` | — | — |
| dt 핀 꼴 (불 값만 · 값 출력 0) | K_n 규약 둘 (flat_punch · bpm_E_over_d) 모두 chosen = 통과 시도 (`pass` 참 · `dt_basis` 에 fallback 없음) · 시도 3 개씩 | — | 이 요청서를 쓰며 처음 셈 — §3-8 통과 조건 (요동 ≤ 10⁻³) 을 원리적으로 못 넘는 핀이 아님 |

- 러너 시험 32 의 묶음 (클래스별 세어 봄): A 옛 판 회귀 3 · B 등록 정의 16 (횡 판정 7 · 나머지 9) · 동역학 옵션 3 · C 도우미 5 · 구동 끝-끝 5.  ResourceWarning 두 줄 (시험 안 열린 파일) 은 실패가 아니다.

## 4. 아직 확인 못 한 것 (한정)

- **진짜 LAMMPS 0** — 문법 점검 런 (`compute bond/local … dist engpot` · `dump_modify … format float %.15g` · trace 의 같은 걸음 두 줄 · 제하 블록) · 결정성 쌍 · 옛 54 런 대조는 ibb 잡 안에서 처음 돈다.  시험은 가짜 LAMMPS (덱을 읽어 꾸민 출력) 로만 돌았다.
- ibb 에서 바이너리가 도는지 (공유 라이브러리) = check 의 `-h` 가 처음 본다 [미확인].
- 12-07 런의 python · numpy 판 · 기계 = [미확인] (등록 §12) · ibb 쪽 기대 = python 3.10.x · numpy 1.26.4 (블록 `chk_venv`).
- 시간 · 디스크 어림 = [추정 · 실측 전] (등록 §10).

---

## 5. 질문

1. **기본 모드 = `d94c55861` 바이트 같음 — 54 런 전부.**  우리 시험 `test_default_mode_equals_d94c55861` 은 작은 격자 (4 × 4 × 4) · 가짜 LAMMPS · 4 꼴 (C-mean · A1 · 제하 0.004 · 속도 0.5) 만 본다.
   - (가) 실 기하 넷 (ZIP 의 기하 캐시) 으로 54 스펙 전부의 `in.pellet` · `pellet.data` 를 옛 러너 (`git show d94c55861:scripts/req03_trackb_pellet_runner.py`) 와 고친 러너 (기본 모드 · 스펙에 `rerun` · 동역학 키 없음) 로 만들어 바이트 대조.  LAMMPS 없이 — 덱 · 데이터를 복사하고 끝나는 가짜 바이너리 (우리 시험의 FakeEnv 꼴) 면 된다.  SENS_unload_Cmean 은 AUTO 대신 같은 고정 값을 두 러너에 준다.  기대 = 54/54 같음.
   - (나) 덱을 가르는 갈래가 다 들어갔는가: E 27.4 (dt 배율) · K_n `bpm_E_over_d` (dt 핀 둘째) · L0 24 · LEFM · KnEd · rs 0.5 / 2 · W 배율 · 속도 절반 · 제하.
   - (다) 바뀐 옛 줄 (§2 의 −11) 이 기본 값에서 글자 그대로인가 — `{H_eff:.8f}` ↔ `{vz_lin_den:.8f}` · 제어기 두 줄 ↔ `ctrl_block` (`box`) · `zeta_damp` 기본 0.08 · `-log none` · 임시 폴더.  기본 CLI (재실행 인자 없음) 의 동작 · 출력이 옛 판과 같은가 (새 거부 줄 = 재실행 인자를 `--rerun-record` 없이 주면 멈춤).

2. **재실행 모드 = 동역학 그대로 + 기록만.**
   - (가) 재실행 모드 덱 = 기본 덱 + 기록 다섯 줄 (등록 §1 · `dump dbon` 바로 뒤 · `thermo 0` 앞) 뿐인가 (54 전부 · 줄 순서) · LAMMPS 인자는 `-log none` ↔ `-log log.lammps` 하나만 다른가.
   - (나) 기록 줄이 동역학을 바꾸지 않는다는 [추정] (등록 §4 끝 줄) — 이 바이너리 판의 LAMMPS 소스로: `compute bond/local … dist engpot` 이 `bond_style bpm/rotational` 의 `single()` 을 부를 때 결합 상태 (기준 길이 · 기준 방향 · 히스토리 · 파단 표지) 를 쓰는가 · dump local / custom 이 이웃 목록 재구성 · 통신 · 원자 순서를 바꾸는가 (`dump_modify sort id` 는 출력만 정렬하는가).
   - (다) 등록 §4 끝 줄은 *"이 대조와 §5 결정성 쌍이 확인한다"* 라 적는다.  결정성 쌍은 두 런 모두 기록 줄이 있어 기록 줄의 영향을 가르지 못한다 [추론] — 기록 줄 무영향을 실제로 보는 것은 §4 (옛 54 ↔ 새 54) 뿐인가 · 그 문장을 고쳐야 하는가.
   - (라) (선택) 네 로컬에 같은 바이너리 (sha256 위) 가 있으면 문법 점검 런 (`run_grammar_fixture` · 245 구 격자 · 800 걸음 · 몇 초) 을 기록 줄 있이 · 없이 돌려 trace · pos.dump · bond.dump 가 바이트 같은지, engpot 열 · trace 두 줄 · 제하 블록이 실제로 어떻게 나오는지 본다 (작은 격자 한정의 직접 증거).  54 런 · 보조 런 · 결정성 쌍은 돌리지 않는다 (등록 실행 = 1저자 GO 뒤 ibb).  PC 에서 실행 블록이 돌고 있으면 그 뒤에.  돌렸으면 바이너리 sha256 · 판 · 환경을 판정문에 적는다.  바이너리가 없으면 [미확인].

3. **engpot 의 뜻 (bpm/rotational) — G_GB_reg · 장부가 설 수 있는가.**
   - (가) [추정 · 기억 · 대조 필요] LAMMPS 문서의 bpm 결합 절은 `single()` 이 결합 에너지로 0 을 돌려준다고 적는다 (에너지가 보존되지 않는 소산 결합이라서).  그렇다면 `engpot` 열은 모두 0 → `engpot_status = all_zero` → G_GB_reg = N/A 가 54 런 전부에서 정해진다 (등록 §3-4 의 G_GB_reg · 장부가 원리적으로 서지 않음).  이 바이너리 판의 소스 · 문서로 확인해 달라.
   - (나) 그 경우 등록 §3-4 *"문법 점검 런이 열 존재 · 유한 · 0 아님을 먼저 본다"* · §6 *"(문법 점검 실패 → engpot 없이) `engpot_recorded` 거짓"* 과 러너 `run_grammar_fixture` (L1732 · 실패 = `missing` · `nonfinite` 만 · `all_zero` 는 통과) 가 어긋난다 → 54 런이 0 만 든 열을 달고 돌고, 끝 표지 `engpot_recorded` 는 참 · 런마다 사유 `engpot_all_zero`.  끝 (G_GB_reg = N/A) 은 Q3 답과 같지만 경로 · 표지가 다르다.  어느 쪽을 고쳐야 하는가 (등록 문장 · 러너) · 등급.
   - (다) 장부의 ΔPE = trace 의 pe 열 (`compute pe`) 에 결합 에너지가 들어가는가.  [추론] 12-07 dt 점검이 K_n 규약 둘 다 통과 시도 (etot = ke + erotate + pe · 요동 ≤ 10⁻³) 에서 핀됐다 (§3 · 불 값만) — `compute pe` 가 결합 에너지를 센다는 단서일 수 있다 (bpm 결합의 `compute()` 쪽 에너지 집계 ↔ `single()` 이 다를 수 있다).  소스로.
   - (라) engpot 이 0 이 아니라면: 그것이 결합에 저장된 탄성 에너지 (법선 · 전단 · 굽힘 · 비틀림 몫 전부) 인가 · G_GB_reg = Σ 앞 기록 engpot / A_proj 를 무슨 이름 · 한정으로 보고해야 하는가 (100 걸음 앞 값 · 감쇠 · 등록 §3-4 [추정]).

4. **P1-01 고침 — 등록 횡 판정 구현** (`eeff_window_registered` L633 · `registered_lateral_qc` L654).
   - (가) 앞선 반례 (P1-01: 실행 창 하한이 런마다 오른쪽으로 밀려 E_eff 창 앞쪽을 버림) 가 닫히는가 — 네 반례로 (시험 `test_window_locked_to_eeff_window_agy_counterexample` 만 믿지 말고).
   - (나) 창 = 0 번 줄 → min(첫 파단 − 1, ε ≤ 3 × 10⁻⁴ 마지막 줄) · 4 점 미만 N/A (클램프 없음) · `eps[end] > 1e-8` · `bisect_right` 경계 (ε 이 정확히 3 × 10⁻⁴ 인 줄) 가 등록 §3-1 과 같은가 · 실행 정의 창 (옛 L743) 과 '같은 줄' 인가.
   - (다) 고른 줄 = 창 걸음의 trace 줄 전부 (pre · post · single · 한 걸음 셋 이상이면 mid 도) ∧ σ_zz ≥ 2 MPa · 비 = max(|σ_xx,bed|, |σ_yy,bed|) / |σ_zz| · 최소 3 걸음 · 비 유한 아님 → N/A · 최대 동률 = 파일 순서 첫 줄 · σ_zz = 0 → inf → N/A — 등록 §3-2 표와 같은가.  등록은 pre · post · single 만 이름 짓는다 (mid 가 판정에 들어가는 것이 뜻대로인가).
   - (라) 침대 부피 분모: σ_xx,bed = c_pvir[1] × (Lz_bed + 6) / H_bed(t) · H_bed(t) = Lz_bed + 윗판 변위 · `dz_fn` (L1301 · 하중 `step·dt·vz` · 제하 `(2n − step)·dt·vz`) 이 덱 (아핀 시작 · `velocity gtop` · 제하 블록) 과 맞는가 · 상자 z 높이 = Lz_bed + 6 (zlo −2 · zhi Lz_bed + 4) 이 덱과 같은가 · c_pvir[1] 이 상자 부피로 나눈 값인가 (`compute pressure … virial` 정의).
   - (마) "같은 파단 전 궤적 → 같은 판정" 의 범위: 시험 `test_same_trajectory_same_verdict` 은 두 첫 파단이 모두 창 끝 뒤다 (속도 1 런의 cap = tick 11 [우리 산술 · tick = 20 걸음 = ε 2.6667 × 10⁻⁵]).  첫 파단이 cap 앞인 런은 창이 짧아져 같은 궤적이라도 판정이 갈릴 수 있다 — 등록 §3-2 의 *"첫 파단이 창 뒤인 런은 모두 같은 줄을 본다"* 가 그 범위를 정확히 말하는가 · 부류 (파단 전 동역학 8 부류) 안 판정 일관을 보고할 때 한정이 필요한가.

5. **등록 횡 판정이 판정을 낼 수 있는 범위 — N/A 위험** [우리 산술 · 선형 σ_zz = E · ε 가정 · 12-07 값 안 씀].
   - (가) 속도 1 런: cap = tick 11 → 고른 걸음 ≥ 3 이려면 σ_zz(tick 9) ≥ 2 MPa → E_eff (H_eff 게이지) ≳ 2 / (9 × 2.6667 × 10⁻⁵) ≈ 8.3 GPa.  속도 절반 런: cap = tick 22 → σ_zz(tick 20) ≥ 2 MPa → ≳ 7.5 GPa.  그 아래 부류는 모두 N/A (통과 아님) 가 된다 — 첫 파단이 창 안이면 더 좁다.
   - (나) 등록 §3-2 의 결과 전 어림은 등록 r2 §3-5 의 아핀 Voigt **상한** (9.31–15.52 GPa) 에서 셌다.  상한이라 실제 E_eff 는 그 아래일 수 있고, K_n `bpm_E_over_d` 팔은 r2 §3-3 에서 더 낮게 적혀 있다 (같은 아핀 Voigt · E/d + Mindlin k_s 고정 = 8.79–14.64 GPa).  결과 전 등록으로서 이 N/A 위험이 P1-01 고침의 목적 (Song 대조 적격 판정) 을 무너뜨릴 수 있는가.  그렇다면 결과를 보지 않고 정할 수 있는 대안 (예: 고정 ε 문턱 · 창 끝 σ_zz 의 비율 문턱 — 수정 계획 Q4 (나) · (라)) 을 권하는가, 지금 규칙 (Q4 답) 을 그대로 두고 N/A 를 보고하는 것이 맞는가.  ⚠ 12-07 E_eff 값으로 답하지 말 것 (결과를 보고 규칙을 고르는 꼴).
   - (다) [우리 산술] 등록 §3-2 의 *"고른 걸음 3–6"* — E 15.52 GPa 에서 σ_zz(tick 5) = 15.52 × 10³ MPa × 5 × 2.6667 × 10⁻⁵ ≈ 2.07 MPa ≥ 2 → tick 5–11 = 7 걸음.  "3–7" 이 맞는가 (작은 산술 · 판정 영향 없음).

6. **일 · 100 걸음 결합 기록 · 압축 파단 · 분리 · G_GB_reg · 장부** (`registered_work` L715 · `_registered_post` L1288).
   - (가) `registered_work` = 파일 순서로 이은 줄 쌍의 사다리꼴.  같은 걸음 pre → post 쌍은 dz 0 이라 W_z 몫 0 · 다음 걸음 post(k−1) → pre(k) 쌍은 lx · ly 가 같아 W_lat 몫 0 [코드 읽기] — 등록 §3-3 의 뜻과 같은가 · trace 의 lx · ly 가 같은 상자에서 글자로 같은가 (print 꼴).  W_lat 의 부피 = 상자 부피 · 횡 판정 분모 = 침대 부피 — 일과 판정에서 부피를 다르게 쓰는 것이 맞는가.
   - (나) 파단 = 앞 기록에 있고 이번 기록에 없는 결합.  bpm/rotational 에서 끊긴 결합이 `compute bond/local` 출력에서 빠지는가 (아니면 type 0 · 음수로 남아 계속 나오는가 · 이 판 소스) · `reappearing_bonds` 기대 0.
   - (다) 압축 = 앞 기록 dist < r0 (`init_bonds_map` 의 r0 = 매핑 기준 길이) — 같은 양인가.  옛 400 걸음 dump (`c_bl` · `dump_modify format` 없음 → 기본 float 꼴 · [미확인 · LAMMPS 기본 `%g` 6 자리로 앎]) ↔ 새 100 걸음 (`%.15g`) 은 간격과 함께 dist 정밀도도 다르다 — 등록 · 보고가 실행 정의 ↔ 등록 정의 차이를 '간격 차' 로만 읽지 않게 적어야 하는가.
   - (라) 분리 = 정점 뒤 첫 100 걸음 기록에서 위 ↔ 아래 결합 경로 0 ∧ σ_zz(그 걸음 pre 줄) < 1 % σ_peak.  `step in sig_pre` 는 100 걸음 기록 걸음이 trace 걸음 (20 걸음) 위에 있음에 기댄다 (러너가 기록 간격 % 20 ≠ 0 을 막음) · 제하 런에서 분리 N/A 가 맞는가.
   - (마) E_gb = Σ (분리까지 끊긴 결합의 앞 기록 engpot) · 장부 = 분리 걸음 첫 줄 (pre) 의 W_ext − E_gb − ΔKE − ΔPE · 0 점 = trace 첫 줄 — 등록 §3-4 와 같은가 · 질문 3 결과에 따라 무의미해지는가.

7. **판독 넷 · 속도 열 · 높이 셋** (`_nearest_frame` L784 · 판독 L1440 부근 · 등록 §3-1 · §3-5 · §3-6).
   - (가) 목표 걸음 → 가장 가까운 200 걸음 기록 (같은 거리 = 앞 · 끝을 넘으면 앞) · 활성 결합 = 그 기록 걸음의 100 걸음 기록에 남은 결합 · `analyze_nonbonded_and_closure` 인자 (0.5 · E · ν · f_rc_med · 상자) 가 옛 판독 (L1182) 과 같은가 · σ_init 시점 = 실행 정의 σ_init 걸음 (등록 §3-5) 을 쓰는 것이 맞는가 (등록 정의 `sigma_init_tension_only_reg_MPa` 와 다른 시점).
   - (나) 옛 위치 dump (2,000 걸음 · 기본 float 꼴) ↔ 새 (200 걸음 · `%.15g`) 의 정밀도 차 (6 (다) 와 같은 부류) 가 nm 단위 관통 · 닫힘 판독에 닿는가.
   - (다) 속도 열 (`plate_speed_m_per_s` = vz µm/µs · 변형률 속도 H_eff · H_free · `n_steps_load` · `eps_max_load` · 제하 런 값) · 높이 셋 E(H) = E(H_eff) × H / H_eff (같은 줄 · 같은 맞춤) · H_c2c = 그립 입자 초기 평균 z 차 — 앞선 agy 판정 §1-2 정의와 같은가.

8. **dt 핀 점검 · 문법 점검의 dt** (등록 §3-8 · `_main_rerun` L1791 이후 · `run_grammar_fixture` L1710).
   - (가) 통과 = 옛 div 의 새 시도 `pass` ∧ dt 비트 같음 (`T_b,min × 10⁻³ / div == 옛 dt_us`) · 54 런은 다시 돈 값이 아니라 핀 dt 를 쓴다 (비트 같을 때만 통과라 같은 값) — 맞는가.  dt 비트 같음은 파이썬 쪽 (기하 · 매핑 · numpy) 만 보고 LAMMPS 궤적의 같음은 보지 않는다.
   - (나) [제안 · 등록 변경이면 1저자 · 결과 전] 옛 dt 점검 기록에는 시도 셋의 요동 값이 있다.  새 시도의 요동과 **비트 대조 (같음 / 다름만 · 값 출력 0)** 를 더하면 10,000 걸음짜리 LAMMPS 런 여섯으로 이 기계 · 이 바이너리 · 공유 라이브러리에서 궤적이 비트로 재현되는지를 54 런 앞에서 본다 — §4 '다름' 의 해석 (기계 차 ↔ 동역학 차) 을 미리 가르는 길.  더하는 것이 맞는가 · 더하면 멈춤인가 보고인가.
   - (다) 문법 점검은 실 기하 (seed 101 · L12) 의 핀 dt 를 245 구 격자 (R 0.5 · 간격 0.9 µm · 접촉 반지름 √(0.5² − 0.45²) ≈ 0.218 µm [우리 산술]) 에 쓴다.  격자의 T_b,min (`_write_pellet_data_and_coeffs` meta · LAMMPS 없이) 과 핀의 T_b,min 비 — 격자에서 불안정하면 engpot 유무와 무관하게 두 번 다 실패 → 등록 §7-4 멈춤 (헛멈춤).  안정 여유가 있는가 (비만 적는다).

9. **§4 같은 궤적 대조 · §5 결정성 대조** (`compare_legacy_csv` L1642 · `determinism_check` L1624).
   - (가) 도구 자기 시험 (값 출력 0 · 수만): ZIP 의 12-07 런별 주 JSON (같은 런의 다른 기록) 을 빈 폴더에 풀어 `--out-dir` 로 주고 리포 CSV (sha256 위) 와 대조 → 기대 `LEGACY COMPARE runs=54 missing=0 runs_with_diff=0 fields_with_diff=0`.  다름이 나오면 JSON 왕복 (튜플 · numpy 수 표기 · NaN · None · 빈칸) 이 거짓 '다름' 을 만든다 = 등록 §4 의 '직접 칸 다름 = 새 결과' 갈래를 거짓으로 연다.  도구는 그 폴더 안 registered 아래에 legacy_compare_counts.json (수만) 을 쓴다.
   - (나) 맞춤 칸 넷 (`E_eff_GPa` · `nu_eff` · `sigma_secant1pct_MPa` · `n_broken_at_secant1pct`) 밖에 python · numpy 판 (lstsq · BLAS · SIMD 합 순서 · exp / log 구현) 에 기대는 칸이 있는가 — 코드로.  덱 · pellet.data 의 계수 글자 (12 자리) 가 numpy 판에 기댈 길은 있는가 (dt 핀의 T_b,min 비트 같음이 그것을 얼마나 덮는가).
   - (다) 해석 갈래 (§4) — 같은 바이너리라도 기계가 바뀌면 공유 라이브러리 (libm 등) 판 차로 궤적이 비트로 갈릴 수 있다 [추정].  §5 결정성 쌍은 기계 **안** 비결정성만 본다.  이 갈래가 그 경우를 '동역학 차' 로 읽지 않게 되어 있는가 (등록 = '새 결과' 표지 · 원인 = 1저자) · check 가 바이너리의 공유 라이브러리 목록 · 판 (ldd 꼴) 을 기록해야 하는가.
   - (라) 결정성 쌍: SENS_LEFM_* ↔ SENS_W2p0_* 의 LAMMPS 입력이 고친 러너에서도 글자로 같은가 (질문 1 대조로) · 비교 파일 일곱 (log · stdout · stderr 제외) · 판정 넷 (`identical` · `outputs_differ` · `inputs_differ` · `missing`) · 두 런이 다른 때 · 다른 코어에서 도는 것이 대조의 뜻을 바꾸지 않는가 · trace · dump 가 시간 · 경로를 담지 않는가.

10. **운영 — 기술 실패 · 다시 제출 · 끝 표지** (등록 §6–§9 · `_main_rerun`).
    - (가) 끝난 런 = 주 JSON ∧ registered ∧ SHA256SUMS (`_done` L1869) · 주 JSON 이 마지막에 쓰여 중간에 죽으면 다시 돈다 · 그 런의 raw 폴더는 `_KeepDir` 가 지우고 다시 만든다.  두 번째 `start` 에서 문법 점검 결과 (engpot 있음 / 없음) 가 첫 `start` 와 다르면 런마다 기록 줄 꼴이 섞일 수 있다 — 막아야 하는가.
    - (나) 첫 런 (S101_Cmean_A1) 은 SENS_unload_Cmean 의 AUTO 당김 변형 때문에 혼자 먼저 돈다 (L1890) · 바탕 런 실패 → 제하 런 = 의존 실패 (§6) · 나머지는 일꾼 16 · 큰 것부터 (L³ / 속도) — 등록 §6 · §10 과 같은가.
    - (다) 끝 표지 RERUN_DONE (주 54/54 · 보조 2/2 · 실패 0) / RERUN_PARTIAL · rc 0 / 4 · 끝 줄 = 완료 수 · 결정성 수만 (횡 판정 수는 끝 표지 안 · §9 순서) — 잡 로그 · 화면 어디에도 측정값이 찍히지 않는가 (`[DONE] … rerun_record` · `RERUN dt pin` · `RERUN fixture` 줄 · 파이썬 경고).
    - (라) 잡이 24 h 한도에 끊기면 (TIMEOUT) 끝 표지가 없다 → `bundle` 거부 · `status` = sacct 만.  등록 §6 · §8 이 그때 할 일 (다시 `start` = 끝난 런 건너뜀 · 같은 런 두 번 실패 = 절차) 을 충분히 정하는가.

11. **ibb 블록 위험 · 묶음 공개 위험** (`docs/reviews/req03b_rerun_20261209/ibb_block.txt` · 생성기 · 등록 §11).
    - (가) 꼴: 첫 줄 `set +H` · 느낌표 0 · 탭 · CR 0 · heredoc 구분자 · md5 넷 관문 (잡 · 러너 · 매핑 · dt 핀) 이 모두 맞을 때만 `check` · `start` 는 따로 한 줄 · 주소 · 포트 · 계정 · 홈 절대 경로 없음 (lint `_PRIVATE`) — 생성기 `--check` 와 네 눈으로.
    - (나) 큐 · 자원: `squeue -u $USER` 실패 = 빈 큐 아님 · 같은 이름 잡 (`rr_req03b`) · qos cpu-60 몫 (큐에 있는 몫 + 16 ≤ 60 · 대기 잡 포함).  ibb 규칙 (`docs/ibb_gpu_20261203/README.md` §13 의 3 · 5) 은 제출 전 `sinfo` · `squeue` 와 잡에 맞춘 감시 (`watch -n 30` 꼴) 를 말한다 — 블록에는 `sinfo` 가 없고 감시는 `status` 한 번 꼴이다.  CPU 잡에도 `sinfo` (partition cpu 의 빈 노드 · 코어) 가 필요한가 · 감시 줄을 블록에 넣어야 하는가.
    - (다) 디스크: 60 GB 여유는 `check` (preflight) 와 잡 시작 때 한 번 본다 · 도는 동안은 보지 않는다 · gzip 은 런마다 끝에.  등록 §10 어림 (결합 100 걸음 ≈ 27 GB 압축 전 · 돌 때 최고 ≈ 25–30 GB) 이 16 런 동시 (큰 상자 두 런 포함) 에서 맞는가 · ibb 할당량 [미확인].
    - (라) 잡 안 (`do_job`) 에서는 코드 sha256 를 다시 보지 않는다 — `start` 와 잡 시작 사이에 파일이 바뀌면?  `-h` BPM 점검은 `check` · `start` 에서만 (잡 안 = 바이너리 sha256 만).
    - (마) 끝 판정 기준 = 등록 §8 (RERUN_DONE · determinism_check · dt_pin_check · 문법 점검 결과 · 런마다 SHA256SUMS) — 블록의 `status` 가 그것을 다 보여 주는가.
    - (바) `bundle` 은 `fixture/` 만 넣고 `fixture_no_engpot/` 를 넣지 않는다 [코드 읽기] — engpot 없이 간 경우 그 결과가 묶음에 없다.  또 묶음 (리포로 들어온다 · Q10) 에 들어가는 registered 아래 `<run_id>.failed.json` · fixture 아래 grammar_fixture_result.json 의 예외 문 (LAMMPS 출력 끝 800 자를 담을 수 있음) · dt 점검 폴더의 log · stdout 에 서버 절대 경로 · 계정이 섞일 길이 있는가.
    - (사) 시간: 등록 §10 (벽시간 ≈ 1.3–2.5 h [추정]) 에 첫 런 혼자 · dt 점검 여섯 · 문법 점검 · 후처리 (파이썬 스레드 16 이 GIL 아래 100 걸음 덤프를 파싱 · O(N²) 판독 함수가 런마다 2–3 번 더 · 큰 상자 N ≈ 17,000) 가 들어 있는가 · 24 h 한도 안인가.

12. **시험의 판별력.**
    - (가) 고치기 전 러너에서 32 중 29 실패 · 3 통과 (커밋 `caa35ec51` 기록) — 29 실패가 '옳은 이유' (결함 재현 · 등록 정의 부재) 인가.  (선택) 고친 러너에 작은 변이 (창을 옛 하한으로 · 분모를 상자로 · 2 MPa → 1 MPa · pre 줄 빼기 · min_points 4 → 2 · engpot `all_zero` 를 실패로) 를 넣으면 시험이 잡는가.
    - (나) 가짜 LAMMPS 가 덱을 읽어 출력을 꾸미므로 실제 출력 꼴 (trace 두 줄 · dump local 머리 줄 수 · BOX BOUNDS · `%.15g` 정수 열) 과 다른 가정을 시험이 굳히고 있지 않은가 — `iter_local_dump` 의 머리 건너뛰기 (5 줄) · `iter_pos_dump` 의 상자 줄.
    - (다) 블록 시험 9 에 빠진 경우 (디스크 문턱 아래 · 바이너리 sha256 다름 · TIMEOUT 뒤 다시 `start` · 반쯤 끝난 out) 가 있는가.

13. **등록 문장 · 한정어 · 미확인 목록 · 원장.**
    - (가) 등록 · 이 요청서의 숫자 · 전칭 (*"바이트 같음"* · *"다섯 줄만"* · *"32/32"* · *"4/4 같음"* · *"서버 접속 0"* · *"바뀐 정의 · 숫자 없음"*) 이 핀의 코드 · 시험 출력과 맞는가.
    - (나) 등록 §12 의 미확인 목록에 빠진 것 (예: 질문 3 engpot · 8 (다) 문법 점검 dt · 9 (다) 공유 라이브러리 · 11 (바) 묶음 경로) 이 있는가.
    - (다) 원장 `RQ3BX-P101`–`P302` · `REQ3-03` · `REQ3-06` 의 메모 (재실행 뒤 닫음) 와 이 등록이 맞물리는가 (닫는 조건) — 원장은 읽기만 (쓰기 = Claude).

---

## 6. 재현 명령 (로컬 · 서버 접속 없음)

```bash
git fetch origin claude/sdcp-dem-manuscript-si-pqwtv8
git checkout <PIN>
python3 scripts/test_req03b_rerun_runner.py --selftest      # 기대 32/32 (가짜 LAMMPS · 수십 초)
python3 scripts/test_req03b_rerun_ibb_block.py --selftest   # 기대 9/9
python3 scripts/test_req03_trackb.py                        # 기대 6/6
python3 scripts/make_req03b_rerun_ibb_block.py --check      # 기대 OK block in sync
git diff --stat d94c55861 <PIN> -- scripts/req03_trackb_bpm_mapping.py   # 기대 빈 출력
git diff d94c55861 <PIN> -- scripts/req03_trackb_pellet_runner.py        # 리뷰 대상 diff
sha256sum docs/reviews/req03b_rerun_20261209/ibb_block.txt docs/data/req03_trackb_pellet_20261207/dt_energy_precheck.json
# 질문 9 (가) — ZIP 의 12-07 런별 주 JSON 을 빈 폴더 <D> 에 풀고 (값 출력 0 · 수만):
python3 scripts/req03_trackb_pellet_runner.py --out-dir <D> \
  --compare-legacy-csv docs/data/req03_trackb_pellet_20261207/req03_trackB_pellet.csv \
  --legacy-csv-sha256 00ab25854b859acd03fe20667df0b185f9cd28028fbdf8643d2f58c359c93e1e
```

- 근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
- 값 열람 범위를 판정문에 적는다 (무엇을 열었고 무엇을 안 열었나 · 이 요청의 '열지 말 것' 지킴 여부).

---

## 7. 판정문 · 증거 · ZIP

- 판정문 = docs/reviews 폴더의 파일 이름 agy_review_req03b_rr_20261209.md (아직 없음) — 맨 위: 결론 (GO / 조건부 GO / HOLD) 과 범위 · 독립성 한정 · 새 P1 · P2 · P3 (번호 · 반례 · 재현 명령 · 기대 · 실제) · 질문마다 답 · 닫힌 것 · 닫지 않은 것 · 돌린 명령 · 값 열람 범위.
- 증거 = docs/reviews 폴더의 폴더 이름 agy_req03b_rr_evidence_20261209 (아직 없음 · 바이트 그대로 · 네 대조 스크립트 + 출력).
- 네 가지 = agy/review-req03b-rr-1209 (핀에서 만듦 · push 없음).
- ZIP = `AGY_REQ03B-RR-1209_review.zip` · 안 `REVIEW.md` 첫 줄 = `[AGY 독립 리뷰] REQ03B-RR-1209 — <판정>` · 둘째 줄 = `요청: docs/reviews/agy_req03b_rerun_request_20261209.md` · 셋째 줄 = 독립성 한정 (바탕 런 · 원 지적 = agy · 고침 = Claude 쪽).
- 끝나면 네 가지에 커밋 → Claude 인계 ZIP (반입할 커밋의 패치 `git format-patch <PIN>..agy/review-req03b-rr-1209` · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋)) → 1저자에게 ZIP 이름 · 판정 한 줄.

## 8. 첫 프롬프트

- relay §5-1 (공통) + §5-2 (반박 리뷰) 꼴 · 자리 표시 (`<PIN>`) 를 채운 판 = 1저자에게 채팅으로 드린다 (리포에 넣지 않음).
