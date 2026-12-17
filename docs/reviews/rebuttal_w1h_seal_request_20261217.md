# 반박 요청 (Codex 한 창) — 수영 3D Wave 1H (`12c ↔ 14c`) 회수 · 등록 평가 봉인 (W1H-SEAL-1217)

- **리뷰 핀** = 이 요청서를 담은 커밋 — sha 는 프롬프트에 적음 (가지 `claude/sdcp-dem-manuscript-si-pqwtv8` = 지금의 Claude 작업 가지 · 서브 세션).
- **요청 ID** = W1H-SEAL-1217 · **반박 창 = Codex 한 창** (1저자 12-16 *"agy 토큰이 없어서 다음부터는 codex만 반박할거야"*).
- **대상** = `docs/data/suyoung_3d_wave1h_12c14c_20261217/` (README · `return_420783/` · 그 안 `SHA256SUMS.txt`).
- **등록** = `docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md` (§3 판정 · §3-3 판정 뒤 할 일 · §8-A A-10 평가 조건).
- **평가에 쓴 도구** = 계산 서버의 `scripts/suyoung_3d_wave1h.py` **v0.7** (sha256 `fcfa559f…` = 이 리포 `55fb4ba53` 의 그 파일 · 지금 가지의 파일은 v0.8 `62ed52e1…` 이라 다르다) · 동결 Wave 1G 도구 `scripts/suyoung_3d_wave1g.py` (`2ed364ec…`) · 잠긴 생산자 셋 (`76d0cf3a…` · `3556aa8f…` · `e2278250…`).  평가 블록 4 = Codex W1H-V08-RECHECK-1217 ② GO (`docs/reviews/codex_review_w1h_v08_recheck_20261217.md`) + 1저자 GO.
- **`12c` 재사용 짝** = Wave 1G 봉인 `docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783/` (G1 = s101 · G3 = s202).
- **1저자 처분 (12-17 22:30 *"다 권고대로"*)** = 봉인 README §4 — `SCIENTIFIC_HOLD` 문구 · 여기서 멈춤 · 계산 서버 상태 파일 보존 · 이 반박.
- **표지 (그대로)**: `DEVELOPMENT_DATA_ONLY / WAVE1H_M3_12C14C_CONV_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `contact_area_role: diagnostic_only`.

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 (이 반박) | 닫지 않는 것 |
|---|---|
| 등록 평가 `EVAL_W1H` 출력 (기계 `SCIENTIFIC_HOLD` · 수송 `GO` · 사유 `s202:d_f_am` · 기술 결함 0) 이 입력과 등록 규칙으로 맞게 나왔는가 | s202 `f_AM` 이 왜 `14c` 에서 바뀌었나 (진단 = 1저자 GO 때만 · 지금 열지 않음) |
| README 의 숫자 (ΔΦ · Δf_AM · rel τ²_geom16 · 짝 압력 · 목표압 4 값 · `pack_sha256` 결속) 와 손 검산 (`12c` = Wave 1G 봉인 영수증) 이 맞는가 | `16c` · 새 시드 · 문턱 · 정의 (등록상 하지 않음) |
| 봉인 방식 (받은 그대로 · `SHA256SUMS` 67/67 · 위생) · 금지 문구 우연 일치 처리 (`docs/reviews/claims.json` `allowed_in` 한 줄) 가 맞는가 | Wave 1G Stage 1 판정 · Wave 1F 판정 · W1H 도구 v0.8 (W1H-V08-RECHECK-1217 에서 닫음) |
| README §2 관찰 문장 · §4 1저자 처분 문구가 판정 · 등록 §3-3 을 넘는 주장인가 | 3D 물리 주장 (없음) · 연속체 수렴 |

## 1. 지금 상황 (요청자 보고)

- 잡: GPU 팔 412123 (h1 · s101 `14c`) · 412124 (h2 · s202 `14c`) · CPU 단계 418730 – 418733 (r101 · r202 · t16 h1 · t16 h2 · 모두 `COMPLETED 0:0`) · 평가 420783 (`COMPLETED 0:0` · 28 s · `TASK=eval RC=0`).  `docs/data/suyoung_3d_wave1h_12c14c_20261217/return_420783/post_v07/sacct_w1h_v07.txt` 참고.
- 판정 (공개 기록 `docs/data/suyoung_3d_wave1h_12c14c_20261217/return_420783/post_v07/eval_w1h.json`):

| 시드 | 짝 | ΔΦ (< 0.01) | Δf_AM (< 0.05) | rel τ²_geom16 (< 10 %) | 기계 | 수송 |
|---|---|---:|---:|---:|---|---|
| s101 | G1 12c ↔ H1 14c | 0.00498 | 0.0020 | 3.037 % | GO | GO |
| s202 | G3 12c ↔ H2 14c | 0.00315 | 0.0581 | 2.523 % | SCIENTIFIC_HOLD | GO |

- 손 검산 (요청자): `12c` 값 = Wave 1G 봉인 영수증 · `14c` 값 = 이 묶음 `out_w1h/`.  s202 f_AM 0.5300 → 0.5881 · Φ 0.77861 → 0.78176 · τ² 3.902409 → 3.803968 · s101 f_AM 0.8098 → 0.8078 · Φ 0.74861 → 0.75359 · τ² 5.100015 → 4.945148.
- 금지 문구 검사: `docs/data/suyoung_3d_wave1h_12c14c_20261217/return_420783/out_w1h/w1h_m3_mu25_v0025_14c_s202.json` 의 `trace[133].max_vam_over_vw` = 1.1232 가 철회값 문자열 (`CL-33`) 과 우연히 같음 → 파일은 그대로 · `claims.json` 그 항목 `allowed_in` 에 경로 하나 (`019ec35f7` · Wave 1F 영수증과 같은 처리).
- 서버의 회수 끝 줄 `W1H_V07_COLLECT_OK …` 과 받은 묶음 sha256 (`95b47e28…`) 의 대조 = [대기 · 1저자가 그 줄을 붙이기 전].

## 2. 질문 (판정마다 P1 · P2 · P3)

| # | 질문 | 자리 |
|---|---|---|
| S1 | 공개 기록 · 세부 기록 (`eval_w1h.detail.json`) · 팔 영수증 (`out_w1h/`) · 재사용 `12c` 영수증 (Wave 1G 봉인) 으로 기계 · 수송 판정과 사유 (`s202:d_f_am`) 를 다시 얻을 수 있는가 (상태 파일 없이 할 수 있는 범위).  공개 기록 칸 = `seeds/<시드>/` 의 `d_phi_deformed_j_load` · `d_f_am_top_hold_end` · `rel_tau2_geom16` (`tau2_geom16_12c` · `_14c`) · `pair_pressure_parity` · `qc` (`p_target_rel_devs` · `w_ext_hold_over_load` 등) · `reuse_binding_status`.  등록 §3-1 의 두 팔 공통 역학 (목표압 4 값 `< 15 %` · `KE/W_ext < 0.01` · 바닥 · 완결 구분) · 짝 압력 `< 10 %` (분모 0.30 GPa) · 수송 쪽 (16/16 관통 · 수렴 · 원점 CPU ↔ GPU 4 자리 · `C1R`) 이 영수증대로인가 · `pack_sha256` (짝 같음 · 시드 다름) | README §2 · 등록 §3-1 |
| S2 | 더한 기술 관문 (등록 §3 ★ 줄 · 완결 구분 PASS 넷 · `npz_checked` · 재사용 결속 OK · `tool_pins_ok` · `check_scope: FULL` · `run_stamp_scope: THIS_RUN` · manifest 7 줄) 이 기록대로 통과했는가.  `adopted_tools` 지문이 리포 파일 (`55fb4ba53` 의 v0.7 · 동결 · 잠긴 생산자) 과 맞는가 | README §1 |
| S3 | 봉인 사본이 받은 67 파일 그대로인가 (`SHA256SUMS` 67/67) · 위생 (홈 경로 · 계정 · 서버 별칭 · 주소 · GPU UUID · 노드 이름) 0 인가 · `allowed_in` 한 줄이 맞는 처리인가 | README §3 · `docs/reviews/claims.json` |
| S4 | README §2 의 관찰 (Wave 1G 대비 줄어든 수송 차 · s202 f_AM 10c → 12c → 14c) 과 §4 처분 문구 (*"수송 관문은 두 시드 모두 통과했으나, 등록은 둘 다 GO 를 요구한다"* · 3D 결과 = 개발 자료) 가 판정 · 등록 §3-3 을 넘는가.  등록 §3-3 예시 문장 (*"3D 수송 τ² 의 격자 정련 = 14c 까지 두 시드 동시 충족 미확인"*) 을 쓰지 않은 이유가 맞는가 | README §2 · §4 · 등록 §3-3 |
| S5 | 처분 (멈춤 · 진단 지금 안 엶 · 상태 파일 보존) 이 등록 §3-3 '하지 않는 것' 과 맞는가 | README §4 |
| S6 | (열린 질문) 이 봉인에서 원장에 올릴 결함이 있는가 · 회수 · 평가 스크립트 (`docs/data/suyoung_3d_wave1h_12c14c_20261217/return_420783/w1h_eval_v07.sh` · `docs/data/suyoung_3d_wave1h_12c14c_20261217/return_420783/w1h_collect_v07.sh`) 에서 다음 웨이브 전에 고칠 곳 (제안만) | 전체 |

## 3. 돌릴 명령 (서버 없이 · 읽기만 · 예)

```bash
cd docs/data/suyoung_3d_wave1h_12c14c_20261217/return_420783 && sha256sum -c SHA256SUMS.txt | grep -c ': OK$'   # 기대 67
git show 55fb4ba53:scripts/suyoung_3d_wave1h.py | sha256sum                                                     # 기대 fcfa559f…
sha256sum scripts/suyoung_3d_wave1g.py scripts/suyoung_3d_am_benchmark.py scripts/suyoung_3d_stage4_dev.py scripts/additives.py
```

- 판정 · 숫자 재계산은 네 스크립트로 (JSON 만 읽음 · 새 런 없음).

## 4. 돌려받을 것

- 판정문 하나 (경로 = 아래 첫 프롬프트 · 아직 없는 파일) — 맨 위 결론 (GO / 조건부 GO / HOLD) · S1–S6 답 · 새 P1 · P2 · P3 (번호 · 근거 · 고칠 문장 제안) · 네가 돌린 명령.
- 증거 폴더 (경로 = 아래 첫 프롬프트 · 스크립트 · 출력 바이트 그대로).
- relay 꼴 Claude 인계 ZIP (`CODEX_W1H-SEAL-1217_review.zip`).

## 5. 지킬 것

- 서버 접속 · 잡 · 새 시뮬레이션 런 없음 · 문턱 · 정의 · 판정 · 숫자를 바꾸지 않는다 · 봉인 자료 · 동결 도구 · 잠긴 생산자 0 바이트 무변경.
- **열지 말 것 (제한 자료 · 검색 명령 안에서도 경로를 뺀다)**: Rint ② σ `verdict_results.json` · W_ad 23 런 ③ 판정 · 트랙 B 12-07 54 런 결과 (`docs/data/req03_trackb_pellet_20261207/`) · Stage 2B 결과 (`docs/reviews/coating_mpm_cluster_stage2b_20261203/results*`) · `docs/reviews/w_ad_req04_order_estimate_20261208.md`.
- 판정문 · 증거에 서버 주소 · 포트 · 계정 · 개인 경로 · 노드 이름 · 서버 별칭 · 개인 이름을 쓰지 않는다.
- HOLD = 보고 숫자나 판정이 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계).

## 끝. 첫 프롬프트 (1저자가 앱에 붙여넣는 것 · relay 스킬 §5-1 + §5-2 꼴 · `<PIN>` = 이 요청서를 담은 커밋 · Claude 가 채워 드린다)

### Codex 반박 창

```
너는 1저자의 GitHub 리포 yonghoon7153-source/Yonghoon-DEM-DFT 에서 일한다.
1. 처음 한 번, 새 폴더에 clone 한다 (줄끝을 바꾸지 않게 · 다음부터는 git fetch 로 받기만):
   git clone --config core.autocrlf=false https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT <폴더>
   git fetch origin claude/sdcp-dem-manuscript-si-pqwtv8
   그리고 claude/sdcp-dem-manuscript-si-pqwtv8 의 <PIN> 에서 네 가지 codex/review-w1h-seal-1217 을 만든다.
