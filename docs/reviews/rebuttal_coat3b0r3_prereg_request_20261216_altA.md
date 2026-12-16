# 반박 리뷰 요청 (Codex · agy 두 창) — 코팅 3B-0 r3 결과 전 등록 초안 (COAT3B0R3-PREREG-1216)

- 리뷰 핀 = 이 요청서를 담은 커밋 — sha 는 프롬프트에 적음 (가지 claude/stoic-knuth-NObVQ-backup).
- **요청 ID** = COAT3B0R3-PREREG-1216.
- **대상**:
  1. 등록 초안 `docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md` (결과 0 건 · 1저자 비준 전).
  2. C-0 진단 회수 `docs/data/coating_stage3b0_c0_diag_20261215/README.md` 와 같은 폴더의 `return_412184/` (개발 자료 · 판정 아님 · 잡 412184 · 반입 커밋 `c519ab7f0`).
- **읽기만 (바꾸지 않음)**: 처분 계획 `docs/reviews/coating_3b0r2_hold_disposition_plan_20261215.md` (1저자 12-15 Q1–Q7) · C-0 도구 README `docs/reviews/coating_stage3b0_c0_diag_20261215/README.md` · r2 등록 `docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md` (v3.2) · r2 회수 `docs/data/coating_stage3b0_r2_20261214/README.md` · 동결 코드 — 잠긴 3A `scripts/coating_mpm_stage3a.py` (sha256 `4a06dcd7…`) · 3B `scripts/coating_mpm_stage3b.py` (sha256 `b31cb64b…`) · r2 모듈 겸 평가기 `scripts/coating_mpm_stage3b_r2.py` (sha256 `ab689901…`) · C-0 드라이버 `scripts/coating_mpm_stage3b0_c0_diag.py` (sha256 `d3bd6ced…`) — 넷 모두 C-0 요약 `code_sha256` 의 값과 같다 [우리 확인 · 12-16].
- **배경 (읽어도 됨)**: r2 HOLD 두 판정 `docs/reviews/codex_review_coat3b0r2_hold_20261214.md` · `docs/reviews/agy_review_coating3b0r2_hold_20261214.md` · 대조표 `docs/reviews/rebuttal_compare_coat3b0r2_20261214.md` · Stage 2B 기록 `docs/reviews/coating_mpm_cluster_stage2b_20261203/preregistration.md` (s303 이 다른 조건으로 돈 곳 · 초안 §8-13).
- **지금 상황**: r2 = `3B0_R2_HOLD` (다시 채점 없음 · HOLD 봉인 절차는 따로).  C-0 회수 12-16 — 미리 정한 규칙 = `C2_CONDITION_MET` · D0 = r2 와 비트 같음.  1저자 12-16 *"r3 등록도 권고대로 진행해"*.  r3 = 결과 0 건 · s303 을 r2 경로로 돈 런 0 건 · r3 도구 · 실행기는 아직 없다 (등록 비준 뒤 · 시험 먼저).  그래서 이 리뷰는 **설계 · 판정 규칙 · 공개의 정직성**을 본다 — 코드 리뷰가 아니다.
- **반박 창** = Codex 반박 · agy 반박 두 창에 같은 요청서를 보낸다.
  - 이번 회차의 다른 창 판정문은 리포에 있어도 열어 보지 않는다 (독립).  r2 HOLD 회차의 지난 판정문은 배경으로 읽어도 된다.
  - agy 판정에는 Antigravity 표지를 단다 (Codex verified 아님).  두 판정은 본 세션이 대조표로 정리한다.
