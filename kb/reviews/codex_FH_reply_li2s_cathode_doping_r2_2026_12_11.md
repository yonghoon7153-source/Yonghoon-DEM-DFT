---
title: "Codex FH 회신 — Li₂S 양극 도핑 FE 좁은 재확인 (07ba98dae · c82d967d3) — NO-GO (30칸 수집·입력 GO · 봉인/Stage 0 보류 · P0 4 · P1 3 · P2 1)"
date: 2026-12-11
updated: 2026-12-11
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, codex, reply, letter]
letter: FH
track: li2s-cathode-doping
channel: codex
kind: reply
status: 수령 2026-12-11 (NO-GO · 30칸 수집·입력 GO · 봉인/Stage 0 보류 · 원문 보존 · 반례 5스크립트 100% 재현 일치)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_FH_prompt_li2s_cathode_doping_r2_2026_12_11.md`
증거: `kb/reviews/codex_FH_evidence_2026_12_11/` (`SHA256SUMS` 13/13 OK · 원본 인계 ZIP `Codex_FH_c82d967d3_evidence.zip` sha256 `eb0a9e18bf903020…` · 5개 반례 스크립트 `~/wt_agy_1209` `07ba98dae` 100% 바이트 재현 일치)
처분표: `kb/reviews/claude_FH_reconcile_li2s_cathode_doping_r2_2026_12_11.md`

---

# Codex FH · Li₂S 양극 도핑 FE 재심

**NO-GO — 30개 빈칸의 자료 수집·입력은 GO입니다. 최종 봉인과 Stage 0 생산 실행은 보류합니다.** 아래 수치 예시는 모두 합성 시험입니다.

검토는 `agy/evac-2026-12-09@c82d967d3655c6f85d5c3c135d7f2231fc5e1ab6`, 계산 코드와 카드는 `07ba98dae4cc6b41a3f05adcca3167122cb9fc6e`로 고정했습니다. 두 커밋 사이에는 요청서·색인·인계 기록만 바뀌었습니다. 요청서의 SHA-256 여덟 개가 모두 일치했습니다. FE 이후 기존 카드 키의 값은 전부 그대로이고, 사전등록 개정 한 항목만 추가됐습니다. 매니페스트는 카드 지문만 바뀌었습니다. 실제 `manifest-check`는 빈칸 30개를 보고했고 미봉인 상태입니다.

## 문항별 회신

| 문항 | 판정 | 확인 결과 |
|---|---|---|
| Q1 · FE 지적 전체 해제 | 부분 해제 | FE 12개 사례는 모두 새 기대값으로 재현했습니다. 같은 부류의 다른 입력에서 B₀ 봉인, G0 힘 표본, 구조·경로 선정, E4 판독, 승인·후속 인계가 여전히 잘못된 결과를 냅니다. 3³→4³의 원래 동등 대표 쌍과 탈출 미정 시 far-KRA 분기는 수정됐습니다. |
| Q2 · 원본 판독기와 래퍼 | 원본 보존 OK · 래퍼 변경 | 원본과 b2o3 FP_LIST의 지문이 같았습니다. Li₂S 래퍼는 생성기가 주문한 high 출력은 거부하고, 구조나 k경로를 입증하지 못한 출력은 받아들입니다. |
| Q3 · 종전 FE의 Q4/Q6/Q7 | Q4 OK · Q6 미해제 · Q7 정책 OK | 고정 분해 반응의 방법 간 일치, DFT 6잡 상한은 명료합니다. Q6은 정상 CLI에서 우회됐습니다. Q7 개정의 PBE 전용 중단 규칙은 채택 가능하며 §2의 옛 물리적 단정은 삭제 또는 폐기 표지가 필요합니다. |
| Q4 · 실행 | 입력 GO · 봉인 NO-GO · Stage 0 NO-GO | 봉인의 직접 해제조건은 E(V)와 저장 B₀·V₀ 대조입니다. Stage 0은 G0, E4, Q6 및 실제 계획 대상과 판독의 일치를 고친 뒤 여는 것이 타당합니다. |

## 재현과 최소 수정

1. **P0 · E(V)가 저장값을 뒷받침하지 않아도 봉인됩니다.** D11 부피 일정 오류는 거부했지만, 같은 정상 부피 7개에 에너지 6개만 남긴 기록, 7개 쌍은 그대로 두고 B₀만 두 배로 바꾼 기록을 모두 봉인하고 재검증했습니다. `b0-fit`에는 7점 검사가 있지만 다른 경로로 채운 필드가 그 결과임을 `manifest-seal`은 확인하지 않습니다. 봉인·재검증 때 유한한 일곱 쌍에 기존 적합 함수를 적용해 B₀·V₀를 대조하세요. [li2s_screen.py:628](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/07ba98dae4cc6b41a3f05adcca3167122cb9fc6e/tools/doping/li2s_screen.py#L628) · [적합 함수](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/07ba98dae4cc6b41a3f05adcca3167122cb9fc6e/tools/doping/li2s_screen.py#L1878)
2. **P0 · G0가 빠진 원자를 눈치채지 못합니다.** Cu/I 합성 80원자의 같은 기하에서 두 힘 배열의 마지막 한 행을 함께 누락시키자 G0가 실패에서 통과로 바뀌었습니다. 역할은 전후 모두 전방 11·역방 8로 표시됐습니다. 힘 단위 누락도 통과했고 명시적으로 다른 단위는 거부됐습니다. 각 역할의 기하에서 원자 수·순서·국소 인덱스를 정하고 두 힘 배열 및 단위를 그 기준에 대조하세요. [li2s_screen.py:1430](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/07ba98dae4cc6b41a3f05adcca3167122cb9fc6e/tools/doping/li2s_screen.py#L1430)
3. **P0 · E4 래퍼가 정상 QE 출력을 거부하고 다른 k경로를 허용합니다.** 생성기는 SCF·NSCF에 `verbosity='high'`를 씁니다. QE 7.4.1은 같은 격자를 Cartesian과 결정 좌표로 한 번씩 쓰는데 래퍼는 두 표의 행을 더합니다. 정상 2점 출력은 4점으로 세어 거부됐습니다. 반대로 점 수·밴드 수·밀도 경로가 같은 다른 k경로는 고정 격자 NSCF로 통과했습니다. 표와 실제 고유값 블록의 k 식별자·좌표·가중치를 각각 검사하고 SCF의 Gaussian 금속 검사와 NSCF의 고정점유·목표 격자를 실행 입력에 대조하세요. [li2s_screen.py:1229](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/07ba98dae4cc6b41a3f05adcca3167122cb9fc6e/tools/doping/li2s_screen.py#L1229) · [k점 행 수 검사](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/07ba98dae4cc6b41a3f05adcca3167122cb9fc6e/tools/doping/li2s_screen.py#L1258) · [실제 입력 생성](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/07ba98dae4cc6b41a3f05adcca3167122cb9fc6e/tools/sei/build_neb_inputs.py#L1117) · [QE 7.4.1 표 출력](https://github.com/QEF/q-e/blob/qe-7.4.1/PW/src/summary.f90#L325-L346)
4. **P0 · 다른 구조 또는 수렴 실패 좌표가 후속 입력으로 넘어갑니다.** 양 출력에 구조표가 모두 없으면 SCF↔NSCF가 같은 구조로 인정되는 반면, 서로 다른 완전한 구조표는 정상 거부됐습니다. 별도 시험에서는 최종 세그먼트에 BFGS 실패가 명시됐는데도 좌표 블록과 `JOB DONE`이 있으면 `relaxed_rows`가 좌표를 반환했습니다. `nat`개 원소·좌표와 셀 축이 있는지 먼저 검사하고, 최종 relax의 양성 수렴 표지 및 명시적 실패를 구분하세요. [구조 지문](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/07ba98dae4cc6b41a3f05adcca3167122cb9fc6e/tools/doping/li2s_screen.py#L1172) · [지문 대조](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/07ba98dae4cc6b41a3f05adcca3167122cb9fc6e/tools/doping/li2s_screen.py#L1295) · [build_neb_inputs.py:1044](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/07ba98dae4cc6b41a3f05adcca3167122cb9fc6e/tools/sei/build_neb_inputs.py#L1044) · [QE 7.4.1 BFGS 종결 문구](https://github.com/QEF/q-e/blob/qe-7.4.1/Modules/bfgs_module.f90#L1104-L1115)
5. **P1 · Q6은 입력이 중복돼 정상 판독 명령에서 건너뛸 수 있습니다.** G0가 확인한 DFT 자리 차이가 −0.04 eV/cell이고 두 자리의 E4 판정이 엇갈린 합성 사례에서, 같은 차이를 G1에도 전달하면 `user_decision`이었습니다. G1의 중복 필드만 생략하면 `pass`가 되고 Mg가 Stage 2 목록에 올랐습니다. 다른 시험에서는 자동 종료로 바뀌었습니다. G0가 검증한 두 자리 차이를 직접 쓰고, 각각 다른 자리의 E4·단위와 연결하세요. 두 자료 중 하나가 빠지면 미판정이어야 합니다. [G0의 자리 차이](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/07ba98dae4cc6b41a3f05adcca3167122cb9fc6e/tools/doping/li2s_screen.py#L1499) · [gate_g1](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/07ba98dae4cc6b41a3f05adcca3167122cb9fc6e/tools/doping/li2s_screen.py#L1578) · [판독 진입점](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/07ba98dae4cc6b41a3f05adcca3167122cb9fc6e/tools/doping/li2s_screen.py#L2947)
6. **P1 · 일부 자료나 다른 연구의 비준이 후속 승인으로 처리됩니다.** G4 전체 생략은 막혔지만 작은 셀의 입력만 주고 큰 셀 자료를 뺀 경우, 또는 후보의 G3 응력을 뺀 경우에도 합성 Mg가 Stage 2에 올랐습니다. Q6이 실제로 `user_decision`을 낸 경우에도 다른 입계 연구의 활성 결정 ID와 입력자가 적은 `proceed`를 주면 같은 인계가 나왔습니다. 결정 원장의 대상·행동·해당 판정과의 연결을 검증하고, G3·G4는 양쪽 실자료로 재판독하거나 그 후보의 명시적 면제만 허용하세요. [결정 확인](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/07ba98dae4cc6b41a3f05adcca3167122cb9fc6e/tools/doping/li2s_screen.py#L445) · [후속 순위](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/07ba98dae4cc6b41a3f05adcca3167122cb9fc6e/tools/doping/li2s_screen.py#L1779) · [G4 입력 경로](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/07ba98dae4cc6b41a3f05adcca3167122cb9fc6e/tools/doping/li2s_screen.py#L2951)
7. **P1 · 후보·홉 누락 검사가 선택 입력입니다.** 예상 목록을 주면 누락을 거부했습니다. 같은 목록을 생략하고 더 낮은 후보·홉 하나를 빼면 잘못된 C*가 `complete=True`가 되고 탈출 최솟값도 `ok`가 됐습니다. 생산 판독에서 봉인한 계획 ID를 반드시 넘기세요. [C*](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/07ba98dae4cc6b41a3f05adcca3167122cb9fc6e/tools/doping/li2s_screen.py#L881) · [탈출 홉](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/07ba98dae4cc6b41a3f05adcca3167122cb9fc6e/tools/doping/li2s_screen.py#L1070)
8. **P2 · Q7 옛 문장의 효력 표시.** 개정은 PBE 전용 중단 정책과 Stage 0 HSE 제외를 명시합니다. 이전 §2의 “+U로 더 강해질 뿐”은 그대로 읽힙니다. 이 문장에 폐기 표지를 붙이거나 현행 설명에서 빼면 됩니다. 추가 HSE 계산은 해제조건이 아닙니다. [카드 §2](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/07ba98dae4cc6b41a3f05adcca3167122cb9fc6e/db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json#L61) · [결과 전 개정](https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT/blob/07ba98dae4cc6b41a3f05adcca3167122cb9fc6e/db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json#L322)

## 시험 범위와 첨부

보관된 FE 스크립트를 그대로 실행하면 첫 G0 거부 기록의 출력 구문이 `mae_per_group` 키를 찾지 못해 중단합니다. 같은 원본을 다시 읽어 출력과 기대 예외 수집만 감싼 `replay_fe.py`로 동일한 12개 입력을 모두 독립 판정했습니다. `fe_replay.json`에 상태를 담았습니다.

자가시험은 Li₂S 112/112, 궤도 40/40, NEB 133/133, 용해에너지 34/34, extract_gap PASS, 변이 하네스 18/18입니다. Q6 변이 하나도 해당 Q6 시험이 잡았습니다. 전체 198개 변이는 이번 좁은 재심에 다시 돌리지 않았습니다. b2o3 전자구조 자가시험은 로컬 Linux에서 45/45, Windows에서는 42/45였습니다. Windows에서 실패한 세 음성 시험은 이 재심에서 원인을 확정하지 않았습니다. 공유 판독기의 바이트는 FE 및 b2o3 실행 지문과 같습니다.

모든 과학적 반례는 합성 자료입니다. 생산 UMA·DFT·MP 실행과 저장소 브랜치 수정은 없었습니다. **최종 판정 · NO-GO.**
