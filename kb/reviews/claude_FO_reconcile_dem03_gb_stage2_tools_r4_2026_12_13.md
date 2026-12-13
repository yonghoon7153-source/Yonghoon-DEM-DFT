---
title: "FO 처분표 — DEM 요청문 03 2단계 Σ1 이완 FL 4차 재확인 (Codex FO · 987bf17d1 / 73697f0f5) 대조 및 단계별 처분 계획"
date: 2026-12-13
updated: 2026-12-13
tags: [review, wad, dem, grain-boundary, lpscl, qe, estimand-card, reconcile, letter]
letter: FO
track: wad
channel: claude
kind: reconcile
status: agy 정리 2026-12-13 (⚑ 일요일 Claude 재검 · 4/4 반례 스크립트 JSON 100% 재현 일치 · Q2 GO · 111/110 PP 불변성 1건 확보 시 순차 제출 가능)
confidence: high
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_FO_prompt_dem03_gb_stage2_tools_r4_2026_12_13.md`
회신 (Codex · 12-13 · `987bf17d1` / `73697f0f5` · **010 공식 판독 NO-GO / 111→110 순차 제출 조건부 GO · Q2 GO**): `kb/reviews/codex_FO_reply_dem03_gb_stage2_tools_r4_2026_12_13.md`
증거: `kb/reviews/codex_FO_evidence_2026_12_13/` (`SHA256SUMS` 24/24 OK · 원본 ZIP sha256 `6a9a6e84be1e3814…`)

> **⚑ agy 정리 — 일요일 Claude 재검.** (⛔ 본 문서에 `W` 수치 미기재)
> - **독립 재현 (`73697f0f5`)**: `pinned_files.json` 10/10 SHA-256 & 55/55 Git 객체 일치 ✓ · 4개 FO 스크립트(`fo_carry` · `fo_legacy` · `fo_more` · `fo_submit`) **JSON 4/4 완전 일치 재현** ✓.
> - **큰 진전**: **Q2 = GO** (1단계 `010` 3/3 · R0 4/4 · 봉인 6/6 바이트 일치 · Slurm `--export` & `--parsable` & 두 SHA 필수화 공식 문서 정합 확인) · **가동 중 `402147` 중단 근거 없음**.
> - **제출 vs 판독 분리**: ① **`111`/`110` 제출용**: 러너 `P1-3`(작업 전용 검증 PP 복사본 `$RR/pseudo_local` + 영수증 발급 직전 재검증 + 불일치 이력 재개 금지) **1건**만 닫으면 순차 제출 조건 충족 / ② **`010` 공식 판독용**: `P0-1`(들여쓰기 `ATOMIC_POSITIONS`/초기표 단일/final 유일) + `P0-2`(재시도 부모 잡·승계 단계 성공 증명 + 정확한 `010_0.25` 이름 핀) + `P1-1`/`P1-2`/`P1-4` + `P2`.

## 1. FO 지적 대조 및 처분표

| 항목 | 심각도 | 대상 | 우리 재현 (`73697f0f5`) | 처분 (최소 수정) |
|---|---|---|---|---|
| **① `stress` 공백 2칸 들여쓰기 `ATOMIC_POSITIONS` 이동 좌표 · 2중 초기표 · `End final` 뒤 좌표 통과** (`gb_rigid_separation.py:1006,1044,1101–1109,2651–2668`) | **P0** | 010 판독 (공용 · FP P0-3 과 동일 계열) | **재현됨** (`fo_more.json` · `fo_carry.json`) | 공백 허용 정규식으로 원문 표지(`! total energy`, `ATOMIC_POSITIONS`, 초기표, final 블록) 전수 계수 · `stress` 이온 좌표 블록 전면 거부 · `open`/`gb` 최종 좌표 유일 final 구간 강제 |
| **② 재시도 승계 시 부모 잡/단계 성공 증명 누락 · 이름 변형(`010_0.25_copy`) 핀 우회** (`gb_rigid_separation.py:2284–2289,2450–2459`) | **P0** | 010 판독 | **재현됨** (`fo_legacy.json`) | 정확한 승인 이름(`010_0.25` 등) + 승인 핀 결합 · 재시도 승계 시 부모 잡·원봉인·승계 단계 성공 증명과 출력 해시 동시 검증 |
| **③ `SHA256SUMS` 1줄 축소 통과 & `FileNotFoundError` 시 이전 CSV 잔존** (`gb_rigid_separation.py:2101–2111,5859–5883`) | **P1** | 010 판독 | **재현됨** (`fo_more.json` · `fo_legacy.json`) | 모드별 필수 파일 집합(`manifest.json`, `R0.txt`, `PSEUDO_SHA256`, 전 `NN_*.in`) 완전 대조 · 읽기/예외 실패 시에도 기존 `--summary_csv`/`--json` 무효화 |
| **④ `stress`/`c-scan` 입출력 동시 이동 재봉인 통과** (`gb_rigid_separation.py:2518–2644,2931–2947`) | **P1** | 010 판독 | **재현됨** (`fo_carry.json`) | 승인된 부모 끝 구조에서 파생 `stress`/`c-scan` 입력의 셀·원소·좌표를 독립 재구성 대조 |
| **⑤ 마지막 MPI 실행 중 공유 UPF 교체 허용 (재개 시 잘못된 영수증 재사용)** (`run_gb_relax_ibb.sbatch:156,242–316`) | **P1** | **111/110 제출 (단독 조건)** | **재현됨** (`fo_submit.json`, 양면 동일) | 단계 시작 전 검증된 UPF를 작업 전용 `pseudo_local/` 로 복사해 `ESPRESSO_PSEUDO="$RR/pseudo_local"` 고정 + 영수증 발급 직전 목록·실파일 재검증 + 불일치 이력 단계 재개 차단 |
| **⑥ 강체 `d10` 출력 → `d08` 복사 재영수증 G2 통과** (`gb_rigid_separation.py:2880–2884,3013–3021`) | **P1** | 111/110 판독 | **재현됨** (`fo_carry.json`) | 강체 `d08`/`d10` 두 점에도 입력명·셀·초기 좌표·단일 SCF 검증 적용 |
| **⑦ P2 5건 + P3 1건** (`{}`/`{"stress":{}}` 장부 · R0 모순 행/역순 로그 · 응력 단위열/대각합 일치 · 감시기 중복 RC/빈 SHA256SUMS · 변이 예외 별도 집계 · §19 응답 불명확 시 "접수 여부 미확인" 문구) | **P2/P3** | 운영 | **재현됨** (`fo_more`/`fo_legacy`/`fo_carry`/`fo_submit`) | 판독기·감시기·변이 도구·§19 함께 보강 |

## 2. 다음 순서
- 사용자 진행 갈래 확정 뒤 수정 착수 (실행기 PP 불변성 + 공용 판독기 P0/P1).
