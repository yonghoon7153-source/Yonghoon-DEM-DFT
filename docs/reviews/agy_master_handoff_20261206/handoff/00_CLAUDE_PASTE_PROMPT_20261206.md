# Claude 마스터 반입 프롬프트 v2 (2026-12-06 — `claude_master_handoff_20261206.zip` 첨부용)

첨부한 `claude_master_handoff_20261206.zip`은 `2026-11-26 ~ 2026-12-06 19:35 KST`까지 AGY가 수행한 **전 트랙(Rint ② · W_ad Ag–C + 요청문_01 · 신규 요청문_03 SE 1 µm GB DEM+MPM · Suyoung 2D/3D + 청사진 · Coating · Mixer B2 3-seed · ps73 · 웹앱 기 push 4커밋 · 코드 버그/이온 1/3 감사 · Post-3D MPM 백로그 · 12-06 독립 리뷰 3/3 완결 및 DFT GPU 공지)** 을 누락 없이 정리한 총괄 인계 패키지입니다.

## 먼저 꼭 확인할 3가지
1. **독자 push 선동기화 필수**: `origin/claude/stoic-knuth-NObVQ`에 `4f9e9982e..b94144fb8` 선형 4커밋(웹앱 `viewer3d.js` 영문 컬러바·비교 뷰어 UI 3파일 `+205/-31`, 봉인 32파일 변경 `0`건, `check_fingerprint_pins --base 4f9e9982e` PASS)이 이미 push되어 있습니다. 새 커밋 전 반드시 `git fetch origin && git merge --ff-only origin/claude/stoic-knuth-NObVQ`를 먼저 실행하고 원장에 사후 등재해 주세요. (다른 원격 브랜치 및 `agy/*` 97커밋은 원격 push `0`건입니다.)
2. **내부 검증 & 위생 확인**: `SHA256SUMS.txt` 전원 `OK`, `PATCH_IDS.json` 101건 일치, `CRLF=0`, `verdict_results.json`·원시 `R_j` 수치·SSH IP/인증정보·미공개 Wiley 원고 원문 미포함 (`HYGIENE_HITS=0`).
3. **12-06 자원 제약 및 라이브 작업**:
   - DFT가 `kgy` (RTX 3090 · 며칠) 및 `ibb` GPU (초기 1장 · 5장 한도 공유) 사용 중 → Wave 1C 등 새 GPU 잡 투입 전 반드시 DFT 사전 협의.
   - `ibb` CPU `60/60` 풀가동 중 (GPU `0`장 · 무충돌): `W_ad` 23-Run R7 (`395821`, 20 CPU, `<노드>`, `DESIGN_GO` 후 가동) + Mixer `B2S4` (`393709`/`393710`, 40 CPU, `<노드>`).

## 반입 요청 순서 (`01_CLAUDE_MASTER_HANDOFF_20261206.md` §5 기준)
1. `claude/stoic-knuth-NObVQ` `git merge --ff-only origin/claude/stoic-knuth-NObVQ` (`b94144fb8` 확인) 및 4커밋 사후 등재.
2. `sha256sum -c SHA256SUMS.txt` 및 `PATCH_IDS.json` 검증 후 4개 트랙 미반입 97커밋 순차 `git am`:
   - `patches/mixer/` (`4`) → `patches/coating/` (`25`) → `patches/wad/` (`30`) → `patches/suyoung/` (`38`).
3. 공유 원장·진행표 일괄 등재:
   - **Rint ②**: `rint2_intake/` 3파일 (`12/12 DBE` `1.96–2.28 mS/cm` + 부록 2/2 + 5-GPU `j_e`/`j_ion` + 이온 3침대 `E1..E3` 5/5 PASS).
   - **미커밋 완료 결과 4건**: `results_summaries/` (`stepA2c` 19/19, `wave1b` 12/12, `stage2c` 36/36, `WAD_22RUNS_SUMMARY` 22팔) + Mixer `B2S2/B2S3` 봉인 회수·`B2S4` 가동 기록.
   - **12-06 독립 리뷰 3/3 완결**: `claude_reviews_1206/` (`W_ad` R7 `DESIGN_GO` + §5 PASS, Wave 1C R4 `PRE_GPU_GO` + §5/`pc_probe_r4.py` `PROBE_EXPECT_FAIL=0`, Coating Stage 3 `STAGE3_DESIGN_GO` + `36c S SKIP`/`C3-01..19` 정정·`3A-0` 선행).
   - **Ag–C 연계 후속 & 신규 과제**: `docs/req01_AgC_VGCF_summary.md` (`요청문_01` 초안 완료) + **`docs/se_gb_dem_mpm_handoff_20261206.md`** (`요청문_03` `1 µm` `Li₆PS₅Cl` 방위차 GB DEM+MPM 감사·영률검토·3엔진 설계 — 사전등록/트랙 B 선행 검토 요청).
   - **백로그·코드 버그·청사진**: `docs/post3d_mpm_ptfe_microstructure_backlog.md`, `docs/sdcp_code_bug_and_ion_sensitivity_note_20261206.md` (`mpm3d_compaction.py:3770` CA coverage PTFE 혼입 결함 + `σ_ion(SDCP)=1/3` 민감도), `docs/systematic_expansion_blueprint_v2_r1fix_20261203.md`, MOOSE PR #34428 Watch.
4. `python3 scripts/check_fingerprint_pins.py` 및 전체 게이트 통과 확인 후 커밋·push.
5. **후속 판단·협의 대기 항목**: (a) `hit2` 2D 후속 판단 (`K10 g24` · `K02 unload`), (b) Coating Stage `3A-0` 사전등록·구현 착수 시점, (c) `요청문_03` (`1 µm` SE GB DEM+MPM) 사전등록 및 트랙 A/B 선택, (d) Wave 1C GPU 투입을 위한 DFT 자리 협의.
