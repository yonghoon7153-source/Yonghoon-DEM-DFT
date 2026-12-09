# [agy 반박 교차검증 요청] MXB2-RES-1209 — 믹서 B2 다중 시드 n = 3 판독 결과 (ibb 잡 400600) 숫자 교차검증 · 범주 논리 · README 문장 대조 (2026-12-09)

- 요청 ID = `MXB2-RES-1209` · 받는 쪽 = agy 반박 창 (독립) · 숫자 교차검증 + 등록 대조.
- 리뷰 핀 = 핀 = 이 요청서가 든 커밋 (본 세션이 백업 가지에 올린 뒤 적음) · 가지 `claude/stoic-knuth-NObVQ-backup`.  핀 뒤에 바뀐 파일은 보지 않는다.
- **값은 이미 열렸다** (12-09 01:3x KST · 본 세션 · out.tgz 반입 직후) — 맹검 판독이 아니라 교차검증이다.  깃발 셋 (`--b2s3c na` · `--resumed-log rlc1` · `--count-rule observer`) 은 잡 400600 제출 전에 정했다고 README 머리가 적는다 (이 주장도 질문 8 에서 본다).
- HOLD = 보고 숫자나 주장 · 판정을 바꾸는 새 P1 만.  P2 · P3 = 알려진 한계.
- 개발 자료 (`DEVELOPMENT_DATA_ONLY`) · n = 3 시드 · 판독 블록 = agy MXB2-READ-1208 GO 판 (원장 `MXB2R-P201`–`P302` 는 알려진 한계로 열림).
- ⚠ **독립성 한정 (한 칸)**: 판독 블록 · 출력 · README · 우리 검산 = Claude 쪽.  다만 B2S3C 회수 기록의 리포 정제 사본 (`docs/reviews/agy_supp_20261206/04_mixer_b2/`) 은 agy 실무 보충 ZIP 으로 들어왔다 → 그 사본을 근거로 쓰는 칸 (질문 6 의 B2S3C) 은 같은 앱의 다른 창이 보는 교차검증이다.  판정문 그 칸에 이 한정을 적어 달라.  원장에는 agy 표지로 적는다 (Codex verified 아님).
- **열지 말 것** = Rint σ (verdict_results.json) · W_ad 23 런 재확정 ③ 판정 지표 · 다른 리뷰어의 판정문.  서버 묶음 (b2_report.tar.gz · b2_full_result.tar.gz · 덤프) 은 리포에 없다 — 그것이 필요한 칸은 [미확인] 으로 적는다.

---

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 (이 요청) | 닫지 않는 것 |
|---|---|
| 시드마다 C − U (군집 · 접촉) 를 팔 파일의 **프레임별 정수**에서 독립 재계산 (정확 분수 · 프레임 SD · 좌표 정밀도 범위) — readout.json · README §3 와 같은가 (질문 2) | 판독 블록 구현 · 시험 자체 (MXB2-READ-1208 = GO) — 원장 `MXB2R-P201`–`P302` 가 **이 출력의 숫자 · 범주 · 자격**을 바꿀 길이 있는지만 본다 (질문 9) · 닫지 않는다 |
| n = 3 평균 · 표준편차 (분모 2) · 95 % 대응 t 구간 (t 4.30265 · 정확 분위수 병기) (질문 3) | 혼합지수 M · 비행 상태 분류 (`fr.md` §1) · AM 자유 표면 피복 · 벽 접촉 · 지속 부착 (이 판독 밖 · 따로 보고) |
| 범주 논리 — 지표별 범주 · 두 방향 동시 판정 · README 의 "방향만 · 걸침 아님" 이 등록 (사전등록 원본 줄 33–49 · `ladder.md` §3) 과 맞는가 (질문 4) | 깃발 셋의 선택 자체 (1저자 결정) — 리뷰는 기록 순서와 그 선택이 결과에 걸린 정도만 본다 (질문 7 · 8) |
| 보조 n = 4 (개발 시드 32452843 + 세 시드 · df 3 · t 3.18245) (질문 5) | 사전등록 원본의 한글 깨짐 (`MXB2P-01` · 원본은 고치지 않는다) |
| 팔 자격 · 재개 팔 · B2S3C (나) · 관측 상별 수 (질문 6 · 7) | 사다리 0.20 · 0.31 · 0.50 (다음 단계 · 1저자 GO 전) |
| README 의 모든 숫자 · 주장 · 한정어 ↔ 등록 · 덧붙임 · 출력 (질문 10) | "코팅 효과" 해석 (쓰지 않는 말 · 사전등록 원본 줄 48) |

