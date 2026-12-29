# 봉인 전 확인 요청 (Codex · agy 두 창 · 같은 글) — 코팅 Stage 3B-0 r3 보류 판정 (COAT3B0R3-HOLD-1229)

- **리뷰 핀** = 이 요청서를 담은 커밋.  sha 는 프롬프트에 적는다 (가지 `claude/stoic-knuth-NObVQ-backup`).  보내는 손 = 1저자.
- **한 회차** — 이 확인 뒤에는 봉인으로 간다.  두 창은 서로의 판정문을 보지 않는다.
- **표지** `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false`.

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| 등록한 규칙으로 읽은 판정이 `3B0_R3_HOLD` (사유 `GATE_FAIL_C`) 가 맞는가 | 문턱 · 식 · 시드 · 격자 (등록 v0.4 · 1저자 비준) |
| 기록 (README) 이 자료보다 많이 말하는 자리가 있는가 | 하중이 왜 수렴하지 않았는지의 증명 (후보만 적었다) |
| 이대로 봉인해도 되는가 | 도구의 재실행 · 묶음 · 큐 처리 (지난 아홉 회차에서 봄) |

## 1. 대상 (이 차례로)

| 순서 | 파일 | 무엇 |
|---|---|---|
| 1 | `docs/data/coating_stage3b0_r3_20261229/README.md` | 판정 기록 (한 쪽) |
| 2 | `docs/data/coating_stage3b0_r3_20261229/recheck_20261229.json` | 도구가 낸 값을 추린 것 |
| 3 | `docs/data/coating_stage3b0_r3_20261229/return_436862/` | 회수한 원자료 (팔 아홉 · 해시 목록) |
| 4 | `docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md` §6 | 관문의 식과 문턱 |
| 필요하면 | `scripts/coating_mpm_stage3b0_r3.py` (`eval_time_pair` · `eval_ladder` · `gc1_overlay` · `c_rules_eval`) · `scripts/coating_mpm_impact_pilot.py` 의 `project_disk_se_contact` · `docs/reviews/suyoung_u6a_gates_20261123/gap_kernel.py` | |

## 2. 질문

- **Q1 셈** — 도구를 부르지 않고, 팔 영수증의 `P_bar_W` · `P_dwell` 만으로 등록 §6 의 식을 네가 따로 짜서 시간쌍 다섯과 격자 사다리 둘을 다시 셈하면 같은 참 · 거짓이 나오는가.
- **Q2 읽음** — README §4 의 '말할 수 있다' 두 문장이 자료를 넘어서는가.  빠진 한정어가 있는가.
- **Q3 까닭** — README §3 의 세 관찰 (유지 끝의 운동에너지 몫 · 끼어 있는 원판의 목록 · 접촉 규칙이 간격을 재는가) 이 영수증과 코드에 맞는가.  셋보다 그럴듯한 후보가 자료에 보이는가.
- **Q4 봉인** — 보류로 봉인해도 되는가.  1저자는 봉인 뒤 2D 코팅을 멈추고, 나중에 간격을 재는 3D 엔진에서 다시 하려고 한다.  이 자료에 그 결정과 부딪히는 것이 있는가.

## 3. 미리 말하는 것 (새 지적으로 세지 않아도 된다)

- 어느 대안 문턱 (등록 §6-7 의 열셋) 으로도 전체 판정은 보류다.  그래서 문턱을 바꾸자는 제안은 이 판정을 바꾸지 못한다.
- `P_dwell` 의 24 → 36 → 48c 는 따로 보면 참이다 (보고만 하는 칸).  관문은 18 → 24 → 36c 다 (결과 전에 정함).
- 세 까닭 후보는 모두 [추정] 이고 계산으로 가르지 않았다.
- 같은 등록 안에서 시드를 바꿔 다시 돌리지 않는다 (등록 §6-9 꼴의 약속).

## 4. 우리가 돌린 것

| 무엇 | 결과 | 표지 |
|---|---|---|
| 회수 묶음의 해시 목록 | 전수 맞음 | 직접 재현 (본 세션) |
| `--verify-out` → `--evaluate-only` | 오류 0 → `3B0_R3_HOLD` · `GATE_FAIL_C` | 직접 재현 (본 세션) |
| 되풀이 대조 (R7 ↔ r2 · R8 ↔ C-0) | 350 값 · 21 값 가운데 다른 것 0 | 도구의 셈 |

```bash
python3 -B scripts/coating_mpm_stage3b0_r3.py --verify-out --out docs/data/coating_stage3b0_r3_20261229/return_436862
python3 -B scripts/coating_mpm_stage3b0_r3.py --evaluate-only --out docs/data/coating_stage3b0_r3_20261229/return_436862
```

## 5. HOLD 규칙

- **HOLD = P1 만** — ① 등록한 규칙으로 읽은 판정이 달라지거나 ② README 의 숫자가 원자료와 다르거나 ③ '말할 수 있다' 의 문장이 자료와 어긋나는 것.  셋 다 숫자로 보인다.
- 그 밖은 P2 · P3 으로 적고 봉인으로 간다.

## 6. 지킬 것

- **시드 s404 를 실제 코어로 한 걸음도 적분하지 않는다** (시험 · 증거 스크립트 모두 · 등록 런은 서버에서만).  이 요청은 영수증을 읽고 셈하는 것으로 충분하다.
- **열지 않는다** (검색 · `git show` 로도): `**/verdict_results.json` · `docs/reviews/coating_mpm_cluster_stage2b_20261203/results*` · Wave 1E – 1H 의 반환 폴더 · W_ad 23 런 ③ 판정 · `docs/data/req03_trackb_pellet_20261207/`.  `docs/data` · `docs/reviews` 를 통째로 재귀 검색하지 않는다.
- 서버 접속 · 잡 제출 0.  원자료 파일을 고치지 않는다.
- 판정문 · 증거에 서버 주소 · 포트 · 계정 · 개인 경로 · 사람 이름 · 메일을 쓰지 않는다 (리포 공개).

## 7. 돌려받을 것

- **판정문** (아직 없는 파일) — Codex: codex_review_coat3b0r3_hold_20261229.md · agy: agy_review_coat3b0r3_hold_20261229.md (둘 다 docs/reviews 아래).  맨 위 결론 (GO / 조건부 GO / HOLD) · Q1–Q4 답 · 새 지적 (번호 · 등급 · 기대값과 실제값) · 돌린 명령.
- **증거** 폴더 하나 (바이트 그대로) · **ZIP** = `CODEX_COAT3B0R3-HOLD-1229_review.zip` 또는 `AGY_COAT3B0R3-HOLD-1229_review.zip` (relay 꼴).
- 근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
