# AGY → Claude 총괄 인계 정본 v2 (2026-11-26 ~ 2026-12-06 19:35 KST)

> **문서 성격**: Claude / Codex 인계 프롬프트 수신 시점(`2026-11-26` · `11-29 5666c096b` · `12-01/02 4f9e9982e` · `12-05 00_AGY_붙여넣을_프롬프트.md`)부터 `2026-12-06 19:35 KST`까지 AGY가 수행한 **전 트랙 코드·감사·실행·회수·웹앱·신규 요청(`요청문_01`/`요청문_03`)·시각화·코드 버그·백로그·자원 제약**의 누락 없는 단일 정본(Single Source of Truth) 인계서.  
> **v1(`2026-12-05`) 대비 보강 범위**: 전수조사 누락 7건(`요청문_01` Ag–C 초안 패키지 · `요청문_03` `1 µm` SE GB 방위차 DEM+MPM 감사/설계/영률검토 · `W_ad` Stage 1–8 HTML `8.83 MB` 및 3D 뷰어/덤프 · 미아카이빙 대형 원자료 3건 `2.85 GB + 1.34 GB + 20.1 GB` · `mpm3d_compaction.py:3770` CA coverage PTFE 혼입 버그 & `σ_ion(SDCP)=1/3` 감사 · Suyoung 3D 청사진 2편 · 로컬 `agy_wiki/` DB) + `12-06` 진전 6건(**독립 리뷰 3/3 전부 `GO` 완결**: `W_ad` R7 `DESIGN_GO` & `ibb 395821` 발사 · Wave 1C R4 `PRE_GPU_GO` & §5/`pc_probe_r4.py` 100% PASS · Coating Stage 3 `STAGE3_DESIGN_GO` & `36c S SKIP`/`C3-01..19` 확정 · Mixer `B2S2/B2S3` 회수 및 `B2S4` `393709/393710` 가동 · `12-06` DFT `kgy`/`ibb` GPU 자원 공지 · 독자 push 4커밋 사전 고지).  
> **위생·보안 확인**: 본 인계서 및 동봉 ZIP 전체에 `verdict_results.json`, 원시 `R_j` 수치, SSH IP/포트/인증정보, 미공개 원고 원문(Wiley docx/pdf) 미포함 (`HYGIENE_HITS = 0`, `CRLF = 0`).  
> **봉인 파일 무결성**: `scripts/check_fingerprint_pins.py --base 4f9e9982e` 통과 (`체크아웃 지문 0e78e953bf79… · 바뀐 봉인 파일 = []`, 봉인 32파일 변경 `0`건).

---

## 1. 한눈에 보는 전체 현황판 (2026-12-06 19:20 KST 기준)