---

## 1. 볼 것 (핀에서)

- 결과 폴더 `docs/data/mixer_b2_readout_400600_20261209/`
  - `README.md` (§1 무결성 · §2 팔 자격 · §3 결과 · 판정 · §4 우리 검산 · §5 보조 n = 4 · §6 한정)
  - `out/` 8 파일 (`out/SHA256SUMS`) · `out.tgz` (50,140 B · sha256 3ad2134667f52bc19fe9254ec8ccc1c7b63f123fffa2ea3b577c02ee6ccdf9c8 · 안의 8 파일 = `out/` 와 바이트 같음 · 요청자 보고)
  - 팔 파일 `out/arms/*.json` — `frame_counts.columns` = step · cluster_count · contact_count · cluster_lo · cluster_hi · contact_lo · contact_hi · `frame_counts.rows` = 팔마다 100 줄 (step 4,418,784 … 7,683,408 = 134 … 233 번 × 32,976) · `denominator_se` · `counts` (observed · planned · registered) · `resume` (재개 셋) · `completion_log` (native · RLC-1) · `frames` · `kind` · `id_type_radius_sha256`
  - 집계 `docs/data/mixer_b2_readout_400600_20261209/out/readout.json` (`pairs` · `aggregate` · `rules` · `limitations`) · 영수증 `docs/data/mixer_b2_readout_400600_20261209/out/receipt.json` (`rules` · `attempt` · `started_unix` · `finished_unix` · `tool_sha256` · `observer_sha256` · 팔마다 `pointer_sha256`)
  - 우리 검산 `recompute_check.py` · 그 출력 `recompute_check_output.txt` (요청자 보고 · **네 검산은 이것을 쓰지 않는다**)
- 등록 · 규칙
  - 사전등록 원본 `docs/reviews/mixer_b2_multiseed_20261202/preregistration.md` (한글 깨짐 · `MXB2P-01`) · 읽기 사본 `docs/reviews/mixer_b2_multiseed_20261202/preregistration_redecoded_20261208.md` — **이 요청서의 "줄 번호" = 사본 왼쪽 열의 원본 줄 번호** (원본 줄 33–49 = 사본 파일 줄 44–60).  판정 문턱의 기호는 잃은 바이트에 있어 사본만으로 읽지 말고 `ladder.md` §3 원문으로 읽는다 (사본 머리).  쓰는 줄: 7 (관측기) · 8 (개발 시드) · 14 · 24–27 (계약 · 반환 무결 게이트 · 상별 수) · 33–35 (시드별 차 · 프레임을 n 에 넣지 않음) · 36–42 (확인 분석 · t · 문턱 · 범주 문구) · 43–44 (보조 n = 4) · 45–46 (비행 상태 · 따로) · 47–51 (명시 한정).
  - `docs/reviews/mixer_b2_prereg_20261124/ladder.md` §1 (공동으로 바뀌는 쌍) · §2 (지표 정의 · 피복은 별도 보조량) · §3 (프레임 · 반복 · 최소 효과 · 두 방향 동시 규칙 · 걸침 규칙)
  - 덧붙임 (재개) `docs/reviews/mixer_b2_multiseed_20261202/amendment_resume_draft_20261208.md` §3 (재개 팔 표지 · 프레임 출처 · 평가 창 안 재개 장 수 · NP 20 위상 한정) · §4 (겹침 대조) · §5 (판독 자격 · B2S3C (나) · 1저자 12-08 밤) · §6 (바뀌지 않는 것)
  - 재개 회수 `docs/data/mixer_b2_resume_return_20261208/README.md` (겹침 대조 표)
