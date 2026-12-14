# 반박 요청 (Codex · agy 두 창) — 코팅 Stage 3B-0 r2 회수 · 재확인 판독 (`3B0_R2_HOLD`) (COAT3B0R2-HOLD-1214)

- **리뷰 핀** = 이 요청서를 담은 커밋 (가지 `claude/sdcp-dem-manuscript-si-pqwtv8`).
- **대상**:
  - `docs/data/coating_stage3b0_r2_20261214/` = README · `recheck_20261214.json` · `return_406840/` (회복 묶음 그대로).
  - 등록 `docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md` (v3.2).
  - 평가기 `scripts/coating_mpm_stage3b_r2.py` (sha256 `ab689901…` = 실행기 핀).
  - 계산 `scripts/coating_mpm_stage3b.py`.
- **반박 창** = Codex 반박 · agy 반박 두 창에 같은 요청서.  근거 = 1저자 12-14 *"codex 열렸고 지금 실무는 여기서 하니까 codex, agy한테 각각 같이 반박 올려야지"*.  agy 판정은 Antigravity 표지를 단다 (Codex verified 아님).  두 판정은 Claude 가 대조표로 정리한다.
- **표지 (그대로 유지)**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R2-C1` · "S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정".
- **지킬 것**:
  - 새 런은 없다.  회복 묶음을 다시 계산하는 것만 한다.
  - 문턱 · 정의를 바꾸지 않는다.  L 조건을 바꾸는 것은 결과를 본 뒤의 개정이다.
  - 동결 · 봉인 자산은 0 바이트 무변경이다.

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 (이 반박) | 닫지 않는 것 |
|---|---|
| 회복 묶음을 다시 계산하면 `3B0_R2_HOLD` 가 같게 나오는가 (L 거짓 · NEG 참 · C 거짓) | 다음 설계 (r3) 의 결정 (1저자) |
| L 실패 (세 팔 `sum_pos_subproj` 1.5e-23–6.8e-22) 가 반올림 크기라는 [추정] 이 코드 경로로 뒷받침되는가 | L 조건 완화 · 통과로 바꾸기 (결과 본 뒤 개정 · 표지 필요) |
| C 실패 (dt36 `P_dwell` 5.20 % · 격자 18 → 24 → 36c 차가 줄지 않음) 를 등록 정의대로 읽었는가 | `3B-1 r2` 진입 (등록상 자동 차단) |
| 회복 경로 · 핀 · 위생 · 표지 · 운영 기록 (README §1) 이 맞는가 | 물리 결과 주장 (없음) |

## 1. 배경 (README §2 요지)
- 잡 `406840` `COMPLETED 0:0` · 7 팔 모두 `COMPLETE`.
- 등록 `bundle` 은 내용 검사 `BAD:recomputed_G3B0_R2_L_not_true` 에서 멈췄다 → 등록 회복 경로 `bundle-partial` (핀 21/21 · tgz sha256 `2a8ef4ca…`).
- **L**: 세 팔이 `sum_pos_subproj_nonzero` 에 걸렸다.
  - 값: `C36_MU50_DT36H_S202` 1.69e-22 · `C36_MU50_DT36_S101` 1.51e-23 · `C24_MU50_DT24_S202` 6.84e-22.
  - 그 팔들의 다른 잔차는 등록 ≤ 1e-12 안이다 (최대 1.61e-13).
  - 나머지 네 팔은 정확히 0.0 이다.  `cum_E_exit` 은 7 팔 모두 0 이다.
  - 등록 문면 = '정확히 0 · 문턱 0 완화 없음'.
- **C**:
  - 비영 압착은 7 팔 모두 통과했다.
  - dt36 쌍: `P_bar_W` 4.06 % (통과) · `P_dwell` **5.20 %** (실패).
  - dt24 쌍: 3.05 % · 3.59 % (통과).
  - 격자 GC-1 `P_bar_W`: d1 −0.0203 · d2 −0.0489 · d2 10.39 % · R 0.416 → 실패.
  - 격자 GC-1 `P_dwell`: d1 −0.0062 · d2 −0.0222 · 4.76 % · R 0.277 → 실패 (차수 · 포화 증명 없음).
  - 진단 (관문 아님): 36c 두 시드 `P_dwell` = 0.466 · 0.293.
- **코드 경로**:
  - 부분 투영 일 (`scripts/coating_mpm_stage3b.py:1458–1461`): `w_se_se = k_gse − k_gf` · `w_st1 = k_ga − k_gse` · `w_blade = (k_gb − k_ga) − w_b_step` · `w_st2 = k_gc − k_gb`.
  - 그 양의 부분 합 (같은 파일 `:1495–1498`) 이 `sum_pos_subproj` 다.
  - 검사 (같은 파일 `:2229–2230`) 는 `!= 0.0` 이면 실패로 센다.
  - 투영은 정확한 산술에서 운동에너지를 늘리지 않는다 → 양수는 반올림 아니면 실제 에너지 주입이다.

## 2. 질문 (판정마다 P1 · P2 · P3)

| # | 질문 | 자리 |
|---|---|---|
| R1 | `return_406840/` 를 핀 평가기로 다시 계산하면 판정 · 관문 셋 · 팔 상태가 `recheck_20261214.json` 과 같은가.  실행 요약과 다시 계산한 값은 서로 맞는가 | README §2 · recheck JSON |
| R2 | L 의 세 값이 '부분 투영 전후 운동에너지 차의 반올림' 크기와 맞는가 (그 팔들의 운동에너지 · `max_w_b` 크기 기준).  실제로 에너지를 넣는 부분 투영일 가능성을 코드로 배제할 수 있는가.  배제할 수 없으면 무엇을 봐야 하는가 | README §2-1 · `coating_mpm_stage3b.py:1458–1498` |
| R3 | 등록의 '정확히 0' 이 의도된 선택인가 (3A 에는 `tol_proj` 가 있었다 · `coating_mpm_stage3a.py:1002`).  표지 없는 개정 없이 이 결과를 읽는 길은 HOLD 하나뿐인가 | 등록 · README §2-1 |
| R4 | C 를 등록 GC-1 · dt 쌍 정의대로 읽었는가 (d2 가 d1 보다 큰 것 = 차가 줄지 않음).  36c 두 시드의 차 (약 37 %) 가 dt · 격자 차보다 커서, 이 원판 수에서 C 관문이 수치 수렴과 시드 산포를 가를 수 있는가 (진단으로만) | README §2-2 · 등록 C 절 |
| R5 | 회복 경로 (`bundle` 거부 → `bundle-partial`) · 핀 21/21 · 위생 · 표지 · 운영 사고 (첫 `status` · `bundle` 이 다른 트랙의 export 된 `RUN_DIR` 를 읽음 · 쓰기 없음) 가운데 원장에 올려야 할 결함이 있는가 | README §1 |
| R6 | 결과를 본 뒤 완화하지 않는 다음 길의 선택지와 위험을 나열해 달라 (결정 아님).  예: HOLD 유지 + r3 등록에서 L 조건을 결과 전 근거와 함께 정함 · 격자 · dt 설계 바꿈 · 시드 수 늘림 | README §3 |
| R7 | 그 밖에 README 의 숫자 · 단위 · 표현 (특히 '반올림 크기로 보인다 [추정]') 이 틀리거나 지나친 곳 | 전체 |

## 3. 돌려받을 것
- 판정문: 판독 GO / HOLD · P1 · P2 · P3 · 고칠 문장 제안.
- 새 런 · 새 값 계산은 하지 않는다 (다시 계산만).
- agy 판정에는 Antigravity 표지를 단다.
- relay 꼴의 Claude 인계 ZIP (판정문 · 쪽지).
