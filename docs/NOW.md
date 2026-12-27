# 지금 (NOW) — 이 한 장부터 본다

> 고친 때 2026-12-27 09:29 KST · 하나라도 바뀌면 같은 커밋에서 고친다 · 60 줄 아래 · 지난 것은 지우고 `docs/session_20260923_progress.md` 에 남긴다.
> 공개 리포다 — 서버 주소 · 계정 · 사람 이름 · 미출판 숫자를 쓰지 않는다 (접속 줄은 대화에서만).

**큰 그림** — 복합 양극을 3D 로 누르고 놓는 한 모델을 만드는 중 (수영 트랙 · `docs/reviews/suyoung_3d_foundation_20261222/roadmap.md`): ① 접촉 규칙 ✅ → ② GPU 시험 (넷 중 셋 ✅) → **③ 순수 전해질의 항복 맞추기 ← 지금** → ④ 격자가 답을 바꾸나 (s101 · s202) → ⑤ 복합 전극 한 벌 (누르기 · 유지 · 놓기).
**가지** — `claude/stoic-knuth-NObVQ` · 쥔 쪽 = 본 세션.  커밋하면 곧바로 백업 가지로, 본 가지는 밤 게이트 (매일 02:50 쯤) 가 통과한 것만 올린다 (12-27 새벽 = 214 단계 모두 통과 · 본 가지 끝 `7b2b91d41`).

## 도는 계산

| 무엇 | 자리 | 끝나는 때 (어림) | 끝나면 |
|---|---|---|---|
| ③ 순수 전해질 항복 (봉인 · `docs/reviews/suyoung_3d_stage3_pure_se_20261223/`) | ibb GPU 한 장 · 잡 437036–437040 | 12-28 저녁 | `s3_tool.sh collect` → 업로드 → `scripts/suyoung_3d_stage3_judge.py <묶음> --save <폴더> --firm` |
| 코팅 r3 아홉 팔 (`docs/reviews/coating_stage3b0_r3_run_20261216/`) | ibb CPU 9 코어 · 잡 436862 | **12-25 09:25 까지 끝났을 것** (화면 아직) | `r3_run.sh bundle` → 업로드 → `scripts/coating_mpm_stage3b0_r3.py` 의 `--verify-out` · `--evaluate-only` → 반박 두 창 → 봉인 |
| ② 의 마지막 하나 (흔들기) | ibb · 잡 436851 **멈춰 둠** | ③ 뒤 | `scontrol release 436851` → `gpu2_tool.sh collect` → `scripts/suyoung_3d_engine_gpu2_judge.py` → `SELF-272` |

카드 나눔 (ibb) = DFT 넷 · 우리 하나 (같은 노드).  DFT 잡을 멈추라고 하지 않는다 · 도는 잡의 서버 코드 폴더를 건드리지 않는다 · kgy 에 새 잡을 낼 때는 DFT 쪽에 먼저 알리고 (`docs/ibb_gpu_20261203/README.md` §13), 그 기계의 파이썬 3.8.10 · numpy 1.24.4 · scipy 1.10.1 에서 도는 코드를 보낸다.

## 방금 확인한 것 — 다시 셈하거나 묻기 전에 본다

- ③ 첫 침대 (마찰 0.5 · 항복 0.33) = 안쪽 기공 **6.24 %** (표적 11.5) → 답은 더 단단한 쪽 · 어림 0.41–0.49 GPa (`docs/design_basis.md` §1).
- 교과서 압밀 식은 이만큼 촘촘하면 너무 높다 → 쓰지 않는다 (`docs/reviews/suyoung_3d_stage3_pure_se_20261223/array_check/README.md` · `SELF-278`).
- 전해질 밀도 = **1.64 g/cm³ 고정** (1저자 12-24).  남의 기공은 견줄 때만 1.64 로 바꿔 읽는다.
- ③ 의 규칙 (봉인): 전해질끼리 마찰 0.5 바탕 + 0 팔 · 벽 규칙 `local_gap` · 기공은 뚜껑이 멈춘 뒤 안쪽에서 · 충전 세 벌.
- 같은 GPU 계산을 두 번 돌리면 300 MPa 에서 기공 0.18 %p 다르다.  알갱이 번호 차례는 결과에 남지 않는다 (`docs/data/suyoung_3d_gpu2_b2c_early_20261224/`).
- ④ 등록 초안 v0.2: 런 열넷 (격자 8 · 12 · 14 칸 · 모든 쌍 마찰 0.5 바탕) · 카드 115 시간 · "두 격자의 차" 대신 "남은 오차 0.05" 로 고른다.
- 새 논문 (서랍 911 편): 맨 Li₆PS₅Cl 5 µm 의 기공이 94 → 375 MPa 에서 17.9 → 10.9 % · 가루 덩어리의 내부 마찰각 35.7° (지도 P1 · P4 · §7).  분모 밀도와 누른 채인지가 안 적혀 있어 모양만 견준다.

