# agy 반박 리뷰 요청 (좁은 재확인) — Rint ② 설계 셋 개정 1 (2026-11-30)

- **요청 ID**: `RINT2-PV3R-1130`
- **앞 회차**: `RINT2-PV3-1129` (판정 = HOLD · 새 P1 셋 · 판정문 `docs/reviews/agy_review_rint2_post_verdict_design_20261130.md`)
- **리뷰 핀**: 가지 `claude/sdcp-dem-manuscript-si-pqwtv8` 의 이 요청서가 든 커밋 (1저자가 첫 프롬프트에 커밋 번호를 채운다) · 고친 문서 커밋 = `10a7498da` (그 바로 앞).
- **리뷰어**: agy 반박 창 (1저자 11-29 밤 *"Rint 에서 진행하고 리뷰 받아야되는거는 agy 반박리뷰에서 받자"* · 1저자 11-30 수정 계획 Q4 *"권고대로"* = 고친 뒤 좁은 재확인 한 번).
- **처분 · 결정**: 수정 계획 `docs/reviews/rint2_pv3_fix_plan_20261130.md` §2 (처분표) · §7 (1저자 11-30 결정 — Q1 · Q3 · Q4 권고대로 · Q2 = 예전 원고 (S14 · S15) 컬러바 규약 · 권고와 다름) · §8 (새 질문 Q5).
- **대상 (결과 0 건 문서 셋 · 개정 1)**:
  1. `docs/reviews/rint2_appendix_arms_manuscript_design_20261129.md` — 바뀐 곳 §3-1 · §3-3 · §4 (다) · §5 · §6 Q1
  2. `docs/reviews/rint2_three_bed_ion_registration_20261129.md` — §2 · §3 · §4 · §6 · §7 · §8 · §9 · §10 · §11 Q3
  3. `docs/reviews/rint2_current_density_figure_design_20261129.md` — §1 · §2-1 · §2-2 · §2-3 · §3 · §4 · §6 · §7 Q3
  - 고친 자리 = 문서 안 `[정정 11-30 · PV3-Pxxx]` 표지 (원장 ID = 판정문 표기 `PV3-P1-01` … 의 원장 꼴 `PV3-P101` …).

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| 앞 회차 P1 셋 (`PV3-P101` 래퍼 · dof → 셀 · `PV3-P102` 단면 보존 · `PV3-P103` 기공률 분모) 이 고친 문장으로 닫혔는지 · 문서 2 의 P2 문장 (`PV3-P201` · `P202` · `P206`) · 고치며 바꾼 것 둘 (아래 Q2 부호 · Q1 래퍼 방법) | σ · R_j 값 (리포에 없음 · 열람 금지) · 봉인 R (`29643188524f`) · 구현 (아직 없음 · 시험 먼저는 구현 때) · 문서 1 의 P2 (`PV3-P204` · `P205`) · P3 셋 — 고친 문장은 있으나 이번 질문 밖 (보이면 적어 주면 된다) · 웹앱 고침 (Q5 = 1저자 결정 전) |

HOLD = 원고 숫자나 주장이 바뀌는 새 P1 만 · P2 · P3 = 알려진 한계로 적는다.

## 1. 질문