- 보조 n = 4 의 개발 시드 — `docs/reviews/mixer_b2_pair_return_20261124/b2_u_c_contacts.json` (exact_fraction_delta · 프레임 134–233 · 분율 단위) · 같은 폴더 `README.md` (같은 관측기 9 모듈 · 11-24 판독)
- 판독 블록 — `docs/reviews/mixer_b2_multiseed_20261202/readout_block/mixer_b2_readout.py` (receipt `tool_sha256` 와 같은 바이트 · `pair_metrics()` · `category()` · `aggregate()` · `eligibility()` · 박힌 회수 기록) · 같은 폴더 `README.md` · `block.txt`.  **범주 코드는 읽되, 네 숫자 검산에는 이 도구를 쓰지 않는다.**
- B2S3C 회수 기록 정제 사본 — `docs/reviews/agy_supp_20261206/04_mixer_b2/B2S3C_sanitized/collection_wyiax47k.json` (agy 실무 보충 ZIP · 독립성 한정)
- 관측기 승인 값 — `docs/data/mixer_e0_pilot_20261116_return/receipt.json` (observer_modules_sha256)
- 기록 순서 — 커밋 `49a86671b` (B2S3C (나) · 값 열람 0) · `ec759fc3d` (깃발 셋 · 잡 시작 기록) · `360b5ea3c` (MXB2-READ-1208 반입) · `c17f4bf30` (결과 반입 · README).  진행 기록 `docs/session_20260923_progress.md` 의 "12-09 01:20 KST (본) [믹서 B2 · n = 3 판독 시작]" 줄.
- 원장 `docs/reviews/findings.json` — `MXB2R-P201`–`P302` · `MXB2P-01` (열림) · NP 20 상별 분배 선례 `SELF-70`.

---

## 2. 질문

1. **무결성 · 신원.**  `out.tgz` sha256 = README §1 · `out/SHA256SUMS` 8/8 · tgz 안 8 파일 = `out/` 와 바이트 같음 · `receipt.json` 의 `tool_sha256` = 커밋된 판독 도구 · 관측기 9 모듈 sha256 = 승인 값 9/9 · 등록 관측기 (원본 줄 7 의 sha256) = 커밋된 `scripts/mixer_precal_observe.py` 의 sha256 인가.  README §1 의 자원 숫자 (223 s · 6 코어 · Python 3.10.20 · numpy 2.2.6 · scipy 1.15.3 · 시도 1) 가 receipt 와 같은가.

2. **시드별 C − U 독립 재계산** (네 코드 · 정수에서 · 정확 분수).
   - 팔마다 100 행 · step = 134…233 × 32,976 · 짝 (같은 시드 U · C) 안 step 같음 · 분모 99,158 · U/C 의 seed · ratio (0.1 · 1.0) · role · `id_type_radius_sha256` 같음.
   - 시드마다 군집 (`cluster_count`) · 접촉 (`contact_count`) 의 U % · C % · C − U (%p) · 정확 분수 — readout.json `pairs.*.metrics.*` (U_percent · C_percent · C_minus_U_percentage_points · exact_fraction_delta) · README §3 표 · "정확 분수" 줄과 같은가.
   - 프레임별 짝 차의 SD (분모 99 · `ladder.md` §3 "SD, 분모 n−1") · 좌표 정밀도 범위 (프레임마다 C 하한 − U 상한 · C 상한 − U 하한의 평균 · `*_lo` · `*_hi` 열) — readout.json `frame_sd_pp` · `precision_interval_pp` · README §6-1 의 "0.83–1.34 %p" 와 같은가.
   - 숫자 대조는 표로: 칸 · 우리 값 · 네 값 · 차이 · 허용폭 (정확 분수 = 차이 0 · 부동소수 칸 = 네가 정한 허용폭을 적는다).

