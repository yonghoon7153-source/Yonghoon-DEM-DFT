---
title: "Codex GC 회신 — Li₂S 양극 도핑 FZ 9차 재확인 (18b9808a2 · d6753bc96) — 30칸 채움·공식 봉인 GO · 0단계 진입 NO-GO (P0 1 · P1 1 · P2 1 · P3 1)"
date: 2026-12-14
updated: 2026-12-14
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, codex, reply, letter]
letter: GC
track: li2s-cathode-doping
channel: codex
kind: reply
status: 수령 2026-12-14 (30칸 채움·공식 봉인 GO · 0단계 진입 NO-GO · P0 1 · P1 1 · 원문 보존 · ZIP 93/93 검증 & 반례 4/4 재현 일치)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GC_prompt_li2s_cathode_doping_r9_2026_12_14.md`
증거: `kb/reviews/codex_GC_evidence_2026_12_14/` (`SHA256SUMS` 37/37 OK · 원본 ZIP `codex_GC_evidence_2026_12_14.zip` sha256 `0b7800c097aea938…` · ZIP 93/93 OK · 4개 GC 반례 `18b9808a2` 재현 4/4 JSON 일치)
처분표: `kb/reviews/claude_GC_reconcile_li2s_cathode_doping_r9_2026_12_14.md`

---

**GC 판정 — 30칸 채움·공식 봉인 절차 GO / 0단계 생산 진입 NO-GO.** 같은 주기 구조의 표기만 달라져도 G0 판정이 뒤집힙니다.

## P0–P3

줄 번호는 코드 `18b9808a2`의 `tools/doping/li2s_screen.py` 기준입니다. 아래 수치는 합성 입력으로 확인한 검사 사례입니다.

**P0 · G0② 셀 확인이 빠지거나 좌표 표기에 따라 달라집니다.** 3083–3099, 3636–3658, 8051–8054행. 카드 101행의 방법별 고정셀을 원자 간 거리만으로 확인할 수 없습니다.

- `gc_cells.py`의 `CuI_cstar_DFT_both`에서 forward를 봉인 UMA 대신 DFT 격자로 만들면 거부됩니다. 좌표와 기하 해시를 유지한 채 `cell_A`와 `a_conv_A`만 뺀 `CuI_cstar_DFT_none`은 G0 통과·G1 pass입니다. 두 축을 반대 방향으로 변형해 최근접 거리를 보존한 비정방 셀에서도 같습니다. reverse의 `NEB_Zr_final`에서도 1% 팽창 셀의 필드 누락을 놓칩니다. 별도 QE 원본까지 잘못된 E4는 G1에서 보류됐습니다.
- `gc_periodic.py`에서는 두 격자 필드를 모두 올바르게 명시합니다. 8c를 각 축으로 ±0.03 Å 옮긴 `shift`는 G0② 탈락입니다. 이 상태에서 4a 원자에 셀 벡터 하나만 더한 `shift_image`는 G0 통과·G1 pass입니다. 두 입력의 셀 해시는 같고 분수좌표 차이의 정수 잔차는 최대 2.23×10⁻¹⁶ 미만입니다. 3093행에서 주기경계를 고려하지 않고 거리를 계산해 유효한 쌍이 사라지면 3099행이 DFT 기본값을 반환합니다.
- **최소 수정** 공식 판독에서 각 힘 행의 실제 셀 행렬 또는 그 행에 결속된 원본 셀을 필수화하세요. forward는 host.uma, reverse는 host.dft와 대조하고 누락은 보류하세요. 좌표와 자리 대응은 봉인 셀의 최소 이미지로 검사하고 결합 길이 추정은 진단용으로만 남기세요. 명시 셀과 좌표가 함께 모순되는 기존 반례도 계속 거부해야 합니다.

**P1 · E3 원문 경계의 정밀도 손실.** 319–327, 4014–4038, 7823–7825, 8041행. `gc_hops.py`의 `lower_json_raw`에서 선택 홉·요약·DFT를 JSON 숫자 `0.49999999999999999`, `0.5`, `0.6`으로 쓰면 원문 차이는 0.10000000000000001입니다. 입력 시 첫 숫자가 0.5로 바뀌어 G0⑥과 G1이 통과합니다. 직접 비교 28건은 기대와 일치했고 원문 시험 8건 중 6건에서 차이가 났습니다. 일반적인 Python float 직렬화 경계는 정상입니다. E3 후보·요약·DFT의 숫자 토큰을 Decimal로 보존하거나, 지원 정밀도 밖이라 값이 달라지는 토큰을 판독 전에 거부하세요.

**P2 · 선택 목록의 선택적 필드.** 991–1004행. `gc_formula.py`의 `selected_no_theoretical`은 모의 mp-203에서 selected의 theoretical만 제거해도 공식 검증을 통과합니다. docs로 재선택하면 포함되고 selected만 재사용하면 빠집니다. docs를 출처로 쓰는 공식 결과의 오류는 확인되지 않았습니다. 재사용 시 docs에서 해당 필드를 복원하거나 필수화하세요.

**P3 · 저장 중단 시 원본 손실.** 7828–7830, 7996–8001행. 입력 검증 거부 시 기존 파일은 보존됩니다. 검증 성공 후 json.dump에 OSError를 주입하면 기존 파일이 0바이트가 됩니다. 같은 디렉터리의 임시 파일에 완전히 쓴 뒤 os.replace로 교체하세요.

## Q1–Q3

**Q1.** FZ P0-1은 닫혔습니다. Li1.9S와 S 공급이 부족한 Li19S10은 거부됐고 S 공급을 갖춘 정수식은 통과했습니다. P0-2는 명시 셀 반례만 닫혔고 P1은 기존 반올림 사례가 닫혔으나 위 입력 경계가 남습니다. P2 두 건과 P3의 기존 반례는 닫혔습니다. 중첩·평면 등가 홉 6건 모두 통과했습니다. extract_gap.py(30d0933b…)와 dissolution_energy.py(59d0cad6…)는 이전과 바이트가 같습니다.

**Q2.** (a) GO입니다. 실물 MP 원본·PP로 30칸을 채우고 공식 검사와 봉인 재검증을 통과해야 합니다. 이번에는 빈 템플릿과 모의 자료로 절차를 검증했습니다. (b) NO-GO입니다. 순위 전용 P1 세 건은 계속 분리합니다.

**Q3.** 0단계 해제에 필요한 수정은 위 P0와 P1입니다. 누락·오격자 보류, 주기적으로 동등한 표기의 같은 판정, 정확한 E3 등호 통과와 초과 거부를 CLI로 재확인하세요. P2·P3는 봉인을 막지 않습니다.

문서 d6753bc96의 요청문 SHA-256 및 기준 파일 8개를 확인했습니다. 도구 자체시험 6종과 FZ 신규 변이 15건을 확인했습니다. 전체 변이 167건을 재실행하지는 않았습니다. 과거 DFT-forward 대조군은 원문에서 거부됐고 UMA-forward로 정정한 대조군과 별도로 보존했습니다. 저장소 변경, 생산 계산, MP 실조회는 없었습니다.
