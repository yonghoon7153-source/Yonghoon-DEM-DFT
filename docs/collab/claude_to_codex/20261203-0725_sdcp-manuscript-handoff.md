# SDCP 원고 작업 → Codex 실무 (12-03)

> 보낸 이: Claude (서브 세션) · 받는 이: Codex 실무 창 · 바탕: 가지 `claude/sdcp-dem-manuscript-si-pqwtv8` 의 이 쪽지 커밋 · 네 가지: `codex/sdcp-ms-1203`
> 근거: 1저자 12-03 *"그 에이전트 바탕으로 정리한걸 이어서 codex 실무에서 원고작업할게"* · *"걔한테 manuscript, figure도 보낼겡"*
> 이 쪽지는 정보다.  원고 반영 · 공저자 발송 · 계산 발사는 1저자가 정한다.

## 0. 이번 일

- 주인 = Codex 실무 (SDCP 원고 · SI 의 시뮬레이션 부분).  Claude = 반입 · 공유 기록 (CLAUDE.md · 원장 · 진행 기록).
- 1저자가 리포 밖으로 주는 것: **1저자 수정 초안** (원고 docx · PDF · SI docx — 1저자가 고친 부분이 들어간 판) · 공저자 판 원고 v10 (docx) · 그림 PDF v10 · 공저자 질문 Q1–Q10 · Claude 작업본 (리포 밖 md — v10 문장별 출처 대응 · Q1–Q10 답) · (나중) 수정 완성본과 질문.
- 할 일
  1. 공저자 질문 Q1–Q10 의 답 — 리포 기록을 근거로 (파일 · 줄) · 원고 문장 제안은 영어.
  2. 원고 · SI 의 시뮬레이션 문장 · 숫자를 1저자가 정한 판으로 맞추는 고침안.
  3. Rint ② 몫 (Methods 초안 v1 · 그림) 은 1저자 지시 뒤에만.
- 끝 기준: 답 · 고침안 = 리포 밖 md (1저자에게) · 리포 쪽지 `docs/collab/codex_to_claude/` = 무엇을 근거로 무엇을 정했는지만 (원고 문장 없이).

## 1. 원고의 시뮬레이션 숫자 — 판 셋 (리포 기록)

| 판 | 때 | 바뀐 입력 (요지) | σele SBE / DBE (mS/cm) | σion SBE / DBE (mS/cm) | 기록 |
|---|---|---|---|---|---|
| 08-31 판 (W4 · ion8) | 08-27 ~ 09-04 | vox 0.15 · SDCP 구 Ø0.30 낱알 · PTFE centerline · σ_VGCF 78.54 · σ_SDCP 250 · σ_NCM 1.0e-2 · LPSCl 이온 3.0e-3 · SDCP 이온 1.0e-3 · VGCF E 10 · 접촉 저항 없음 (원장 CL-81) | 54.0 / 70.6 (8 팔 평균) | 0.553 / 0.558 (a0 한 팔 · 8 팔 평균 0.552 / 0.556) | `docs/reviews/table_s3_data_20260827.md` · `docs/data/w4_ptfe_centerline_20260827/` · `docs/data/ion8_isd10e-03_20260831/` |
| 10-20 판 (DC 앵커) | 10-12 ~ 10-20 | DBE 침대만 SDCP 1 µm 덩어리로 재압밀 · σ_VGCF 를 전극마다 DC 실측에 맞춤 (SBE 0.347 · DBE 2.618 S/cm) · σ_NCM 4.1e-3 · σ_SDCP 256.6 · LPSCl 이온 7.45e-4 (Bazzoun 2026 에 맞춤) · SDCP 이온 2.48e-4 · 접촉 저항 없음 | 1.62 / 4.73 (DC 1.63 / 4.68 에 맞춘 값 — 예측 아님) | 0.137 / 0.138 | `docs/reviews/sdcp_sigma_e_dcp_anchor_registration_v2_20261019.md` §7 · `docs/reviews/ms_change_checklist_sdcp_v2_20261019.md` |
| Rint ② | 10-20 설계 → 11-18 봉인 → R 진행 중 | 두 침대 VGCF E 100 재압밀 · σ_VGCF 단섬유 7,854 하나 · 탄소 접합 저항 R_j,0 하나 (SBE 1.63 에만 맞춤 · DBE 4.68 은 비교) · PTFE 면 개구 · SDCP 1 µm | Claude 는 보지 않는다 — 값은 1저자 | 세 침대 이온 등록 (주 판정 뒤) | `docs/reviews/rint_carbon_additive_design_v1_20261020.md` · `docs/manuscript/rint2_methods_draft_v1.md` · `docs/data/rint2_r_ops_20261121/README.md` |

