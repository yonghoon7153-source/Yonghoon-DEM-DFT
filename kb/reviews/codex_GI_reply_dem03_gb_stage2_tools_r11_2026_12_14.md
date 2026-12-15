---
title: "Codex GI 회신 — DEM 요청문 03 2단계 Σ1 이완 GG 11차 재확인 (105308532 · 8eefa098d) — ✅ 010 GO · 111→110 조건부 GO(FU P1-4) · 실패 부모 승계 GO (추가 재승인 불필요)"
date: 2026-12-15
updated: 2026-12-15
tags: [review, wad, dem, grain-boundary, lpscl, qe, estimand-card, codex, reply, letter]
letter: GI
track: wad
channel: codex
kind: reply
status: 수령 2026-12-15 (✅ 전 경로 최종 GO — 010 GO · 111→110 조건부 GO(FU P1-4 운영만) · 승계 GO · P0/P1/P3 0건 · 추가 재승인 불필요 · ZIP 241/241 & 반례 4/4 JSON 일치)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GI_prompt_dem03_gb_stage2_tools_r11_2026_12_14.md`
증거: `kb/reviews/codex_GI_evidence_2026_12_14/` (`SHA256SUMS` 52/52 OK · 원본 ZIP `codex_GI_evidence_2026_12_14.zip` sha256 `a6690561c93d4a80…` · ZIP 241/241 OK · 4개 GI 반례 `105308532` 재현 4/4 JSON 일치)
처분표: `kb/reviews/claude_GI_reconcile_dem03_gb_stage2_tools_r11_2026_12_15.md`

---

**GI 판정 — (a) 010 완료 후 공식 판독·자동 인계 GO · (b) 111 → 110 순차 제출 조건부 GO(FU P1-4 유지) · (c) 실패 부모 승계 GO.**

## 남은 지적

P0·P1·P3 없음. 아래 P2 두 건은 정상 출력의 수치 오류를 보인 사례가 아니며 이번 승인에는 영향을 주지 않습니다.

- **P2-1** `gb_rigid_separation.py:2415,2474` · `run_gb_relax_ibb.sbatch:518–530` · `watch_qe_chain_ibb.sh:302–314`. 정상 총힘 행 끝에 다른 `Total force = …`를 같은 줄로 붙이면 첫 값만 확인합니다. 합성 010 stress·open 각각에서 두 셸과 Python 모두 통과하고 인계 1행이 나왔습니다. 다른 줄로 붙이면 모두 거부됩니다. 정상 `Total SCF correction` 접미사를 허용하면서 총힘 표지는 한 줄에 한 번만 받으세요.
- **P2-2** `run_gb_relax_ibb.sbatch:330–332,611–612` · `watch_qe_chain_ibb.sh:114–116,395–396`. 03에서 원자 힘 한 행을 빼고 정확한 원자 수 헤더를 힘 블록 뒤로 옮기면 두 면 모두 04까지 실행되고 감시기는 완료로 표시합니다. Python은 입력 원자 수로 검사해 인계를 막습니다. 두 셸의 최종 검사에서 `f_ref_nat`과 `nat`을 다시 대조하세요.

## Q1–Q3

**Q1. GG 세 건 모두 기존 재현 조건에서 해제합니다.** 010 결측·불일치 10건 모두 R1 및 두 셸 거부, 인계 0행입니다. 양면 03 반례 11종은 각각 종료 4, 영수증 2개, 04 호출 0회였습니다. 자식의 설정 위치 이동 6건은 승계되지 않았고 정상 재시도와 주석은 통과했습니다. 중복 BFGS 요약과 단계 상한 초과도 차단했습니다. GG·GD 대조와 마감본 힘 검산 17건을 확인했습니다. 위 두 비정형 출력까지 자동 거부한다는 보장은 없습니다.

**Q2. 보존됐습니다.** 1단계 010 PBE·D3 각각 3/3 바이트 일치, R0 4/4 판정 재현과 봉인 파일 6/6 일치, 입력 세 폴더와 §19 476·505·534행의 `a2c302fdae8c…`, `fm_joint` 연동을 확인했습니다. 판독기 574/574, 변이 도구 자체 시험 38/38, 실행기 312/312, 감시기 229/229, 손 변이 176/176 검출, 예외 0건입니다.

**Q3.** (a) 402147 완료 후 기존 게이트에 합격한 결과만 자동 인계합니다. (b) §19의 111(3 GPU) → 110(4 GPU) 순서를 지키고, 잡별 전용 디렉터리와 읽기 전용 `pseudo_local`을 사용하며 동시 동기화·복원·재개를 금지합니다. (c) 실패 부모의 기존 증빙과 입력 검사를 통과한 경우 승계 가능합니다. 새 선행 수정은 없습니다.

코드 `105308532` · 요청문 `8eefa098d` · 요청문과 지정 파일 10개 SHA-256 일치. 2단계 출력은 합성 자료로만 시험했습니다. 실제 402147의 완료 여부나 결과 합격은 판정하지 않았습니다. 클러스터 제출과 저장소 변경은 없습니다.