3. **n = 3 구간.**  세 시드 값으로 평균 · 표준편차 (분모 2 · 원본 줄 38 `ddof = 1`) · 95 % 대응 t 구간 (t 4.30265 · 원본 줄 38) 과 정확 분위수 구간 (t(0.975, 2) = 4.3026527…) — readout.json `aggregate.metrics` (seed_values_pp · seed_mean_pp · seed_sd_pp · ci95_pp · ci95_exact_t_pp) 와 README §3 (군집 −1.753 · 0.059 · [−1.899, −1.607] / 접촉 +4.138 · 0.094 · [+3.903, +4.372]) 이 같은가 · "정확 t 로도 소수 여섯째 자리까지 같다" 가 맞는가.

4. **범주 논리 (등록 대조).**  등록 = `ladder.md` §3 원문 (깨지지 않음) *"군집 구간 상단 ≤−0.020, AM 접촉 구간 하단 ≥+0.020을 동시에 만족하면 두 방향에서 실질 변화를 뒷받침한다. 부호가 거꾸로면 그대로 표시하고, 구간이 기준에 걸치면 자료가 구분하기 어렵다고 기록한다."* + 사전등록 원본 줄 40–42 — 사본 그대로 (▯ = 잃은 바이트 · 채우지 않음):

     ```text
     P  40 |      - `SE 군집 ▯(se_frac_in_clusters)`: 95% CI ▯단 **`▯.0%p`**
     P  41 |      - `AM ▯간 ▯촉 ▯(se_attached_any_frac)`: 95% CI ▯단 **`▯+2.0%p`**
     P  42 |      - ▯조건▯시 충족▯면 ▯질 ▯인, 0▯ 배제▯나 `2.0%p` 문턱▯걸리▯"방향 ▯치 · ▯계 2%p 문턱 미확▯경계 걸침)"▯로 ▯명 기록, 0▯함▯거▯면 그▯보고▯다.
     ```

   README §3 은 줄 42 를 *"방향 일치 · 설계 2%p 문턱 미확인"* 으로 옮겼다 — 잃은 바이트를 채운 읽기다.  그 읽기가 남은 글자 · `ladder.md` §3 과 맞는지도 본다.
   - (가) 도구 `category()` 의 네 범주 (practical · direction_only · includes_zero · opposite) 와 `both_practical_directions` 가 이 규칙을 정확히 옮겼는가.  특히 `direction_only` 는 "−2.0 에 걸침" (하단 < −2.0 < 상단 < 0) 과 "구간 전체가 −2.0 과 0 사이" 를 가르지 않는다.
   - (나) 이번 군집 구간 [−1.899, −1.607] 은 둘째 꼴이다.  등록 문장 셋 (실질 · 경계 걸침 · 0 포함) 가운데 어디에 드는가.  등록이 이 꼴에 따로 이름을 붙이지 않았다면, README §3 판정 줄 (*"문턱에 걸친 것이 아니라, 이 세 시드에서 군집 감소의 크기는 2 %p 보다 작다"*) 이 등록 밖의 새 판정 (예: "2 %p 보다 작다" 는 결론) 을 만드는가, 관측값의 기술로 남는가.  README §3 이 등록 문구에서 "(경계 걸침)" 을 빼고 옮긴 것이 맞는가.
   - (다) README 는 지표마다 "실질" (접촉) · "방향 일치" (군집) 를 붙이고, 접촉에 *"설계 실질 변화를 뒷받침한다"* 를 쓴다.  등록의 "실질" 은 두 조건 동시 충족의 말이다 — 한 지표에만 그 말을 쓰는 것이 등록 문구 안인가.  등록 판정 한 줄 (두 방향 동시 = 성립 안 함) 과 지표별 기술을 어떻게 나눠 적어야 하는가.
   - (라) 이 판정이 t 값 (4.30265 ↔ 정확 분위수) · 반올림 · 부동소수 경계에 기대지 않는가 (구간 끝과 ±2.0 의 거리 · `boundary_within_1e9` 둘 다 거짓 = README §6-8 · 원장 `MXB2R-P301` 의 플래그 결함이 여기 닿지 않는가).

