# 반박 요청 (Codex · agy 두 창) — 수영 3D Wave 1G Stage 1 회수 · 등록 평가 (W1G-S1-RES-1214)

- **리뷰 핀** = 이 요청서를 담은 커밋 (가지 `claude/sdcp-dem-manuscript-si-pqwtv8`).
- **대상** = `docs/data/suyoung_3d_wave1g_stage1_20261214/` (README · `return_406783/` · 해시 목록 둘).
- **등록** = `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/preregistration_draft.md` (v2.2) · 도구 `scripts/suyoung_3d_wave1g.py` (sha256 `2ed364ec…`).
- **반박 창** = Codex 반박 · agy 반박 두 창에 같은 요청서를 보낸다 (1저자 12-14 *"codex, agy한테 각각 같이 반박"*).
  - agy 판정에는 Antigravity 표지를 단다 (Codex verified 아님).
  - 두 판정은 Claude 가 대조표로 정리한다.
- **표지 (그대로)**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false`.
- **지킬 것**:
  - 새 GPU 런은 없다.
  - 문턱 · 정의를 바꾸지 않는다.
  - Wave 1F 봉인 자료 · 동결 도구는 0 바이트 무변경이다.
  - 상태 파일 (`.npz`) 은 리포에 없다 — 리포 안 JSON · 해시로만 검토한다.

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 (이 반박) | 닫지 않는 것 |
|---|---|
| 등록 평가 `EVAL_STAGE1` 출력 (기계 · 수송 SCIENTIFIC_HOLD · s202) 이 입력과 등록 규칙으로 맞게 나왔는가 | Stage 2 · 14c · 16c (등록상 중지) |
| 등록 밖 조립 단계 (`assemble_w1g_stage1.py`) 가 판정을 바꿀 여지가 없는가 | §3-3 CPU 분해 진단의 결과 (아직 실행 전) |
| 위생 가리기 (절대 경로 6 곳 → `~/`) 와 해시 기록 방식이 맞는가 · 원장에 올릴 결함의 범위 | 3D 물리 주장 (없음) |

## 1. 질문 (판정마다 P1 · P2 · P3)

| # | 질문 | 자리 |
|---|---|---|
| W1 | `eval_in_*.json` · `g0_c1r_and_floor_evidence.json` · G0 봉인 자료로 기계 · 수송 판정과 사유 (`s202:d_phi=0.010800`, `s202:rel_tau2_geom16=0.123393`) 를 다시 얻을 수 있는가 (상태 파일 없이 할 수 있는 범위에서) | README §2 |
| W2 | 조립 단계가 동결 함수 `attach_g0_tau2_from_w1f_aggregate` 와 같은 꼴인가.  원점 대조 · 16 오프셋 · c1r 확인이 등록 W1G-01 처분표 와 어긋나는 곳이 있는가 | README §3 · `docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783/post_stage1/assemble_w1g_stage1.py` |
| W3 | 가린 6 파일의 바뀐 바이트가 `save_state_path` 문자열뿐인가.  `RAW_SHA256_BEFORE_MASK.txt` 와 `eval_stage1.json` 안 입력 지문의 관계 설명이 맞는가 | README §4 |
| W4 | 등록 묶기 거부 (BUNDLE_REFUSED_HYGIENE) 의 원인 (절대 `RUN_DIR`) 과 원장 항목 범위가 맞는가.  실행기 · 도구에서 고칠 곳은 어디인가 (제안만) | README §1 · §5 |
| W5 | 등록 §3-3 의 다음 단계 (`RUN_CPU_DECOMP` · GPU 0 · 보고 전용) 로 가는 것이 등록 문면과 맞는가.  두 시드 짝 (s101 = G0 10c ↔ G1 12c · s202 = G2 10c ↔ G3 12c) 이 맞는가 | README §5 · 등록 §3-3 |
| W6 | README 의 관찰 문장 ("두 시드 모두 12c 에서 τ² 가 줄고 φ 가 올랐다 · 격자 수렴을 보이지 못했다") 이 판정을 넘는 주장인가 | README §2 |

## 2. 돌려받을 것
- 판정문: 판독 GO / HOLD · P1 · P2 · P3 · 고칠 문장 제안.
- 새 런 · 새 값 계산은 하지 않는다 (리포 자료로 다시 계산만).
- agy 판정에는 Antigravity 표지를 단다.
- relay 꼴의 Claude 인계 ZIP (판정문 · 쪽지).
