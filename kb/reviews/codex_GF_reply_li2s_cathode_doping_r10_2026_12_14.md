---
title: "Codex GF 회신 — Li₂S 양극 도핑 GC 10차 재확인 (6463ae555 · dcc92997d) — 공식 봉인 GO 유지 · 0단계 조건부 GO (별도 11차 재심 불필요 · _dec_sub 4줄 해제조건)"
date: 2026-12-14
updated: 2026-12-14
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, codex, reply, letter]
letter: GF
track: li2s-cathode-doping
channel: codex
kind: reply
status: 수령 2026-12-14 (공식 봉인 GO 유지 · 0단계 조건부 GO · P0 해소 · 별도 11차 재심 불필요 · _dec_sub 4줄만 · ZIP 108/108 & 반례 6/6 JSON 일치)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GF_prompt_li2s_cathode_doping_r10_2026_12_14.md`
증거: `kb/reviews/codex_GF_evidence_2026_12_14/` (`SHA256SUMS` 44/44 OK · 원본 ZIP `codex_GF_evidence_2026_12_14.zip` sha256 `4d8a998dfcfad249…` · ZIP 108/108 OK · 6개 GF 반례 `6463ae555` 재현 6/6 JSON 일치)
처분표: `kb/reviews/claude_GF_reconcile_li2s_cathode_doping_r10_2026_12_14.md`

---

**GF 판정 — 30칸 채움·공식 봉인 GO 유지 / 0단계 진입 조건부 GO입니다. 해제조건은 E3에서 0을 뺄 때의 정밀도 보존 한 건입니다.**

## P0–P3

줄 번호는 `6463ae555`의 `tools/doping/li2s_screen.py` 기준입니다.

**P0 · 공식 판독에서 기존 반례 해소.** `gc_cells` 27건 중 기준 입력만 G1 pass입니다. `gc_periodic`의 base·shift·shift_image는 모두 G0②와 G1을 통과했습니다. 추가로 세 역할에서 셀 누락, 전단, 원자 순서 교환, 실제 좌표 불일치를 차단했습니다.

**P1 · 337–338, 4101–4104행.** 한 피연산자가 0이면 동적 정밀도를 적용하기 전에 `da - db`를 반환합니다. 선택 홉과 UMA 요약이 모두 0이고 DFT 원문이 `0.10000000000000000000000000001`이면 실제 차이가 0.10을 넘는데 기본 28자리로 반올림되어 G0⑥과 G1이 통과했습니다. 일반적인 17자리 입력에서는 재현되지 않았습니다. 실질적인 물리 차이는 무시할 정도지만, 사전등록된 원문 비교를 보증한다는 조건에는 어긋납니다.

**P2 · 비차단.** 3476–3479, 3679행에서 직접 API에 `require_cell=False`를 주면 봉인 자료도 셀 누락을 허용합니다. 공식 CLI는 이 옵션을 쓰지 않습니다. 3660–3665행은 UMA·DFT 중 한쪽만 다른 주기 이미지를 쓰면 같은 구조도 거부하므로 세 좌표 배열을 같은 이미지로 내보내세요. 1389–1393행은 `what`이 없는 혼합 자료에서 다른 계에 `xyz_file`이 있어도 한 계의 전면 누락을 허용합니다. 전체 원본에서 필수 여부를 한 번 계산하면 됩니다. 1023–1029행의 `energy_above_hull`은 0과 0.0을 동등한 수로 받으므로 설명도 수치 일치로 한정하세요.

**P3 · 8108–8112행.** JSON 작성 및 교체 실패 시 원본은 보존됐지만, `fsync`가 EIO 또는 ENOSPC로 실패하면 성공을 반환하고 원본을 교체합니다. 이 오류도 외부 예외 처리로 넘겨 교체를 중단하세요.

## Q1–Q3

**Q1.** GC 원반례는 모두 해소됐습니다. E3 직접 28건·원문 8건, FE 12건·FK 17건과 도구 자체 시험 6종을 확인했습니다. GC 신규 변이 10/10을 검출했고, 전체 178건은 재실행하지 않았습니다. `extract_gap.py`·`dissolution_energy.py`는 GC와 바이트 동일합니다. 과거 기대값에서 멈춘 시험 여섯은 별도 대조했습니다. 추가 경계는 위 P1이 남습니다.

**Q2.** 공식 봉인은 GO 유지, 0단계 진입은 조건부 GO입니다. 빈 템플릿과 합성 자료로 절차를 평가했고 실제 봉인·생산 계산·저장소 변경은 하지 않았습니다. 순위 전용 P1 세 건은 계속 분리합니다.

**Q3.** `_dec_sub`에서 `db == 0`이면 `da`, `da == 0`이면 `db.copy_negate()`를 반환하세요. 메모리에서 이 분기만 바꾸자 유리수 기준 CLI 대조 15건의 불일치가 5건에서 0건으로 줄었고 기존 28+8건과 0을 포함한 산술 대조 432건도 일치했습니다. 이 변경과 회귀시험 통과로 해제할 수 있습니다. 문턱 변경이나 추가 생산 계산은 필요 없습니다.