- **표지 (그대로)**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R3-LC1` (제안) · "r2 · 진단 결과를 본 뒤의 설계 결정 (사후 개정)" · "S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정".

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 (이 리뷰) | 닫지 않는 것 |
|---|---|
| 초안의 판정식 (L-A · NEG · C · TECH) 이 코드 · 계획과 맞는가 · 빠진 실패 길이 있는가 | r3 도구 · 실행기 코드 (아직 없음 · 다음 회차) |
| 초안이 내세우는 보장 (아래 §1-1 의 G1–G9) 이 작은 반례로 깨지는가 · 깨지면 그 문장을 어디까지 줄여야 하나 | r3 런 · 결과 · 발사 (1저자) |
| 결과 전 다섯 (a)–(e) 의 권고가 진단 전 계획 · r2 문면을 따른다는 주장이 맞는가 · 공개 (초안 §4-f · §8-13) 가 충분한가 | r2 다시 채점 · r2 HOLD 봉인 · 문턱 완화 (하지 않는다) |
| 초안의 숫자 (걸음 · 비용 · 배수 · 진단 칸) 가 리포 자료에서 다시 나오는가 · `[추정]` · `[진단]` 표지가 제자리인가 | 3B-1 r3 등록 · 시드 모집단 판정 (3B-0 r3 판정 뒤) · 원장 상태 (반입 뒤 본 세션) |

## 1. 보아 줄 것

### 1-1. 초안의 보장과 반례 — 보장마다 작은 반례를 만들어 깨 본다

| # | 초안의 보장 | 깨 볼 반례 (예 · 이것만은 아님) | 초안 자리 |
|---|---|---|---|
| G1 | L-A 는 상한 위의 양수를 놓치지 않는다 (걸음별 = 날 투영 · 합계 = 네 투영) | ① 걸음마다 상한 아래로 잘게 나눈 주입 (합계도 상한 아래) ② 같은 날 투영 안에서 한 마디의 주입이 다른 마디의 소산보다 작아 순 (net) 값이 음수인 걸음 ③ 날 밖 세 투영 (SE–SE · 첫 AM · 둘째 AM) 의 주입 — §8-7 의 한정이 이것을 정확히 말하나 | §5-1 · §8-7 |
| G2 | 상수는 새로 만들지 않았고 이번 값에 맞추지 않았다 (1e-12 · e_ref · E_scale) | e_ref (`max_w_b` 기준 · `_verify_finite_gl` L2224) 와 E_scale (코어 `e_scale` · L939 · 걸음 잔차 분모 L1478) 은 다른 양이다 — 초안이 둘을 맞는 자리에 썼나 · 상한이 관측값보다 적어도 약 5.4e4 배 (걸음별 · C-0 의 가장 큰 한 건) · 1.1e5 배 (합계 · C-0) 위라는 것이 어떤 크기의 실제 주입을 통과시키나 | §1 · §5-1 L-2 · L-3 |
| G3 | 교차 검사 (관측 합 == 코어 `sum_pos_blade` · 비트) 가 걸음별 기록을 묶는다 | 합은 같은데 두 걸음의 값이 맞바뀐 기록 · 코어와 같은 함수를 쓰는 결함 — §8-8 의 한정이 충분한가 | §5-1 L-4 · §8-8 |
| G4 | C 의 시간 · 격자 관문 칸은 모두 s303 이고 그 칸의 값은 아무도 보지 않았다 | s303 이 Stage 2B 에서 다른 조건으로 돈 사실 (§8-13) 이 '결과 전' 주장을 얼마나 깎나 · R7 · R8 · L 관문의 이미 본 몫 · 진단 · r2 · v2.3 영수증이 r3 판정에 새어 드는 길 | 머리 · §3 · §5-0 · §8-12 · §8-13 |
| G5 | C-2 채택은 미리 정한 규칙 (Q4) 의 결과 그대로다 | 규칙 식 (\|P48 − P36\| / \|P48\| ≤ 0.05 + 1e-12) · 입력 칸 (r2 `S3B0R2_C36_MU50_DT36H_S202` · C-0 D4) · D0 비트 재생 조건 · 0.017657137198566163 을 다시 얻을 수 있나 | C-0 README §2-2 · 초안 §1 |
| G6 | 시간 × 격자 교차 설계가 사다리의 시간 오차를 막는다 | 시간쌍은 모두 통과하는데 ν 고정 사다리 칸 사이 물리 dt 차가 GC-1 을 통과 또는 실패시키는 세 점 · 48c 시간쌍 없음 · b-1 에서 P_bar_W 24c 쌍이 보고뿐인 틈 | §4-b · §5-3 · §8-5 · §8-6 |
| G7 | GC-1 · 시간쌍 판정식은 r2 코드 그대로다 | 등호 · 허용 (GC-1 = 덧붙임 없음 · 시간쌍 = +1e-12) · 0 분모 · 비유한 · ≤ 0 · ldexp 크기 조정 · R 의 \|d2\| ≤ 1e-30 처리에서 초안 문장과 코드가 다른 곳 · GC-1 꼴은 통과하나 수렴하지 않는 세 점 (예: d1_rel 14.9 % · R 큰 값) 을 §8-4 가 정직하게 말하나 | §5-3 · §8-4 · §9 |
| G8 | TECH 는 PASS 가 될 수 없고, TECH 재실행은 결과 고르기가 아니다 | TECH 를 `GATE_FAIL` 로 잘못 나누는 경우 (또는 반대) · 부분 영수증 · 환경이 바뀐 재실행 · `TIME_LIMIT` 팔을 한도를 늘려 다시 돌리는 것이 고르기가 되는 경우 | §5-0 · §6 |
| G9 | 비용 어림 (R9 ≈ 20.3 h · × 1.5 = 30.50 h ≤ 36 h) 과 벽시계 | 걸음당 2 배 흔들림 (같은 18c 칸 58.63 ↔ 123.88 ms) · PINCH + DWELL 걸음당을 네 단계에 곱한 가정 | §3 · §9 |

### 1-2. 결과 전 다섯 · 공개 · 숫자

| # | 질문 | 초안 자리 |
|---|---|---|
| Q1 | 다섯 (a)–(e) 마다 '진단 전 계획 · r2 문면을 따른다' 는 주장이 맞나 — 계획 문면과 커밋 시각 (`658818e74` · `4d88d1f3b` ↔ C-0 발사 12-15 21:01 KST 무렵 · 회수 `c519ab7f0`) 으로 확인 | §4 머리 · §4-a – §4-e |
| Q2 | (b) 의 네 읽기 (b-1 – b-4) 가운데 계획에 가장 가까운 것은 무엇인가 · *"C-1 + 48c"* 를 문자 그대로 읽는 b-4 가 더 맞다는 논거가 있나 (b-4 는 s202 에서 18c P_bar_W 시간쌍 6.32 % 로 거짓) | §4-b |
| Q3 | (a) · (b) · (c) 권고가 모두 s202 통과 쪽이라는 공개 (§4-f) 와 '더 엄격한 안의 값 = 의무 보고' 로 충분한가 · 결과 전에 더 해야 할 것이 있나 | §4-f · §5-4 |
| Q4 | §8 (말하지 않는 것) · §9 (위험) 에 빠진 것 · 지나친 것 | §8 · §9 |
| Q5 | 초안의 숫자 (§3 걸음 · 비용 · §4 진단 칸 · §1 배수 · §9) 가 아래 §2 명령과 리포 영수증으로 다시 나오는가 | §11 |

## 2. 돌릴 명령 (읽기만 · 서버 없이 · 리포 루트에서)

```bash
# C-0 회수 묶음 — 세 명령 모두 출력만 한다 (파일을 쓰지 않음)
(cd docs/data/coating_stage3b0_c0_diag_20261215/return_412184 && sha256sum -c SHA256SUMS.txt)
python3 -I scripts/coating_mpm_stage3b0_c0_diag.py --verify-out --out docs/data/coating_stage3b0_c0_diag_20261215/return_412184 --arm-set with_d4
python3 -I scripts/coating_mpm_stage3b0_c0_diag.py --evaluate-only --out docs/data/coating_stage3b0_c0_diag_20261215/return_412184 --arm-set with_d4
python3 -I scripts/coating_mpm_stage3b0_c0_diag.py --read-dry-bench docs/data/coating_stage3b0_c0_diag_20261215/return_412184/c0d_dry_bench.json
# 동결 코드 지문
sha256sum scripts/coating_mpm_stage3a.py scripts/coating_mpm_stage3b.py scripts/coating_mpm_stage3b_r2.py scripts/coating_mpm_impact_pilot.py scripts/coating_mpm_stage3b0_c0_diag.py
# 계획 문면 · C-0 도구 · 회수 시각
git log --format='%h %ad %s' --date=iso -- docs/reviews/coating_3b0r2_hold_disposition_plan_20261215.md docs/reviews/coating_stage3b0_c0_diag_20261215/README.md docs/data/coating_stage3b0_c0_diag_20261215/README.md
# 초안 §4 의 s202 진단 칸 · §3 걸음 (순수 함수 호출 · 새 런 0)
python3 -I -c "
import sys, json; sys.path.insert(0, 'scripts')
import coating_mpm_stage3b_r2 as r2
s = json.load(open('docs/data/coating_stage3b0_c0_diag_20261215/return_412184/c0_diag_summary.json'))
c = {(r['cells'], r['nu_exact']): r for r in s['table_s202'] if r['id'] != 'S3B0R2_C18_MU50_DT36_S202'}
for q, lad in (('P_bar_W', (18, 24, 36)), ('P_bar_W', (24, 36, 48)), ('P_dwell', (18, 24, 36)), ('P_dwell', (24, 36, 48)), ('P_bar_W_half', (24, 36, 48)), ('P_bar_W_double', (24, 36, 48))):
    g = r2._eval_gc1_scale_invariant(*[c[(k, '1/2')][q] for k in lad])
    print(q, lad, g['pass'], round(g['d1_rel'], 6), round(g['d2_rel'], 6), round(g['R'], 4))