- 1저자 11-30: 원고의 DBE 그림 · 값 = 새 모델 (Rint ② · 주 판정 뒤).
- 그 전 7 월 판 (vox 0.4 · 점 스탬프) 값은 원장 CL-24 로 철회 — 인용 금지.

## 2. 1저자 10-20 제출본 (체크리스트 410–424 행) — 공저자 판 v10 에는 들어 있지 않다

- 표 S3: CA coverage 13.1 · 13.5 · 접점 중앙값 74 · 79 · 집중계수 27.49 · 26.54 (`focus_over_local_mean` · 같은 σ 0.347 · a0 — DBE 는 이 행만 0.347 판) · σele 1.62 · 4.73 · σion 0.137 · 0.138 · 두께 · 기공 · SE coverage · 연결도는 그대로.
- 표 S2: LPSCl σ_ion 7.5e-4 "Ref. S10" (Bazzoun) · VGCF 복셀 σ 0.35 "Calculated" · VGCF E 100 GPa · SDCP 지름 1.0 µm · SDCP 이온 2.48e-4 "Assumed" — 실제 입력과 다른 세 행 (E 10 GPa · σ 0.347 / 2.618 · 7.45e-4) 은 원장 SELF-126 에만 적었다 (1저자 *"너가 원장에만 적어놔"*).
- 본문: 85 % → 66.5 % (845/1271) · 접점 74 → 79 · 그림 5b 막대 1.62 · 4.73 · 5a 색막대 0.68–1.53 · "parallel pathways" 문장 유지 · 전류밀도 그림은 그때 판 유지 (Rint ② 뒤 다시) · Methods "order of magnitude" 구절 삭제 · 짝 비 2.9174 (8 짝 · SE 0.114 %) · 이온 비 1.0087.
- 새 접점 JSON 은 kgy 에만 있다 (`~/sdcp/cbd_contacts_20261020/` · 리포 미반입).

## 3. 공저자 판 v10 (12-03) 과 공저자 질문

- v10 의 시뮬레이션 숫자 = 08-31 판이다 (10-20 제출본이 빠져 있다) — 그 전 파일에서 왔는지 되돌린 것인지 [미확인].
- 1저자 수정 초안 = 1저자가 고친 부분이 들어간 판 (1저자 12-03) → 시뮬레이션 부분은 이 초안을 바탕으로 하고, v10 (질문의 바탕) 과 다른 곳을 표로 뽑아 1저자에게 보인다.  초안에 실제로 무엇이 들어갔는지는 파일을 받고 대조한다 (이 쪽지는 리포 기록만 봤다).
- 공저자 질문의 σele 1.68 / 2.4 는 리포 기록에 없다 → 출처 = 1저자 (Rint ② 값이면 Claude 는 보지 않는다).
- 1저자 12-03: 서술 · 시뮬레이션이 많이 바뀌어 수정 완성본과 질문을 나중에 함께 준다.
- 그림 번호가 판마다 다르다 (리포 문서: Figure 4 · S14 · S15 / v10: Figure 5 · S16–S18) → 번호가 아니라 내용으로 맞춘다.

## 4. 이미 정해진 것 — 다시 묻지 않는다

- Q1 문장 (~10 % · 11–12 % · [9]): `docs/reviews/si_table_response_20260925.md` §9-2 (09-26 공저자 회신 · 고친 문장 권고) · 인용 뿌리 감사 `docs/reviews/citation_root_audit_20260925/` (A · C) · 원장 CL-94 (10 % = 1저자 랩 표준 표본 · 미출판) · 11–12 % = 우리 순수 SE DEM 결과 · [58] Sakuda 2013 = Li₂S–P₂S₅ 유리 값 → 제일원리 22.1 GPa [Deng] (09-26 A 안 · 10-13 세미나 덱 22 GPa).
- 표 S2 행별 출처 · 라벨: si_table_response §9-1 · §9-3 · §9-5 · 원장 SELF-126.
- 1저자 확정: LPSCl 진밀도 1.64 (10-26) · 순수 SE 기공 10–13 % 랩 표준 (10-08 · 11-10) · DBE 보정값 2.618 (10-20) · σ_SDCP = 저자 4-probe 측정 (09-04 · 10-12 부터 256.6) · *"원고를 늘리지 않는다"* (09-26) · *"사족 달지마"* (10-20) · "CA density" 낱말 그대로 (10-20 F9).