## 1저자를 기다리는 것

- ③ 중간 묶음 `stage3_return_partial.tgz` 올리기 (12-24 에 묶음) → 뚜껑이 300 MPa 를 넘겨 쳤는지 본다.
- 코팅 r3 이 끝났는지 (상태 화면 → 묶음).
- 금지한 피복 값을 화면 · COMSOL 내보내기에서 고칠지 (`SELF-279` · 권고 = 고친다 · 고치면 전에 내보낸 값과 달라진다).
- W_ad: 요청자의 답 (펠릿 v8 보냄 12-24) — 그 전에는 새 계산을 하지 않는다.  논문 78 편 = 1저자가 듀엣 세션에서 넣는 중.

## 다음 할 일 (세션 몫)

1. ④ 의 도구를 등록 초안 v0.2 에 맞게 고친다 (`docs/reviews/suyoung_3d_stage4_grid_20261224/registration_draft_v02.md` · 글은 12-27 에 씀 · **블록과 `run.md` 는 아직 v0.1** → 그대로 내지 않는다 · 12-27 조수가 로컬 가지 `stage4-v02` 에서 고치는 중).  질문 Q1–Q4 는 ③ 이 끝난 뒤 묻는다.
2. ③ 판정 → 맞춘 항복 하나를 ④ · ⑤ 에 그대로 쓴다.
3. 서랍 가지의 우리 DEM 기준 글을 근거 지도로 잇는다.  그 밖 = `docs/design_basis.md` §8.

## 보류 — 다시 여는 조건 (먼저 꺼내지 않는다)

- 믹서 D3 의 분말 측정 요청 · 남은 12 칸 → 재는 사람이나 기기가 생길 때 (1저자 12-23).  믹서 원고 방향 = B2 요약 §8 의 길 1 + 4 (1저자 12-21 · `docs/reviews/mixer_b2_multiseed_20261202/result_summary_20261214.md`).
- DEM 언로딩 G2c′ A · B → DEM 의 제하 상태가 납품물에 필요해질 때.  피복 · 계면 설계 구현은 따로 하지 않는다.
- LHS v1.3 → ML 쪽 요청 (그때 압력 열은 '미포함' 표지로 빼고 빨리 넘긴다).
- 50kg: D0.7 은 11-05 에 끝나고 잰 것까지 정리됨 (`docs/data/kg50_d07_end_20261105/README.md`).  남은 것 = 다시 누를지 → 과제 일정 · 1저자.
- 무른 전해질 팔 (E 1.53) → 실제 강성이 ③ 의 창에 못 닿을 때.

## 열지 않는 것 (결과를 보고 기준을 고르지 않으려고 · `git show` 로도)

- `**/verdict_results.json` · W_ad 23 런 ③ 판정 · `docs/data/req03_trackb_pellet_20261207/` · `docs/data/req03_trackb_rerun_20261209/` 의 옛 비교 계수 · `docs/reviews/w_ad_req04_order_estimate_20261208.md`.
- Wave 1E–1H 의 반환 폴더 (`docs/data/suyoung_3d_wave1*/return_*`) · 코팅 2B 결과 (`docs/reviews/coating_mpm_cluster_stage2b_20261203/results*`).  `docs/data` · `docs/reviews` 를 통째로 훑지 않는다.
- 코팅 관문 씨앗 s404 는 이 컨테이너에서 실제 코어로 적분하지 않는다 (등록 런은 서버에서만).