2. 시작 전에 CLAUDE.md 와 .claude/skills/relay/SKILL.md 를 읽는다. CLAUDE.md 가 앞선다.
3. 가지: Claude 작업 가지 = claude/sdcp-dem-manuscript-si-pqwtv8 (리뷰 핀 <PIN>) · 동결 가지 = claude/stoic-knuth-NObVQ (= d4c18ecea) · 최신 인계 = docs/handoff_to_subsession_20261217.md.
   이 가지들과 claude/stoic-knuth-NObVQ-backup · claude/rint2-seal-20261118 에는 쓰지 않는다. 네 가지에만 로컬 커밋하고, GitHub 에 push 하지 않는다.
   넘긴 커밋은 rebase · amend 로 고치지 않는다 (고칠 것은 새 커밋). 결과는 Claude 인계 ZIP 으로 만들고, 1저자가 Claude 세션에 올려 반입시킨다.
4. 리포는 공개다: 서버 주소 · 포트 · 계정 · 홈 경로 · 동료 이름 · 메일을 리포에 쓰지 않는다.
5. 계산 서버 (CPU 큐 · GPU) 에 접속하지 않고, 잡을 발사 · 취소하지 않는다. Rint σ (verdict_results.json) 를 열어 보지 않는다.
6. 답은 한국어로 짧게. 확인 안 된 것은 [미확인], 추정은 [추정] 으로 적는다.