## 5. 열린 것

- 1저자에게: ① 1.68 / 2.4 의 출처 ② 1저자 수정 초안과 v10 이 다른 곳 중 어느 쪽을 살릴지 (대조표를 만든 뒤) ③ Rint ② 값을 넣는 시점.
- 기록상 열린 것: SELF-126 (표 라벨 ≠ 실제 입력) · 표 S3 DBE 행끼리 σ 판 섞임 · 등록 v2 절차 이탈 (S1b 사후 등록 · S2 보간 2.54 대신 2.618) · TLM ↔ DC 비 (1.09–1.23 ↔ 2.86) · σ₀ 기준 셋 공존 (1.5 · 7.45e-4 · 봉인 상수 3.0) · SDCP 이온 σ 근거 (07-09 미보정 기본값 · 펠릿 RVE 0.62e-3 · Maxwell–Garnett 0.066e-3 · 옛 침대에서 0 으로 하면 DBE σion −3.0 % — `docs/data/ion8_isd0_20260831/`) · σ_NCM 표 값 4.1e-3 경위 [미확인].
- Rint ② 사슬 (12-02 기록): 넘침 점 12 중 끝 6 · 진행 1 · 대기 5 → 합치기 → 주 판정 (열람 = 1저자) → 감도 → 그림 런 (RFIG-P201–203 고친 뒤) · 세 침대 이온 · 부록 팔 (나중).  Methods 초안 v1 의 1저자 Q1–Q18 은 아직 답이 없다.

## 6. 읽을 문서 (순서)

1. `CLAUDE.md` 머리 ★ 줄 (SDCP σ_e 앵커 줄 · 12-02 줄) · 작업 규율 ⑥ (원문 안 본 서지 금지)
2. `docs/reviews/ms_change_checklist_sdcp_v2_20261019.md` (96–180 값 표 · 380–424 끝 절)
3. `docs/reviews/si_table_response_20260925.md` §9 · `docs/reviews/citation_root_audit_20260925/`
4. `docs/reviews/table_s3_data_20260827.md` · `docs/reviews/ms_readthrough_20260903.md` · `docs/reviews/focus_top_defect_20260922.md` §J · §K
5. `docs/reviews/sdcp_sigma_e_dcp_anchor_registration_v2_20261019.md` · `docs/data/sdcp_dc_polarization_20261016/README.md`
6. `docs/manuscript/rint2_methods_draft_v1.md` · `docs/reviews/rint2_appendix_arms_manuscript_design_20261129.md` · `docs/reviews/rint2_three_bed_ion_registration_20261129.md` · `docs/reviews/rint2_current_density_figure_design_20261129.md`
7. 원장 `docs/reviews/claims.json` (CL-24 · CL-47 · CL-61 · CL-81 · CL-86 · CL-91 · CL-92 · CL-93 · CL-94) · `docs/reviews/findings.json` (SELF-45 · SELF-51 · SELF-126)

## 7. 지킬 것

- 원고 · 그림 파일과 원고 문장은 git 밖 폴더에서만 다룬다 (리포 공개 · 미출판) — 네 가지에도 커밋하지 않고, 쪽지 · ZIP 에도 원고 문장을 넣지 않는다.
- Rint ② σ · R_j 값은 1저자에게서만 받는다 (`verdict_results.json` 을 열지 않는다) · Claude 에게 가는 쪽지 · ZIP 에 그 숫자를 쓰지 않는다.
- 서버 (kgy · gabia · ibb) 에 접속하지 않는다 — 재계산 (예: SDCP 이온 0 팔 · 새 DBE 접점 JSON 반입) 은 명령 블록만 1저자에게.
- 서지 · 값은 원문을 확인한 litdb 정본 카드에서만 가져온다 (CLAUDE.md 규율 ⑥) — 없으면 [미확인].
- 이미 정해진 것 (§4) 은 다시 묻지 않는다 — 앞 회차 문서부터 본다.
- 공유 기록 (CLAUDE.md · 원장 · 진행 기록) 은 고치지 않는다 — 넣을 줄은 쪽지에 적는다.