5. **보조 n = 4** (원본 줄 43–44 · df 3 · t 3.18245).  개발 시드 값 (`b2_u_c_contacts.json` 의 exact_fraction_delta) + 세 시드로 README §5 표 (군집 −1.768 [−1.859, −1.677] · 접촉 +4.104 [+3.942, +4.267]) 를 다시 셈.  합치는 것이 맞는가 — 개발 시드가 같은 지표 정의 · 같은 100 장 (134–233) · 같은 분모 · 같은 관측기 9 모듈로 읽혔는가 (11-24 README · JSON 의 `bins`) · 확인 분석에 넣지 않고 따로 보고했는가 (원본 줄 37 · 44) · README §5 의 *"같은 결론이다"* 가 보조 분석으로 확인 판정을 대신하는 말이 아닌가.

6. **팔 자격 · 재개 팔 · B2S3C.**  README §2 표 · §6-4 · §6-5 · §6-6 을 덧붙임 §3–§5 · 재개 회수 README 와 대조.
   - 재개 셋 (B2S3U · B2S4U · B2S4C) 의 체크포인트 step · 원 잡 장 + 재개 잡 장 · 평가 창 134–233 안 재개 잡 장 (덧붙임 §3 = 21 · 15 · 27) · t₀ (34 번) = 원 잡 — 팔 파일 `resume` · `frames` 와 같은가.  재개 셋의 로그 규칙 (`completion_log` = RLC-1 · MATCH_RLC1) 이 README §6-4 *"등록된 fresh 로그 계약이 아니다"* 와 맞는가.
   - 재개 회수 README 의 겹침 대조 (겹친 장 모두 다름) 와 README §6-4 *"끊김 없는 런과 같은 실현이 아니다"* 가 맞물리는가 · README 가 그 근거를 가리켜야 하는가.
   - 덧붙임 §3 의 한정 *"회전 메시 위상이 재개 뒤 이어지는 것은 NP 1 에서만 실측 · NP 20 B2 덱에서는 따로 재지 않음"* 이 README §6 한정 목록에 없다 — 빠진 것인가.
   - README §6-6 *"재개 여부에 따라 값이 갈리는지는 시험하지 않았다"* 가 자료 (종류마다 1–2 팔) 로 보아 맞는 크기의 말인가.
   - B2S3C (나) — 근거 = 도구에 박힌 회수 기록 (receipt `profile_label` = embedded · w9 RECOVERY_ONLY · post_runtime_matches true · `eligibility()` 의 B2S3C 가지) ↔ 리포 정제 사본 `collection_wyiax47k.json`.  둘이 같은 뜻인가 · `docs/data/mixer_b2_readout_400600_20261209/out/arms/B2S3C.json` 에는 w9 칸이 없다 · receipt 의 `pointer_sha256` 이 무엇의 해시인지 (도구 코드로) · README §6-5 를 무엇으로 뒷받침하는지 근거 표지로 적는다 (정제 사본 = agy 실무가 넣은 것 · 독립성 한정).

