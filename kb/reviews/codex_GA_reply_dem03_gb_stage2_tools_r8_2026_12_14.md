---
title: "Codex GA 회신 — DEM 요청문 03 2단계 Σ1 이완 FX 8차 재확인 (9b17c9c30 · 169a0a2b6) — 010 판독 / 111→110 제출 / 승계 NO-GO (P0 2 · P1 2 · Q2 OK)"
date: 2026-12-14
updated: 2026-12-14
tags: [review, wad, dem, grain-boundary, lpscl, qe, estimand-card, codex, reply, letter]
letter: GA
track: wad
channel: codex
kind: reply
status: 수령 2026-12-14 (010/111·110/승계 NO-GO · FX 반례 전부 차단 · Q2 OK · 402147 완주 유지 · P0 2 · P1 2 · 원문 보존 · ZIP 197/197 검증 & 반례 5/5 재현 일치)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GA_prompt_dem03_gb_stage2_tools_r8_2026_12_14.md`
증거: `kb/reviews/codex_GA_evidence_2026_12_14/` (`SHA256SUMS` 41/41 OK · 원본 ZIP `codex_GA_evidence_2026_12_14.zip` sha256 `7c6f45c355299d8a…` · `verify.py` 197/197 OK · 변이 108/108 · 5개 GA 반례 스크립트 `9b17c9c30` 재현 일치)
처분표: `kb/reviews/claude_GA_reconcile_dem03_gb_stage2_tools_r8_2026_12_14.md`

---

**GA 판정 — (a) 010 공식 판독·DEM 인계 NO-GO · (b) 111 → 110 순차 제출 NO-GO · (c) 실패 부모 승계 NO-GO**

## P0–P3

아래 줄 번호는 `9b17c9c30` 기준입니다. 010은 합성 출력과 모의 증명 파일로, 111·110은 §19의 실제 제출 절차를 로컬 모의 명령으로 검사했습니다. 운영 중인 402147의 상태나 결과에 대한 판정은 하지 않았습니다.

### P0-1 · 010에서 한 헤더 아래 두 묶음의 원자 힘이 있으면 앞 묶음으로 R2가 뒤집힙니다

`tools/wad/gb_rigid_separation.py:2238–2268,2610–2625,4152–4157`

마지막 힘이 R2를 넘는 대조군은 DEM 승인 행이 0개였습니다. 마지막 힘 헤더 바로 아래에 직전 SCF의 원자행 156개와 빈 줄 하나만 삽입했습니다. 실제 마지막 원자행 156개와 유일한 Total force 줄은 그대로입니다. 판독기는 첫 연속 구간만 읽고 뒷부분의 합계 줄을 인정했습니다. R1이 통과하고 R2가 거짓에서 참으로 바뀌어 승인 행 1개가 생겼습니다. 러너와 감시기도 통과시켰습니다. 헤더 전체를 중복하거나 빈 줄을 빼면 거부했습니다.

**최소 수정**은 한 헤더부터 유일한 합계까지 전체를 검사해 총힘 원자번호 1…nat가 한 번씩만 나오게 하는 것입니다. 명명된 성분별 기여는 별도 문법으로 허용하세요. `ga_scf.json`의 `high_control`, `high_with_middle_atom_rows`, `named_contribution_control`로 확인할 수 있습니다.

### P0-2 · 실패한 부모에서 첫 SCF와 경계가 함께 사라지면 둘째 SCF를 첫 SCF로 승계합니다

`tools/wad/gb_rigid_separation.py:1729–1732,2549–2566,2577–2603,4113–4128`

첫 힘 때문에 G1이 멈추는 2회 SCF 부모에서 기록을 봉인하기 전에 첫 SCF 시작부터 둘째 시작 직전까지 한 구간을 제거했습니다. BFGS 요약은 2회, 파싱 결과는 1회인데 빈 카운터 목록이 순번 검사를 통과합니다. `scf_cycles_ok=False`인데 재시도가 발급되고 `first_scf_from`이 승인됩니다. G1이 통과해 승인 행도 0개에서 1개로 바뀝니다. 첫 힘 헤더부터 둘째 SCF 직전까지 빠진 경우도 같습니다. RC 7 및 JOB DONE이 있는 RC 4 양쪽에서 재현했습니다. 자식은 변경하지 않았습니다.

**최소 수정**은 발급과 판독 두 곳에서 남아 있는 BFGS 요약과 SCF·에너지 수, 이온 이동 경계와 순번을 대조하는 것입니다. 요약이 있으면 유일하고 일관돼야 합니다. 정상 1회 SCF·이동 0회의 빈 카운터는 보존하세요. 실패 부모에 성공 종료를 강제할 필요는 없습니다. `ga_retry.json`의 `control_high`, `control_one_cycle`, `gap2`, `forcegap` 및 `_done` 변형이 근거입니다.

### P1-1 · 111·110에서 03의 중간 좌표가 없어도 04가 실행되고 감시기는 완료로 봅니다

`tools/wad/run_gb_relax_ibb.sbatch:312–349` · `tools/electronic/watch_qe_chain_ibb.sh:115–152` · `tools/wad/gb_rigid_separation.py:2586–2600`

두 SCF 사이의 ATOMIC_POSITIONS 한 묶음만 제거하면 중간 좌표 수가 0이 되어 셸의 `pre_pos>0` 검사 밖으로 빠집니다. 두 면에서 모두 종료 0, 호출 4회, 영수증 4개, 감시기 green4였습니다. Python R1은 거부합니다. 확인된 영향은 04의 불필요한 실행과 거짓 완료 표시입니다. `ga_shell.json`의 `drop_one_mid_pos`, `drop_from_counter_to_scf`에 기록했습니다.

**최소 수정**은 러너·감시기 모두 N회 SCF의 N−1개 경계마다 중간 좌표를 정확히 한 번 요구하는 것입니다. 1회 SCF의 BFGS 머리말은 허용하세요. 03 오류 때 종료 4·호출 3·영수증 2·감시 보류를 양쪽에서 재확인하고 `kb/projects/dem_request03_lpscl_gb_2026_12_07.md:476,505,534`의 러너 지문을 함께 갱신하세요.

### P1-2 · 최종 좌표 뒤의 불완전한 힘 기록과 수렴문을 Python만 허용합니다

`tools/wad/gb_rigid_separation.py:2288,2611–2618,2890–2897`

최종 좌표 뒤에 힘 헤더만 추가하거나 합계 없는 힘 블록, 수렴문 한 줄을 각각 추가해도 Python R1·R2와 승인 행이 유지됩니다. 두 셸은 거부합니다. 헤더의 줄 시작 조건을 여러 줄 문자열의 처음에만 적용하고 후행 수렴문도 놓칩니다. 최종 좌표 구간 이후를 줄별로 검사하세요. `ga_scf.json`의 `after_final_header`, `after_final_force_without_total`, `after_final_conv`입니다.

### P2 · 아래 세 묶음은 별도 보완을 권합니다

- `tools/wad/run_gb_relax_ibb.sbatch:95–102,127–133,462–487,551–552` — RC 7 부모를 CPU 1개 설정으로 재개하면 계산 호출이 없는데도 done이 2로 바뀌고 기존 STOP을 잃습니다. 새 단계가 실제로 시작될 때까지 기존 두 기록을 보존하고 거부는 따로 남기세요. `ga_shell.json`의 `resume_cpu_refused`입니다.
- `tools/wad/gb_rigid_separation.py:3057–3079,1736–1739,1846–1848,3960–3962,4107–4109` — 01·02에서 STOP의 명시 RC가 0이고 완료·검사 기록은 7이어도 승계됩니다. 별도 시험에서 자식의 mixing_beta만 0.1에서 0.2로 복원해 재봉인해도 선언은 0.1인 채 통과합니다. 명시된 RC는 기존 기록과, 자식 입력은 선언한 재시도 설정과 대조하세요. `ga_retry.json`의 `_stop_wrong_rc`, `_beta`입니다.
- `tools/wad/gb_rigid_separation.py:4509–4515,8009,8077–8135,8222–8226` — `--json --summary_csv existing.csv`는 종료 2에도 이전 승인 CSV를 남깁니다. 축약한 `--legacy_p`와 증명 파일을 출력으로 중복 지정하고 잘못된 옵션을 붙이면 정리 중 증명 파일을 삭제합니다. JSON 임시 파일이 증명 파일의 하드링크이면 정상 종료하며 증명 파일도 바뀝니다. 옵션 축약을 끄고 누락 인수 처리와 입력 보호에 같은 문법을 쓰세요. 임시 파일은 새 이름으로 배타 생성하세요. `ga_cli.json`에 세 경우를 분리했습니다.

**P3** 추가 지적은 없습니다. FU의 음성 19건은 모두 승인 행 0개였습니다. 이 중 15건은 Python R1과 두 셸이 모두 거부했고 최종 좌표 관련 4건은 후속 검사에서 막혔습니다.

## Q1–Q3

**Q1 · 기존 FX 반례는 전부 차단됐습니다. 동일 결함 유형의 해제는 일부 보류합니다.** 전체 힘 블록 재삽입, 순번 2 시작과 내용만 유실된 부모, 두 면의 기존 03 오류 5종, 01·02의 발급 전 5종과 발급 후 3종을 확인했습니다. 구판이 발급한 순번 누락 자식도 현 판독기가 거부했습니다. 기존 CLI 충돌 4종, 좌표 재봉인, RC 7 후기 재개 거부, 단일 SCF 양성도 기대대로였습니다. 예전 CLI 시험의 마지막 단언은 구판의 결함을 기대해 종료 1이었습니다. 관측 JSON을 보존하고 기대값만 고쳐 같은 출력을 확인했습니다. 구형 모의 정상 출력의 BFGS 횟수도 현재 문법에 맞췄습니다.

**Q2 · 유지 확인.** 1단계 010 PBE·D3 각각 3/3 바이트 일치, R0 4/4와 재생성 파일 6/6 일치, 세 입력 봉인과 §19 지문 3/3, `fm_joint` 결합 시험이 통과했습니다. 러너 `c4c6f5ae3a30…`와 θ 코드 `b7230a7b…` 조합입니다. 판독기 547/547, 변이 도구 38/38, 러너 211/211, 감시기 202/202, 기존 분리 시험 36/36, 블록 시험 17(6)·33(15)·50(30)을 재현했습니다. 표적 변이 108/108이 검출됐고 예외로 인한 실패는 없었습니다.

**Q3 · 경로별 최소 해제조건**은 (a) P0-1과 P1-2 해소, (b) P1-1 해소와 §19 지문 재고정, (c) P0-2 발급·판독 양쪽 차단입니다. 각 경로에서 위 음성 사례와 정상 대조군을 같이 통과시키세요. FU P1-4의 작업별 전용 디렉터리와 동시 동기화·복원·재개 금지는 유지합니다. 이 판정으로 진행 중인 010의 중단이나 재계산을 요청하지 않습니다.

요청서 `169a0a2b6`의 SHA-256은 `58d4e42071352088fccc8944717b8c6d50bf8b8fef0d142f9b2668df34004faa`로 일치했습니다. 원 저장소 변경, 클러스터 제출, 2단계 과학 출력 열람은 모두 0건입니다. 동봉 ZIP의 `results/` 아래에서 사례별 기록을 확인할 수 있습니다.