| # | 트랙 | Claude 기반입 기준선 | AGY 최신 HEAD / 산출물 | 미반입 커밋 | 독립 감사 / 리뷰 상태 | 클러스터 실행·회수 상태 (12-06 19:20) | Claude 반입 / 다음 액션 |
|---|---|---|---|---:|---|---|---|
| **1** | **Rint ② (본 12 + 부록 2 + 5-GPU 장/이온)** | `12-02 4f9e9982e` · `12-05` 프롬프트 | 로컬 회수·검증 완료 | *(원장 반입)* | `IBB_READ_RC=0`, `KGY_READ_RC=0`, 8/8 해시 일치, `E1..E3` 5/5 PASS | **12/12 DBE + 2/2 PTFE 0.5 부록 + 5-GPU `j_e`/`j_ion` (`392875`, `392894_[5-6]`) 전원 완료·회수** | **`rint2_intake/` 3파일 공유 원장 반입** (공식 주 판정 전 '기계 확장 포함 기술 집계' 유지) |
| **2** | **`W_ad` (Carbon Peel · `요청문_01` · Stage 1–8 HTML)** | ff453d953 (`3c7343191`, 12-02) | `agy/carbon-peel-1130` **279d6a3eb** | **30** | Stage 6/6B/7/7B/8B1 = Round 3G **`GO`** (6888e7283) · **23-Run R7 = Claude `DESIGN_GO` + §5 PC 확인 100% PASS** (12-06) | Stage 6/6B/7/7B/8B1 완료(`wad_stage8_b1_ibb_1203` `2.85 GB` 미아카이빙) · **`ibb` `395821` (`wad_23r`, `<노드>`, 20 CPU, GPU 0장) 가동 중** (`LMP-QUAL PASS`, `s202/s303` 침강 중) · `요청문_01` 초안 패키지 완성 · HTML `8.83 MB` `95%` 완결 | `patches/wad/` 30건 `git am` + `395821` 완주 후 회수·HTML `vFinal` 마감 + `R7C-01` 문서 한정 |
| **3** | **신규 후속: `요청문_03` (`1 µm` `Li₆PS₅Cl` 방위차 GB DEM+MPM)** | *(12-04 신규 · `W_ad` 동일 요청자)* | docs/se_gb_dem_mpm_handoff_20261206.md + agy_wiki/tracks/se_gb_new_inquiry.md | *(설계·감사)* | `~/litdb-api` 5대 카드 + `friendly-meitner-lldvar` 18파일 원문 감사 완료 (이식 금지 규율 확정) | 미착수 (상대 측 4항목 확정 대기; 트랙 A=DFT Gate 0 vs 트랙 B=문헌 민감도) | **Claude 사전등록·CSV/그림 스키마 고정 + 트랙 B 원물성 결합형 DEM+MPM 설계 착수** |
| **4** | **Suyoung 2D (Plan A)** | 345cda6d4 (`79815b802`, 12-02) | `agy/suyoung-1130` **07940264f** | *(38건 통합)* | Step A-2/A-2B `GO` · Step A-2C R5 **`DESIGN_GO`** (e2aec3ce8) | **`hit2` 20 CPU 19/19 `TARGET_REACHED` 완료·회수** (`crosscheck_ok=True`, `d_phi_m=0.0`) | results_summaries/stepA2c_offline_analysis.json 원장 반입 + **후속 판단 2건 (`K10 g24` · `K02 unload`)** |
| **5** | **Suyoung 3D (XCT-Free MPM + 청사진 2편)** | 345cda6d4 (12-02) | `agy/suyoung-1130` **4fb83ba6f** | **38** *(2D+3D)* | R1A-R8 **`PRE_GPU_GO`** (`079145410`) · **Wave 1C R4 = Claude `PRE_GPU_GO` + §5·`pc_probe_r4.py` 100% PASS (`PROBE_EXPECT_FAIL=0`, `R4C-01/03/05` 실측 닫힘)** (12-06) | **Wave 1B 12/12 (`kgy`) 완료·회수** (`1.34 GB` 미아카이빙) · **Wave 1C 9팔은 12-06 DFT GPU 공지에 따라 `kgy`/`ibb` GPU 협의 대기** | `patches/suyoung/` 38건 `git am` + Wave 1B 요약 반입 + DFT 협의 후 Wave 1C 투입 *(+ Watch: MOOSE PR #34428)* |
| **6** | **Coating (DEM S1A + 2D MPM 2B/2C)** | 3c6d96e0b (`3be01d0dd`, 12-01) | `agy/coating-1130` **78f682317** | **25** | DEM S1A `S1A_HOLD` · Stage 2B Round 3G **`GO`** · Stage 2C R3 **`DESIGN_GO`** · **Stage 3 설계 리뷰 = Claude `STAGE3_DESIGN_GO` (조건부 · `36c S SKIP`, `P0=0/P1=9`, `3A-0` 선행 필수)** (12-06) | **Stage 2C 36/36 (`ibb 387469`) 완료·회수** (`18 COMPLETE [S 16 + F 2] / 18 DOMAIN_EXIT_RELEASE [F 16 + S 2] / 0 TIME_LIMIT`, `stage3_go=False`) | `patches/coating/` 25건 `git am` + Stage 2C 36/36 요약 반입(`C3-01/04/18` 정정 반영) + Stage `3A-0` 사전등록·구현 착수 |
| **7** | **Mixer (`Fr=0.13` + B2 3-seed)** | `239c3009a` (`3b16489cb`, 12-01) | `agy/mixer-1130` **`489e0f0e6`** | **4** | `Fr=0.13` `NONRINT-SEQ06` 종결 (`8f613b017`) · B2 3-seed 사전등록 (`489e0f0e6`) | **12-06 갱신**: `B2S2` (`381062/381063`) 양팔 `COMPLETE` 회수 · `B2S3` (`384761 TIMEOUT 214/234` · `384762 RECOVERY_ONLY`) 봉인 회수 (`4/4 SHA256SUMS OK`) · **`B2S4` (`w3`, seed `104395301`) `393709/393710` `<노드>` 40 CPU 가동 중** (조기 판독 금지 준수) | `patches/mixer/` 4건 `git am` + `B2S4` 완주 후 3-seed 일괄 판독 |
| **8** | **`ps73` 7:3 탈압 & `LHS` S5** | `12-01` / bfdd4a10d | `ps73_return.zip` (`2bd2f481…`) / `agy/lhs-1130` | **0** | `ps73` Round 4A **`FINAL GO`** (33cf7fda1) · `LHS` 기 반입 | 양쪽 모두 종결 | 원장 종결 확인 (추가 작업 0) |
| **9** | **웹앱 (`dem-web`) 독자 Push 4커밋** | `4f9e9982e` (12-02) | `origin/claude/stoic-knuth-NObVQ` **`b94144fb8`** | **4 (기 push)** | 전 테스트 PASS (`22/22`, `9/9`, `7/7`, `45/45`, `node --check`) · `check_fingerprint_pins --base 4f9e9982e` **PASS** (봉인 32파일 0건) | `dem5002` 실서빙 반영 · 타 원격 브랜치 push `0`건 | **작업 재개 전 `git pull --ff-only origin claude/stoic-knuth-NObVQ` 필수** 후 원장 사후 등재 |
| **10** | **Post-3D MPM 백로그 · 코드 버그 · 이온 `1/3` 감사 · `agy_wiki`** | `12-05~06` 신규 | docs/post3d_mpm_ptfe_microstructure_backlog.md + docs/sdcp_code_bug_and_ion_sensitivity_note_20261206.md | *(문서)* | `mpm3d_compaction.py:3770` CA coverage PTFE 혼입 버그 발견 · `σ_ion(SDCP)=1/3` 민감도(`-2.0%~+2.6%`) 확증 | SDCP 원고/SI 답변서 일괄 전달 완료 · `agy_wiki/` DB 동기화 | 백로그·알려진 코드 버그 원장 등재 (`CL-81`/`CL-91`/`CL-26` 연계) |

---

## 2. 자원 현황 및 운영 제약 (`2026-12-06 19:20 KST` 기준)

1. **`[알림 12-06]` DFT GPU 사용 공지 (필수 준수)**:
   - **`kgy` (RTX 3090 1장)**: DFT가 Li 자리 점유 MD로 며칠간 점유 중.
   - **`ibb` GPU (계정 5장 한도 공유)**: DFT가 우주배터리 K1 열팽창 MD 시작(초기 1장 · 길게 돎 · 자리가 나는 대로).
   - **규칙**: `kgy` 또는 `ibb` GPU에 새 잡(예: Suyoung 3D Wave 1C 9팔, `요청문_03` Gate 0 등)을 낼 일이 생기면 **임의 제출 금지 — 반드시 DFT 쪽에 먼저 알리고 자리·시점을 조율**한다.
2. **현재 `ibb` CPU `60/60` 풀가동 (GPU 0장 · DFT 무충돌)**:
   - `393709` (`mxB2S4U`, 20 CPU, `cpu-60`, `<노드>`) & `393710` (`mxB2S4C`, 20 CPU, `cpu-60`, `<노드>`) — Mixer B2 `w3` (`seed 104395301`), `6h17m+` 가동 중.
   - `395821` (`wad_23r`, 20 CPU, `cpu-60`, `<노드>`, `--wrap` 원 런처 무수정 호출) — `W_ad` 23-Run R7 (279d6a3eb), `[LMP-QUAL PASS] sha=027363702823f03f`, `s202/s303` 침강 가동 중 (예상 `~6.3–6.8h`). *(참고: 직전 `395820`은 Slurm spool `BASH_SOURCE[0]` 경로 이슈로 1초 종료; 원 런처 수정 없이 `--wrap='bash "$SLURM_SUBMIT_DIR/run_wad_followup_23run_20cpu_ibb.sh" --confirm-design-go'`로 해결.)*
3. **기타 자원**: `hit2` CPU (20 CPU · RAM 48 GB / 40 GB 상한 증설 완료) 유휴 상태 · `lab WSL` CPU 유휴 상태.

---

## 3. Git 커밋 경계 전수 대조 (누락 **0커밋** 검증 완료)

`~/dem-web` (`4f9e9982e`)와 `dem-agy`의 **전 7개 `agy/*` 브랜치**를 `git merge-base --is-ancestor`로 직접 대조한 결과, 7개 기준선 전부 `4f9e9982e`의 조상(`ancestor=True`)임을 확인했습니다:
- 기 반입 완결 (`미반입 0커밋`): `agy/lhs-1130` (bfdd4a10d=`f86225d1d`) · `agy/rint2-r-1126b` (e978ddc7f=`4a6bd55ad`) · `agy/coating-s0-1126` (a706d2f5f=`8a517e214`).
- 미반입 패치 (로컬 `dem-agy` 전용 · 원격 push `0`건 · 본 ZIP `patches/` 수록):
  - `patches/wad/` (`30`건): ff453d953 (`3c7343191`) `..` 279d6a3eb
  - `patches/suyoung/` (`38`건): 345cda6d4 (`79815b802`) `..` 4fb83ba6f
  - `patches/coating/` (`25`건): 3c6d96e0b (`3be01d0dd`) `..` 78f682317
  - `patches/mixer/` (`4`건): `239c3009a` (`3b16489cb`) `..` `489e0f0e6`
- 기 push 완료 (`origin/claude/stoic-knuth-NObVQ` 유일 · 참고 패치 `patches/webapp_already_pushed/` `4`건 수록):
  - `4f9e9982e..b94144fb8`: `a1e1636a9` → `c219efc4c` → `6599e027f` → `b94144fb8` (3파일 `+205/-31`: `webapp/static/js/viewer3d.js`, `webapp/test_field_joint_ref_source.py`, `scripts/rint2_current_density_figure.py` `+2/-1`; `a1e1636a9` 제목 선두 UTF-8 BOM 1바이트 혼입, 코드 무영향).
  - `origin/claude/stoic-knuth-NObVQ-backup` (`fb13d0ea0`), `friendly-meitner-lldvar` (`d7066cde9`), `evac-2026-12-02` (`8bafcf442`), `sdcp-dem-manuscript-si-pqwtv8` (`c3f52106b`), `main` 전부 **AGY 미수정·미푸시**.

---

## 4. 트랙별 상세 반입 명세

### 4.1 Rint ② 완결 (`rint2_intake/` · 공유 원장 반입 대상)
- 동봉 파일: rint2_intake/Rint_verified_12plus2_tables_20261205.md, `merged_report.json` (`8cc88e87…`), `ion_3bed_summary.json` (`e0336401…`).
- **DBE 주 12/12** (`kgy 7` + `gabia 2` + `ibb 3`, 전원 `origin8`, 8/8 해시 일치, `verdict_results.json`·원시 `R_j` 비열람):
  - 전체 12조건 `mean8`: **`1.9642748–2.2766441 mS cm⁻¹`** (`P0`: `1.97–2.28`, `P1`: `1.96–2.26`; `R_j_lo` `2.25–2.28`, `R_j0` `2.16–2.19`, `R_j_hi` `1.96–1.98`). 공식 주 판정 전까지 **'기계 확장 포함 기술 집계'** 유지.
- **부록 ② PTFE 0.5 wt% · SDCP 0 (`ibb 386642_0..1`, `c0·R_j0·origin8`)**: `arm2_P0 = 1.6228066` (`+33.18%`), `arm2_P1 = 1.6420836 mS cm⁻¹` (`+32.93%`).
- **`ibb` 5-GPU `j_e`/`j_ion` 필드 및 3침대 이온 (`392875`, `392894_[5-6]`)**:
  - 전자 필드(`a0`, 6/6 solver checks `True`): `SBE P0` `σ_e=1.617`, `focus_top_e=134.5`, `j_top_e=29.98 A/cm²`; `DBE P0` `σ_e=2.130`, `focus_top_e=170.2`, `j_top_e=49.97 A/cm²` (`P1`: `1.621/2.151`, `focus=134.8/170.1`).
  - 이온 3침대(`origin3`, Bazzoun `SBE = 0.137 mS/cm` 앵커 → `σ_se_eff=7.4105e-4`, `σ_sdcp_eff=2.4702e-4 S/cm`): `SBE 0.1370` (`I2 PTFE -2.57%`), `DBE 0.1379` (`+0.69%`, `I2 -1.24%`), `arm2 0.1389` (`+1.42%`, `I2 -1.30%`), 단조성 대조 `E1..E3` **5/5 PASS** (`I1_sdcp0 = 0.1343 (-2.0%)`, `I3_sdcp_eq_se = 0.1406 (+2.6%)`).

### 4.2 `W_ad` Ag–C/VGCF (`agy/carbon-peel-1130`, 30커밋) + `요청문_01` + Stage 1–8 HTML
- **선행 종결**: Stage 6/6B/7/7B/8B1 완료 및 Codex Round 3G **`GO`** (6888e7283, 원 20/20 + 분모 밖 P2 4/4 CLOSED; Stage 8 B1 공식 처분 `STRUCTURAL_HOLD_FINAL` 유지).
- **23-Run Follow-Up R7 (279d6a3eb) — 12-06 `DESIGN_GO` & `ibb 395821` 가동 중**:
  - Claude 독립 리뷰(claude_reviews_1206/wad_r7_REVIEW.md, 원 ZIP SHA `1b0dde60…`): **`DESIGN_GO`** (새 P1=0, P2 `R7C-01` 원자 ID 재라벨 복사본 — 안 1 채택으로 현 봉인 번들 투입 후 `prereg §4` 문구 한정 예정; P3 `R7C-02/05/06` 실측 확인 완료).
  - §5 PC 확인 100% PASS (Git·격리 `/tmp` 번들 각각 `42/42 OK`, `check-only 23/23 PASS`, `bash -n rc=0`, 무인자 `rc=1`, `CRLF=0`, 누출 `0`) → **`ibb 395821` 가동 중**.
- **미아카이빙 대형 회수 원자료 (`2.85 GB`)**: `<AGY_LOCAL_ROOT>/wad_stage8_b1_ibb_1203/` (Stage 8 B1 18팔 + Stage 7B `z_p95` 4팔, results_summaries/WAD_22RUNS_SUMMARY_20261204.md 동봉, `wad_s8b1_7bcomp_results.tar.gz` `795 MB`).
- **`요청문_01_AgC_VGCF` 납품 초안 패키지**: `<AGY_LOCAL_ROOT>/delivery_req01_AgC_VGCF_draft/AgC_VGCF_Stage5_Mold_req01_package.zip` (`2,222,427 B`, SHA `aa983b3b…`, 요약 docs/req01_AgC_VGCF_summary.md 동봉).
- **Stage 1–8 인터랙티브 HTML 보고서 (`95%` 완결본) & 3D 뷰어**: `wad_dem_report_stage1_to_8.html` (`8,834,213 B`, SHA `566035e8…`, Codex v5.2 `GO` 이후 7A/7B·8B1·실제 Stage 1 GIF 반영, `395821` 완주 후 `vFinal` 마감) + `wad_stage6_3d_viewer.html` (`3.0 MB`), `wad_stage7_3d_viewer.html` (`6.75 MB`), `wad_viz/mixer_real_drum_viewer.html` (`22.6 MB`), `wad_viz/real_dumps/`.

### 4.3 신규 후속: `요청문_03` (`1 µm` `Li₆PS₅Cl` 방위차 GB DEM+MPM · Ag–C 동일 요청자)
- **상세 인계서 동봉**: docs/se_gb_dem_mpm_handoff_20261206.md (원 위키 agy_wiki/tracks/se_gb_new_inquiry.md + `lpscl_gb_multiscale_diagram.html` + `12-04` 최종 회신문·LPSCl DEM 영률 검토 통합).
- **핵심 결론**:
  - `~/litdb-api` 5대 카드(`song2025`, `var2026`, `torii2025`, `pustorino2025`, `kim2024_mtp`) 및 `friendly-meitner-lldvar` 18파일 원문 감사 완료(`comp1_v3 E_VRH=22.06 GPa` 사용 가능; `a-Li₄PS₄Cl` `0.039 eV/Å`·`wad_sese_4L`·`pustorino2025` `0.20 J/m²` 단독 인용 금지).
  - `Li₆PS₅Cl` `1 µm` DEM 영률 검토 결과 `dt ≈ 50–80 ps`라 시간스텝 병목은 없고 탄성 구 압밀 한계가 진짜 병목 → **원자 쌍결정(트랙 A `PBE+D3`/Gate 0 vs 트랙 B 문헌 민감도) + 원물성(`E=22–27 GPa`, 연화 `0`건) 결합형 DEM(방위별 CZM + 균일 대조군, 손상 개시 강도·$G_{\mathrm{Ic}}$, 항복 `N/A`) + 3D 탄소성 MPM(`100–400 MPa` 소성 압밀 $\varepsilon(P)$·$A_{\mathrm{GB}}$ 및 부하–제하 확인 항복강도 $\sigma_y$)** 3-엔진 분업 확정.
  - 상대 측 4항목(트랙 A/B 일정 · 소결/냉간 경계 정의 · AFM 스케일 · 타깃 방위) 확정 대기; Claude에서 사전등록서·CSV/그림 스키마·트랙 B 프로토타입 선행 가능.

### 4.4 Suyoung 2D + 3D (`agy/suyoung-1130`, 38커밋) + 청사진 2편
- **2D Step A-2C (07940264f)**: `hit2` 20 CPU **19/19 `TARGET_REACHED`** 완료·회수 (`stepA2c_results.tar.gz` `56.4 MB`, SHA `c816dfb5…`, results_summaries/stepA2c_offline_analysis.json 동봉). **후속 판단 2건(`K10 g24` · `K02 unload`)** 1저자·Claude 결정 필요.
- **3D Wave 1B (f832b80c3 / `079145410`)**: `kgy` **12/12 GPU 완료·회수** (`wave1b_f832b80c3_results.tar.gz` `700.6 MB`, SHA `a60aee95…`, results_summaries/wave1b_f832b80c3_summary.json 동봉) — M1/M2 `HOLD` → M3 (`full_mpm`) Wave 1C 전환.
- **3D Wave 1C R4 (4fb83ba6f) — 12-06 `PRE_GPU_GO` + §5·`pc_probe_r4.py` 100% PASS**:
  - Claude 독립 리뷰(claude_reviews_1206/wave1c_r4_REVIEW.md, 원 ZIP SHA `312d96c3…`): **`PRE_GPU_GO`** (새 P1=0).
  - §5 PC 확인 100% PASS: 핀·부모·blob 3/3 일치, `40/40 OK`, 번들 `7/7` 일치, `CRLF=0`, 이메일 `0`, 무인자 `rc=2`, 생산자 경로 `L4565/L4667/L4670/L4696–4697` raw float64 꼴 (i) 확인 + Wave 1B 실영수증 **12/12 양성 대조**(`sb_in_window=true`, `|npz-json| ≤ 4.6e-5`) + `pc_probe_r4.py` **`PROBE_EXPECT_FAIL=0 PROBE_INFO=8`** → `R4C-01/03/05` 전부 실측 닫힘.
  - **투입 대기**: 12-06 DFT GPU 공지에 따라 `kgy`/`ibb` GPU 협의 후 투입.
- **체계적 확장 청사진**: docs/systematic_expansion_blueprint_v2_r1fix_20261203.md 동봉 (DEM 우선·수영 3D MPM 통합, `P_fab→P_stack→0 MPa` 3시점 복셀, 다결정 NCM 2차 입자 파쇄, 제3상 로드맵).
- **Watch**: `idaholab/moose` **PR #34428** (Issue #34427, 3D 마찰 접촉 전역 벡터 보정).

### 4.5 Coating (`agy/coating-1130`, 25커밋)
- DEM S1-A `S1A_HOLD` 종결 · Stage 2B Round 3G **`GO`** (6c3ec041a) · Stage 2C R3 **`DESIGN_GO`** (78f682317) → **`ibb 387469` 36/36 완료·회수** (`coating_stage2c_results.tar.gz` `72.4 MB`, SHA `45cfbd40…`, results_summaries/stage2c_offline_analysis.json 동봉, `stage3_go=False`).
- **Stage 3 설계 리뷰 — 12-06 Claude `STAGE3_DESIGN_GO` (조건부 · claude_reviews_1206/coating_stage3_REVIEW.md)**:
  - `P0=0 · P1=9 · P2=8 · P3=2`. **`36c S` 프로브 4팔 = `SKIP` 확정**, **Stage 3 1차 범위 = `SE–AM` 점착만 (`SE–SE` 응집 제외, `C3-08`)**.
  - Stage 2C 사후 진단 정정(`C3-01/04/18`): F 이탈은 `17/18`이 아닌 **`16/18`**(`COMPLETE` F 2팔: `s101_c18_mu50_PF40` + `s202_c12_mu50_PF25`), S도 2팔 이탈(`s202_c12_mu00_DT05/DT10`); S 퇴역 사유는 `"O(h) 결합 띠 + h 무관 접선 잠금"`; F 기준선도 `STABLE 4/12`·`dt ∝ h` 교락 미수렴.
  - **필수 진입 순서**: `3A-0` (단일 원판 `W_ad=0` 회귀 + 에너지 장부 `max |r| ≤ 1% W_blade` / 투영 양수 주입 `0` + 해석적 AM 면 이격 `|δ_eq| ≤ 0.1h` + 평면변형 Hertz + `dt` 고정 격자 비교/`h` 고정 `dt` 비교 분리) → `3A-1` (`SE–AM W_ad>0` 위치 기반 `t(δ, D)` 6대 단위시험 + 무차원 `W*` 스윕, "DFT 앵커" 문구 금지) → 전 관문 통과 후 `3B` 7-원판 클러스터 진입.

### 4.6 Mixer (`agy/mixer-1130`, 4커밋) & `ps73`
- `Fr=0.13` 종결(`8f613b017`, 로컬 대형 원자료 `mixer_fr013_out_20261202` `13.8 GB` · `mixer_fr030_return_1201` `4.26 GB` · `mixer_l020_return_376319` `2.07 GB`).
- **B2 3-seed (`12-06` 회수·재투입 최신화)**:
  - `B2S2U` (`381062`, `ead6ef3f…`) & `B2S2C` (`381063`, `327ba6f5…`): 양팔 `COMPLETE` (`234/234`, `LIVE_TERMINAL_MATCH`).
  - `B2S3U` (`384761`, `b45dc48a…`): `<노드>` `48h TIMEOUT` (`214/234`, `TECH_MISSING_TIMEOUT` 봉인).
  - `B2S3C` (`384762`, `eae5ddb1…`): `234/234` 오프라인 봉인 (`W9=RECOVERY_ONLY` / `TECH_MISSING`).
  - **`B2S4` (`w3`, seed `104395301`)**: `ibb` `393709`/`393710` `<노드>` 40 CPU 가동 중 (`preregistration.md` 규약상 `B2S4` 완주 전 `B2S2` 조기 판독 금지).
- **`ps73`**: Codex Round 4A **`FINAL GO`** (33cf7fda1, `ps73_return.zip` SHA `2bd2f481…`) 봉인 종결.

### 4.7 웹앱 4커밋 · Post-3D MPM 백로그 · 코드 버그 · `agy_wiki`
- **웹앱 4커밋 (`origin/claude/stoic-knuth-NObVQ` `4f9e9982e..b94144fb8`)**: 이미 push 완료 (`a1e1636a9`, `c219efc4c`, `6599e027f`, `b94144fb8`), 전 테스트 + `check_fingerprint_pins --base 4f9e9982e` PASS.
- **Post-3D MPM 백로그**: docs/post3d_mpm_ptfe_microstructure_backlog.md 동봉 (① 공정 유발 PTFE 응집/피복 → 3D MPM + `ptfe_face_alpha` 확장, ② `voxel_contact_free_gap.md` §8 ③–⑤ SE–SE 입자 경계·계면저항).
- **코드 버그 및 이온 `1/3` 감사**: docs/sdcp_code_bug_and_ion_sensitivity_note_20261206.md 동봉 (`mpm3d_compaction.py:3770–3772` `CA coverage`에 절연 PTFE 혼입 결함 기록 + `σ_ion(SDCP)=1/3` 기원·`-2.0%~+2.6%` 민감도 스윕 기록).
- **로컬 세션 복구 위키 DB**: `<AGY_LOCAL_ROOT>/agy_wiki/` (`INDEX.md` 포함 8페이지 + `state_db.{json,sqlite}` + `refresh_wiki_db.py`, `dem-agy` 외부 영구 저장).

---

## 5. Claude 일괄 반입 절차 (권장 순서)

1. **원격 선동기화 (웹앱 기 push 4커밋 먼저 반영 — 필수!)**:
   ```bash
   git checkout claude/stoic-knuth-NObVQ
   git fetch origin
   git log --stat 4f9e9982e..origin/claude/stoic-knuth-NObVQ
   git merge --ff-only origin/claude/stoic-knuth-NObVQ   # b94144fb8 확인
   ```
2. **무결성 검증**:
   - `sha256sum -c SHA256SUMS.txt` 전원 `OK` 확인.
   - `PATCH_IDS.json` ↔ `patches/*/*.patch`의 `git patch-id --stable` 대조.
3. **4개 트랙 97커밋 `git am` 순차 반입**:
   - ① `patches/mixer/` (`4`) → ② `patches/coating/` (`25`) → ③ `patches/wad/` (`30`) → ④ `patches/suyoung/` (`38`).
4. **공유 원장 & 진행표 일괄 등재**:
   - `rint2_intake/` 3파일 (Rint ② 12+2 + 5-GPU 장/이온)
   - `results_summaries/` 4파일 (Step A-2C 19/19, Wave 1B 12/12, Stage 2C 36/36, `W_ad` 22팔 보완 요약) + `mixer_b2_ms_returns_1206` 회수 현황 및 `B2S4` 가동 기록
   - `claude_reviews_1206/` **3건 완결** (`W_ad` R7 `DESIGN_GO` + `ibb 395821`, Wave 1C R4 `PRE_GPU_GO` + `pc_probe_r4.py` 100% PASS, Coating Stage 3 `STAGE3_DESIGN_GO` + `36c S SKIP`/`3A-0` 선행)
   - docs/se_gb_dem_mpm_handoff_20261206.md (`요청문_01` Ag–C 초안 + `요청문_03` `1 µm` SE GB DEM+MPM 후속)
   - docs/post3d_mpm_ptfe_microstructure_backlog.md + docs/sdcp_code_bug_and_ion_sensitivity_note_20261206.md (`mpm3d_compaction.py:3770` 알려진 버그) + docs/systematic_expansion_blueprint_v2_r1fix_20261203.md + MOOSE PR #34428 Watch + `12-06` DFT GPU 공지.
5. **게이트 검증 후 커밋·push**:
   - `python3 scripts/check_fingerprint_pins.py` 및 웹앱/핵심 회귀 통과 확인.