for dt in (2.995156021972744e-04, 1.497578010986372e-04, 2.246367016479558e-04, 1.123183508239779e-04, 7.48789005493186e-05):
    print(dt, sum(p[1] for p in r2.build_stage3b_r2_phases(dt)))
"
```

- 요청자 환경 = Python 3.11.18 · NumPy 2.4.6 (컨테이너).  위 명령은 저장된 값의 산술 · 순수 함수라 판의 영향을 거의 받지 않는다 [추정 · C-0 README §2 · §5-3].
- 요청자가 돌린 결과 (요청자 보고 · 12-16): `sha256sum -c` 11 줄 OK · `--verify-out` `pass: true` · `--evaluate-only` 출력 = 요약 `c0_diag_summary.json` 의 평가 칸 29 개와 같음 (`q4_rule.outcome` = `C2_CONDITION_MET`) · `--read-dry-bench` = `OK_D4_IN` · 마지막 명령:
  - `P_bar_W (18, 24, 36) False 0.020357 0.121017 0.1682` · `P_bar_W (24, 36, 48) True 0.123154 0.017657 6.9747`
  - `P_dwell (18, 24, 36) True 0.001705 0.007296 0.2337` · `P_dwell (24, 36, 48) False 0.007572 0.03778 0.2004`
  - `P_bar_W_half (24, 36, 48) True 0.132468 0.015782 8.3936` · `P_bar_W_double (24, 36, 48) False 0.142231 0.095336 1.4919`
  - 걸음 = 52,660 · 105,319 · 70,213 · 140,425 · 210,635 (dt 다섯 · 초안 §3 의 아홉 팔이 이 다섯 dt 를 나눠 쓴다).
- 초안의 비용 숫자는 팔 영수증의 `ms_per_step` · `elapsed_s` (C-0 · r2) 와 계획 §8 에서 나왔다 — 같은 값을 다시 얻는 데 서버는 필요 없다.

## 3. 지킬 것

- 서버에 접속하지 않는다 · 잡을 내거나 취소하지 않는다 · 새 시뮬레이션 런 없음 (산술 · 순수 함수 호출 · 작은 합성 반례만).
- 문턱 · 정의 · 판정 · 숫자를 바꾸지 않는다.  동결 코드 · 회수 원자료 · r2 판정은 0 바이트 무변경.
- 열지 말 것 (제한 자료): Rint ② σ `verdict_results.json` · W_ad 23 런 ③ 판정 · 트랙 B 12-07 54 런 결과 · `docs/reviews/w_ad_req04_order_estimate_20261208.md`.
- (이번에 덧붙임) Wave 1H 14c 결과 — W1H 등록 `docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md` §8-A A-1 의 결과 전 열람 경계 (지금은 리포 밖).
- 판정문 · 증거에 서버 주소 · 포트 · 계정 · 개인 경로 · 노드 이름 · 서버 별칭 · 개인 이름을 쓰지 않는다.
- HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만.  P2 · P3 = 알려진 한계로 적는다 (11-16 실행 우선).