7. **관측 상별 수 · `--count-rule observer`.**  팔 파일 `counts`: 시드 15485863 = AM_P 134 · AM_S 708 (등록 수와 같음) · 86028121 = 132 · 710 · 104395301 = 131 · 711 (짝 안 같음) — README §2 표와 같은가 · SE 99,158 · AM 합 842 가 모든 팔에서 같은가 (`insertion_reports`).  세 수 (99,158 · 134 · 708) 는 원본 줄 14 (팔 계약) 와 줄 27 (반환 무결 게이트) 에 적혀 있다.  줄 27 사본 그대로 (▯ = 잃은 바이트 · 채우지 않음):

     ```text
     P  27 | - `34`▯기▯ + `134▯33`▯`100`▯`101`▯서 `(id, type, radius)` ▯ ▯시 ▯전 불▯(`SE = 99,158`, `AM_P = 134`, `AM_S = 708`). 결손·불일▯ 미결 처리▯며 ▯당 ▯드 짝을 ▯계▯서 ▯의 ▯체하▯ ▯는▯
     ```

   남은 글자로 보아 결손 · 불일치를 미결로 처리하는 게이트에 세 수가 들어 있다 [추론 · 네가 사본으로 판단].
   - (가) `--count-rule registered3` 였다면 두 시드가 TECH 로 빠져 n = 3 이 서지 않았다는 README §2 의 말이 도구 `eligibility()` 와 맞는가.
   - (나) 이 결과가 count-rule 결정에 걸려 있다는 것을 README 가 충분히 드러내는가 (판정 줄 · §6 한정 목록에 없음) · 상별 갈림이 NP 20 의 insert/pack 분배 (`SELF-70` 선례) 로 설명된다는 것이 기록에 있는가 [추론이면 추론으로].
   - (다) 이 칸을 지키는 것은 질문 8 의 기록 순서뿐인가.

8. **결과 전 결정의 기록 순서.**  README 머리의 *"1저자 깃발 … 잡 400600 제출 전"* · *"값을 처음 연 때 12-09 01:3x KST"* 를 git 기록과 출력으로 확인: 커밋 `49a86671b` (12-08 14:54 UTC · B2S3C (나)) · `ec759fc3d` (16:21:29 UTC · 깃발 셋 · 잡 시작 기록) · `c17f4bf30` (16:50:18 UTC · 결과 반입) · receipt `started_unix` · `finished_unix` · `attempt` = 1 · `rules`.  깃발이 잡 인자로 receipt 에 박혀 있다는 것이 "결과 전" 의 근거로 충분한가 · 다른 시도 (먼저 돌려 본 판독) 의 흔적이 리포에서 보이는 범위에 있는가.

9. **원장 `MXB2R-P201`–`P302` 와 이 출력.**  다섯 알려진 한계 (in.mixer 물리 되읽기 생략 · RLC-1 끝 조각 · USER 위생 · boundary 플래그 · 운영 경계) 가운데 이번 실제 출력의 숫자 · 범주 · 자격을 바꿀 길이 있는가 (출력 기준 · 닫지는 않는다).  출력 8 파일에 서버 경로 · 계정 · 사용자 이름 · 홈 경로가 없는가.

10. **README 문장 전수 대조.**  README §1–§6 의 문장마다 (숫자 · 주장 · 한정어) 근거 (출력 칸 · 등록 줄 · 덧붙임 §) 를 대고 맞음 / 고칠 것 / 근거 없음 표를 만든다.  특히:
    - "방향만 · 걸침 아님" (§3) — 질문 4.
    - 공동 개입 (§6-2 ↔ 원본 줄 48 · `ladder.md` §1 *"각 수준에서 SE–AM과 AM–AM의 쌍 입력이 함께 변한다"* · 벽 입력 γ_W/γ_SE 는 고정이지만 결합 규칙에 따라 AM–벽 쌍도 바뀌는가 · 11-24 README 의 "벽 한정").
    - 순간 접촉 ↔ 피복 (§6-3 ↔ 원본 줄 49 · `ladder.md` §2 "AM 자유 표면 피복 = 별도 보조량").
    - 두 지표가 겹친다 (§3 각주 ↔ 원본 줄 50).
    - 좌표 · 반경 범위 ≠ 시드 불확실성 (원본 줄 51) — readout.json `limitations` 에는 있고 README §6 에는 없다.
    - 프레임을 표본 수에 넣지 않음 (§6-1 ↔ 원본 줄 35 · `ladder.md` §3 끝 문장).
    - 재개 팔 (§6-4 · §6-6) · 관측 상별 수 (§2) — 질문 6 · 7.
    - 비행 상태 · M 이 이 판독에 없음 (§6-7 ↔ 원본 줄 45–46 · readout.json `not_in_this_readout`).