- **Q1 (`PV3-P101` · 래퍼)** 문서 3 §2-1 · §2-2 · §3 (e)(f) — ① 전자 그림 런을 `return_field=False` 그대로 두고 `out['_cjunc']` + 조립기 대응으로 셀 |J| 를 만드는 꼴이 앞 회차 사례 1 · 2 (교차 셀 · 부유 셀) 를 닫는지.  ② 고치며 드러난 것: `rep` · `kept` · `new` 는 `CjuncAssembler._assemble` 의 지역 변수라 `build` 를 감싸기만 해서는 못 얻는다 (`scripts/carbon_junction.py` L2652–2668 · L2703 · L2774 · L2796–2797).  권고 (ㄱ) = 봉인 코드 무변경 · `build` 호출 동안만 `sys.setprofile` 로 `_assemble` 반환 사건의 지역 변수를 복사 → 그 값으로 `sys` 의 `Ab` · `At` · `n` 을 다시 만들어 비트 같음을 확인 (다르거나 못 붙잡으면 거부) · (ㄴ) 대안 = 12-05 뒤 선택 칸.  (ㄱ) 가 조용히 틀린 대응을 받아들일 길 (반환 경로가 여럿 · 사유 반환 · 다시 부르기 · 반사실 조립 `sv_counterfactual` 이 같은 함수를 또 부름) 이 있는지.  ③ 면이 아닌 접합 간선을 셀 그림 밖에 두고 단면마다 '접합 간선 몫' 으로 보고하는 꼴이 그림 문장을 거짓으로 만들 경우.
- **Q2 (`PV3-P102` · 부호)** 문서 3 §2-3 검사 2 — 앞 회차 판정문 · 우리 수정 계획 §4 의 식은 위 판 항을 **−** 로 적었다.  문서 3 은 I_top,e = g_t,e φ_e (판으로 나가는 전류 · `scripts/carbon_junction.py` L2859 · `scripts/step3_conv_cert.py` L116 과 같은 부호) 로 두고 **+** 로 고쳤다 — I_plane(k + ½) + Σ_{아래 판 결합, k_e > k} I_bot,e + Σ_{위 판 결합, k_e ≤ k} I_top,e = I_bot · 오차 = −Σ_{z_i ≤ k} r_i.  손 계산 (면 간선만 · G 1 · g_b = g_t = 2 · 따로인 두 열 · 열 0 = 층 0..3 · 열 1 = 층 0..2 · 단면 2.5): + 꼴 1/4 + 1/3 = 7/12 = I_bot · − 꼴 −1/12.  앞 회차 Part A · B 는 위 판 결합이 모두 맨 윗층이라 이 항이 늘 0 이었다.  이 부호 · I_plane 정의 (2 층 넘는 간선 포함 · 건너는 단면마다) · 잔차 회계가 맞는지 · 시험 (g) 가 부호를 가르는지.
- **Q3 (`PV3-P103` · 숫자)** 문서 1 §3-3 · 문서 2 §2 — 분모 50.0² × 72.534 = 181,335.0 µm³ (가로 = `WIDTH` 0.92 × 상자 54.3478 µm) · SDCP 2,183.52 µm³ = 1.204 % · `arm2` VGCF 몫 45.22 µm³ = 0.025 % → 1.229 %p (관측 1.231 · 잔차 +0.002) · SBE − DBE 고체 −893.26 µm³ → +0.493 %p (관측 +0.492 · 잔차 −0.0006).  다시 셈 · 코드 (`scripts/mpm3d_compaction.py` 의 기공률 분모) 대조.
- **Q4 (문서 2 의 P2 문장)** `PV3-P201` (띠 = `CONV_CERT` 켬 · `arm_band` / `target_bracket` · 잔차 기반 띠 철회) · `PV3-P202` (놓치는 몫 셋 · φ_SE,grid 한정 · 3 origin 포착 대조 `--step3-origin-shift`) · `PV3-P206` (주 출력 = 무차원 · 절대 σ_ion = 보조 환산) — 고친 문장이 앞 회차 최소 수정안을 채우는지 · 숫자 (S0 JSON 대조 — 아래 §2).
- **Q5 (`PV3-P203` · 색척도 · 관찰 하나)** 문서 3 §4 — 예전 원고 규약을 코드에서 읽은 문장 (선형 눈금 · jet γ1.6 · 공동 천장 = 두 패널 장 p99.8 의 max · 모집단 = 선택 상 ∩ `cond` 전수 · 전자 sel_sids (1, 2, 3, 4, 5, 7, 8) · 이온 (5, 6, 8)) 이 코드와 맞는지.  그리고 문서 3 §4 끝 관찰 (`SELF-206` · 코드 판독 · payload 대조 전): payload 는 점 값을 장 p99.8 로 이미 나누는데 (`scripts/mpm_webapp_payload.py` L2608–2612 · 이온 L3066–3068) 웹앱 뷰어가 점군 p99.8 (`hi2` · `webapp/static/js/viewer3d.js` L10008) 로 다시 나눠, 칠해진 색은 SELF-45 이전 그대로이고 눈금만 장 p99.8 로 바뀌었다는 추론 — 맞는지 · 틀린 고리가 있는지 (판독만 · 고침 제안은 적어도 된다).

## 2. 재현 (리포만 · 서버 없음)

```
python3 - <<'EOF'
# Q3 — 기공률 분모 · 몫
area = 50.0 ** 2; h = 72.534; V = area * h
print(V, 100 * 2183.52 / V, 100 * 45.22 / V, 100 * (2183.52 + 45.22) / V, 100 * 893.26 / V)
# Q2 — 두 열 기둥 손 계산 (면 간선 G 1 · 판 결합 g 2 · 아래 판 1 · 위 판 0)
from fractions import Fraction as F
i0 = F(1, 4); i1 = F(1, 3)            # 열 0 = 0.5 + 3 + 0.5 · 열 1 = 0.5 + 2 + 0.5
print(i0 + i1, i0 + i1, i0 - i1)      # I_bot · + 꼴 (I_plane 1/4 + 위 판 1/3) · − 꼴
EOF
```

- 문서 2 · 3 의 S0 숫자 (교차 셀 · port_relation · off 격자 PTFE 점 셀 · cells_by_sid) = 앞 회차 §2 의 두 S0 JSON (`docs/data/rint2_s0_dbe_20261118/files/a2/s0_stage2_kit_DBE_sdcp1um_vgcf100.summary.json` · `docs/data/rint2_s0_sbe_20261108/files/sdcp/ca1_s0_sbe_20261106_memfix/s0_stage1_kit_SBE_vgcf100.json`).

## 3. 규칙

- 근거마다 표지: 직접 재현 · 원자료 대조 · 요청자 보고 · 추론 · 미확인.
- Rint σ (`verdict_results.json` · 부록 칸 기록 · `check-mono --record`) 를 열지 않는다 · 서버 접속 · 잡 없음 · 봉인 가지 쓰기 없음 · 리포 push 없음 (로컬 가지 `agy/review-rint2-pv3r-1130` 만).
- 회신 = `AGY_RINT2-PV3R-1130_review.zip` · 그 안 `REVIEW.md` 첫 줄 = `[AGY 독립 리뷰] RINT2-PV3R-1130 — <판정>` · 둘째 줄 = `요청: docs/reviews/agy_rint2_pv3_fix_recheck_request_20261130.md` · 판정문 = docs/reviews/agy_review_rint2_pv3_fix_recheck_20261130.md (회신 뒤 생김) · 증거 = docs/reviews/agy_rint2_pv3_fix_recheck_evidence_20261130/ (회신 뒤 생김) · 패치 (git format-patch) · patch-id · SHA256SUMS.
- 판정 낱말 = GO (좁은 재확인 범위) · 조건부 GO · HOLD — 범위 밖 (구현 · 실행 · 봉인 · 원고 숫자 확정) 승인 아님.