할 일 = 봉인 반박 (반박 리뷰 · Codex 한 창). 요청서 docs/reviews/rebuttal_w1h_seal_request_20261217.md
(요청 ID W1H-SEAL-1217 · 리뷰 핀 = claude/sdcp-dem-manuscript-si-pqwtv8 의 <PIN>) 를 읽고,
요청자의 설명이 아니라 봉인 파일 · 등록 · 네가 직접 돌린 재계산으로 판정한다.
범위 = 요청서 §0 — ① 등록 평가 출력 (기계 SCIENTIFIC_HOLD · 수송 GO · 사유 s202:d_f_am) 을 봉인 파일로 다시 얻는가
② README 숫자 · 손 검산 · 봉인 방식 (67/67 · 위생 · claims.json allowed_in 한 줄) 이 맞는가
③ README §2 관찰 · §4 1저자 처분 문구가 판정 · 등록 §3-3 을 넘는가.
대상 = docs/data/suyoung_3d_wave1h_12c14c_20261217/ · 등록 = docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md ·
12c 재사용 짝 = docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783/ · 평가 도구 v0.7 = git show 55fb4ba53:scripts/suyoung_3d_wave1h.py.
지난 회차 판정문 docs/reviews/codex_review_w1h_v08_recheck_20261217.md 는 배경으로 읽어도 된다.
판정문 하나 = docs/reviews/codex_review_w1h_seal_20261217.md
  - 맨 위: 결론 (GO / 조건부 GO / HOLD) 과 그 범위
  - 요청서 S1–S6 답
  - 새 P1 · P2 · P3 (번호 · 근거 · 재현 명령 · 기대값과 실제값 · 고칠 문장 제안)
  - 닫힌 항목 · 닫지 않은 것 · 네가 돌린 명령
증거는 docs/reviews/codex_w1h_seal_evidence_20261217/ 에 바이트 그대로 둔다.
열지 말 것 = 요청서 §5 의 제한 자료 — 검색 명령 안에서 경로를 뺀다.
ZIP 이름 = CODEX_W1H-SEAL-1217_review.zip · 그 안 REVIEW.md 첫 줄 = [CODEX 독립 리뷰] W1H-SEAL-1217 — <판정> · 둘째 줄 = 요청: docs/reviews/rebuttal_w1h_seal_request_20261217.md.
근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
시작 전에 1저자에게 추론 강도를 묻는다. 요청서가 정한 범위만 본다.
HOLD = 보고 숫자나 판정이 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계로 적는다).
끝나면 네 가지에 커밋하고 Claude 인계 ZIP 을 만든다 — 반입할 커밋의 패치 (git format-patch <PIN>..codex/review-w1h-seal-1217) · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋).
그리고 1저자에게 ZIP 이름 · 판정 한 줄을 알린다.
```