---

## 3. 재현 명령 (로컬 · 서버 접속 없음)

```bash
git fetch origin claude/stoic-knuth-NObVQ-backup
git checkout <리뷰핀>
D=docs/data/mixer_b2_readout_400600_20261209
sha256sum $D/out.tgz                                  # README §1 값
( cd $D/out && sha256sum -c SHA256SUMS )              # 8/8 OK
tar -tvzf $D/out.tgz                                  # 일반 파일 8 · 절대 경로 · .. · 링크 없음
python3 -I $D/recompute_check.py $D/out docs/reviews/mixer_b2_pair_return_20261124/b2_u_c_contacts.json
#   우리 검산 — 기대 = recompute_check_output.txt 와 같음 · PROBLEMS: none (요청자 보고 · python 3.11.18 재실행 같음)
#   네 검산은 이 스크립트 · 판독 도구를 쓰지 않는다: out/arms/*.json 의 정수에서 새로 짠 스크립트와 그 출력을 증거 폴더에 둔다
git log --format='%h %ad %s' --date=iso 49a86671b^..c17f4bf30 -- docs/session_20260923_progress.md docs/data/mixer_b2_readout_400600_20261209
```

- 근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
- 값 열람 범위를 판정문에 적는다 (무엇을 열었고 무엇을 안 열었나).

---

## 4. 판정문 · 증거 · ZIP

- 판정문 = docs/reviews 폴더의 파일 이름 agy_review_mxb2_res_20261209.md (아직 없음) — 맨 위: 결론 (GO / 조건부 GO / HOLD) 과 범위 · 독립성 한정 (B2S3C 칸) · 새 P1 · P2 · P3 (번호 · 반례 · 재현 명령 · 기대 · 실제) · 숫자 대조 표 (칸 · 우리 값 · 네 값 · 차이 · 허용폭) · 질문마다 답 · README 문장 표 (질문 10) · 닫힌 것 · 닫지 않은 것 · 돌린 명령.
- 증거 = docs/reviews 폴더의 폴더 이름 agy_mxb2_res_evidence_20261209 (아직 없음 · 바이트 그대로 · 네 검산 스크립트 + 출력).
- ZIP = `AGY_MXB2-RES-1209_review.zip` · 안 `REVIEW.md` 첫 줄 = `[AGY 독립 리뷰] MXB2-RES-1209 — <판정>` · 둘째 줄 = `요청: docs/reviews/agy_mxb2_res_request_20261209.md` · 셋째 줄 = 독립성 한정 (B2S3C 정제 사본 = agy 실무 보충 ZIP).
- 끝나면 네 가지에 커밋 → Claude 인계 ZIP (반입할 커밋의 패치 · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋)) → 1저자에게 ZIP 이름 · 판정 한 줄.

---

## 5. 붙여 넣을 프롬프트 (relay §5-1 + §5-2 + §5-4 · `<리뷰핀>` = 본 세션이 백업 가지에 올린 뒤 채움)

```
너는 1저자 (용훈) 의 GitHub 리포 yonghoon7153-source/Yonghoon-DEM-DFT 에서 일한다.
1. 처음 한 번, 새 폴더에 clone 한다 (줄끝을 바꾸지 않게 · 다음부터는 git fetch 로 받기만):
   git clone --config core.autocrlf=false https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT <폴더>
   그리고 claude/stoic-knuth-NObVQ-backup 의 <리뷰핀> 에서 네 가지 agy/review-mxb2res-1209 를 만든다.
2. 시작 전에 CLAUDE.md 와 .claude/skills/relay/SKILL.md 를 읽는다. CLAUDE.md 가 앞선다.
3. 가지: Claude 작업 가지 = claude/stoic-knuth-NObVQ-backup (리뷰 핀이 있는 곳) · 본 가지 = claude/stoic-knuth-NObVQ · 최신 인계 = docs/handoff_return_to_stoic_knuth_20261208.md.
   이 가지들과 claude/rint2-seal-20261118 에는 쓰지 않는다. 네 가지에만 로컬 커밋하고, GitHub 에 push 하지 않는다.
   넘긴 커밋은 rebase · amend 로 고치지 않는다 (고칠 것은 새 커밋).  결과는 Claude 인계 ZIP 으로 만들고, 1저자가 Claude 세션에 올려 반입시킨다.
4. 리포는 공개다: 서버 주소 · 포트 · 계정 · 홈 경로 · 동료 이름 · 메일을 리포에 쓰지 않는다.
5. 서버 (kgy · gabia · ibb) 에 접속하지 않고, 잡을 발사 · 취소하지 않는다. Rint σ (verdict_results.json) 를 열어 보지 않는다.
6. 답은 한국어로 짧게. 확인 안 된 것은 [미확인], 추정은 [추정] 으로 적는다.

할 일 = 반박 리뷰 + 실무 교차검증. 요청서 docs/reviews/agy_mxb2_res_request_20261209.md (리뷰 핀 = claude/stoic-knuth-NObVQ-backup 의 <리뷰핀>) 를 읽고,
고친 사람의 설명이 아니라 diff · 시험 출력 · 네가 직접 만든 작은 반례로 판정한다.
믹서 B2 n = 3 판독 값은 이미 열렸다 (12-09) — 맹검 판독이 아니라 숫자 교차검증이다.
요청서의 계산 · 판독을 같은 입력 (docs/data/mixer_b2_readout_400600_20261209/out/arms/*.json 의 프레임별 정수) 으로 네가 독립으로 다시 해서,
숫자가 같은지 표로 보고한다 (칸 · 우리 값 · 네 값 · 차이 · 허용폭). 다르면 어디서 갈렸는지 줄 단위로 찾는다.
우리 검산 스크립트 (recompute_check.py) 와 판독 도구 (mixer_b2_readout.py) 는 네 숫자 검산에 쓰지 않는다.
판정문 하나 = docs/reviews/agy_review_mxb2_res_20261209.md
  - 맨 위: 결론 (GO / 조건부 GO / HOLD) 과 그 범위
  - 새 P1 · P2 · P3 (번호 · 반례 · 재현 명령 · 기대값과 실제값)
  - 닫힌 항목 · 닫지 않은 것 · 네가 돌린 명령
증거는 docs/reviews/agy_mxb2_res_evidence_20261209/ 에 바이트 그대로 둔다.
다른 리뷰어의 판정문이 리포에 있어도 열어 보지 않는다.
ZIP 이름 = AGY_MXB2-RES-1209_review.zip · 그 안 REVIEW.md 첫 줄 = [AGY 독립 리뷰] MXB2-RES-1209 — <판정> · 둘째 줄 = 요청: docs/reviews/agy_mxb2_res_request_20261209.md.
근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
시작 전에 1저자에게 추론 강도를 묻는다. '좁은 재확인' 이면 요청서가 정한 범위만 본다.
HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계로 적는다).
끝나면 네 가지에 커밋하고 Claude 인계 ZIP 을 만든다 — 반입할 커밋의 패치 (git format-patch <리뷰핀>..agy/review-mxb2res-1209) · stable patch-id · 바꾼 파일 사본 · sha256 목록 · 쪽지 (바탕 커밋 · 가지 · 반입할 커밋).
그리고 1저자에게 ZIP 이름 · 판정 한 줄을 알린다.
```
