---
title: "GM 처분표 — DEM 요청문 03 GL 고친 묶음 재확인 (Codex 한 곳 · 951ee1440) — 회수 자동 전송 NO-GO · P1 셋 (누출 · 가림 전 PP 신원 · c-scan 합) · 111 은 현장 원본 먼저 보존"
date: 2026-12-17
updated: 2026-12-17
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, codex, reconcile, letter]
letter: GM
track: wad
channel: codex
kind: reconcile
status: 처분 초안 (서브 12-17) — 고친 묶음 GN 으로 · 사용자 결정 둘 (§4)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GM_prompt_dem03_gl_fix_bundle_2026_12_17.md` (Codex 한 곳 · agy 토큰 없음 · 사용자 12-17)
회신 (Codex): `kb/reviews/codex_GM_reply_dem03_gl_fix_bundle_2026_12_17.md` · 증거 `kb/reviews/codex_GM_reply_evidence_2026_12_17/` (35 파일 · SHA256SUMS 일치 · 시험용 주소만)

> 반박 두 곳 규칙의 예외 — 이번엔 Codex 한 곳이라 '엇갈림' 칸이 없다. '우리 재현' = **판독** (지적한 줄을 읽어 그 길이 열려 있음을 확인) · **증거** (Codex 증거 JSON 을 읽음) · 실행 재현은 고칠 때 음성 시험으로 남긴다.
> ⛔ `W` · `ΔW` · `σ̄` 수치 금지 (위치만).

## 1. 판정 (M6)

| 칸 | Codex | 처분 |
|---|---|---|
| (i) 111 · 110 · 010r1 회수 v2 | **자동 push NO-GO** — 111 현장 사본은 먼저 보존해도 됨 · 전송 전 원본 PP 경로 · 누출 · 최종 커밋 파일 · 바이트 확인 · 010r1 회수용 EXP 채움 | 111 이 큐를 떠나면 **현장 원본 보존 블록** (전송 없음) → P1-1 · P1-2 · P2 (최종 커밋 · FETCH_HEAD) · P3 (EXP) 고친 뒤 회수 |
| (ii) 세 잡 자동 판독 | 조건부 GO — 위 검사를 통과한 회수본 · RAW 전수 대조 · 자동 증명 경로만 · 010r1 의 01 은 구 실행기 증거 수준 · 수동 `--legacy_proof` 금지 | 그대로 받는다 (수동 경로 거부는 P2 고침에 넣는다) |
| (iii) 010r1 · 110 제출 | 각각 조건부 GO — 111 이 큐에서 빠진 뒤 한 번에 한 잡 · 큐 조회와 판별 성공을 둘 다 확인 · 작업 폴더 한 세션 독점 · 110 은 1저자 위험 수용 뒤 `OK110=1` · 010r1 은 발급된 입력 그대로 | 큐 판별 오류 2 (P2) 고친 뒤 제출 블록을 준다 · 110 은 `OK110=1` 그대로 |
| (iv) θ V1 | `--check` GO · `--run` 조건부 GO · §4 자동 push NO-GO · §5 판정 조건부 GO — 전용 코드 사본 · 실제 실행 결속 · 회수 커밋 · 정확한 체크포인트 필드 대조 · 전체 일괄 보류 | kgy 에서 ④ GPU 조회가 막힌 것 (12-17 · 진단 블록 줌) 과 같이 고친다 — V1 묶음 |

## 2. P1 · P2 · P3

| # | 지적 (Codex) | 우리 확인 | 처분 |
|---|---|---|---|
| P1-1 | 누출 검사가 IPv6 (본문 · 파일명) · 마침표로 끝나는 IPv4 · 대문자 호스트명 · (V1) 확장형 · 대문자 IPv6 · 조회 실패 뒤 주소 · 짧은 이름을 놓침 | **판독** — 회수 v2 `IPRE` 의 뒤 `(?![0-9.])` 가 끝 마침표를 막음 · IPv6 꼴 없음 · 호스트 패턴이 대소문자 구분 | 고친다 (GN-A · GN-B) — 후보를 구두점 · 대괄호에서 떼어 `ipaddress` 로 IPv4/IPv6 파싱 · 호스트 대소문자 무시 + 짧은 이름 · 필수 조회 실패면 전송 거부 · 버전 필드는 따로 |
| P1-2 | 가림 별칭이 넓어 다른 홈의 PP 원본이 가린 뒤 같은 경로가 됨 (링크 + `..` · passwd 홈 ≠ 실제 홈) — `_pp_source_reasons` · `redaction_accepts` 통과 | **증거** (A/gm_alias.json · P/proof.json) — 실제 111 이 잘못된 PP 를 썼다는 증거는 없음 (Codex) | 고친다 (GN-A) — 가리기 전 스냅숏에서 QE 원문의 PP 디렉터리 = 그 잡의 실제 `pseudo_local` · 파일명 = 원소별 입력 · PP 목록 · 못 정하면 원본 보존 · 자동 인계 보류 · 별칭은 개인정보 제거에만 |
| P1-3 | c-scan 분기 판정이 python 3.11 / 3.12 에서 뒤집힘 (평균 · 제곱합의 `sum`) | **판독** — `gb_rigid_separation.py` 4163 · 4166 (+ 3242 기록용) 이 `sum` | 고친다 (GN-A) — `math.fsum` + 문턱 바로 아래 · 같음 · 위 시험 · 문턱 그대로 · c-scan 쓰기 전 조건 (111 회수 · 010r1 제출은 안 막음) |
| P2-a | 최종 전송물 — CRLF + `core.autocrlf=input` 에서 RAW 통과 뒤 blob 바뀜 · (V1) 훅 · 두 번째 fetch · 붙은 커밋 | 증거 | 고친다 — push 직전 기대 부모 대비 커밋 1 개 · 메시지 · 작성자 · 파일 집합 · blob 지문 다시 · 검증한 SHA 를 push |
| P2-b | 공유 `FETCH_HEAD` 를 다른 세션이 갱신하면 다른 후손 커밋 · §5 의 브랜치 없는 `git pull` | 판독 | 고친다 — 세션 전용 ref 로 fetch · 확정 SHA 로 작업 · §5 는 회수 커밋이 지정 브랜치 조상인지 · 파일 = 그 커밋 blob |
| P2-c | §5 원장 해시가 `annotation` 에만 있어도 grep · 판정기 통과 | 증거 (B/judge.json) | 고친다 (GN-B) — 중복 키 거부 · calc 의 checkpoint 필드 셋을 원장과 직접 대조 · driver_sha256 최상위 |
| P2-d | CPU 탐침 뒤 코드가 바뀌어도 GPU 호출 도달 | 증거 | 고친다 (GN-B) — 전용 사본 고정 · 실행 직전 코드 여섯 지문 다시 · 실제 계산기에도 기대 SHA |
| P2-e | 구 부모에 `.postcheck` 가 있으면 자동은 거부 · 수동 증명은 `legacy_ok` | 증거 (P/proof.json) | 고친다 (GN-A) — .receipt · .postcheck 가 있으면 수동 분기 전에 거부 |
| P2-f | 큐 판별 grep 오류 2 를 '없음' 으로 | 판독 | 고친다 (GN-A) — 1 만 '없음' · 조회 실패면 멈춤 |
| P2-g | 부모 장부 삭제 + 새 `GB_RELAX_LEDGER` 겹치면 재발급 | 증거 | 운영 규칙 + 코드 — 공식 발급은 환경변수 없이 · 단독 세션 (이미 그렇게 함 · 010r1 문서에 적힘) |
| P3 | 010r1 회수용 EXP 자리표시 · `timeout -k` · kgy 예외 경계 · 네 토막 버전 = IPv4 오탐 · 동적 Enum 이름 | 증거 | 앞 넷 고친다 · 동적 Enum 은 기록 |

## 3. M 칸

- **M1** — R1 · R2 · R4 · R5 · R6 · R9 · R10 · R12–R16 · R18–R20 닫힘 · R3 부분 (P1-1) · R7 원본 신원 부분 (P1-2) · R8 수동 경로 부분 (P2-e) · R11 선언한 CPU 범위 · R17 판독 닫힘 · 시간 상한 잔여 (P3).
- **M2** — 회수 v2 의 `PP_LOCAL` 줄은 회수 시점의 참고 기록으로만 (실행 당시 증거로 올리지 않는다) — 문서에 적는다.
- **M3** — r1 발급 GO (두 python · 8 파일 바이트 같음 · 재발급 · 장부 하나씩 지움 다 rc 2) · 다시 발급할 근거 없음.
- **M4** — 활성 블록 여섯의 가지 · 전송 대상 일치 · FETCH_HEAD 는 P2-b.
- **M5** — 우리 진단 맞음 · c-scan 까지 (P1-3).
- θ 실제 fairchem-core 2.21.0 로 로더 27/27 · 266/266 · 실제 CPU 결속 탐침 (맞는 해시 통과 · 틀린 해시 거부) — 우리가 못 돈 칸 (허브 §28-5) 을 Codex 가 채웠다.

## 4. 다음 · 사용자 결정

- 고친 묶음 **GN** 을 둘로 — GN-A 2 단계 (P1-1 · P1-2 · P1-3 · P2-a · b · e · f · g · P3 EXP · 오탐) · GN-B θ V1 (P1-1 V1 쪽 · P2-a V1 · c · d · P3 `timeout -k` · kgy 경계 + kgy `nvidia-smi` 조회 막힘) — P1 이 있어 전수 변이까지.
- 사용자 결정 ① 고친 뒤 Codex 재확인 (GO) 을 받고 회수할지 (권고: 받는다 — 111 원본은 보존해 두니 서두를 까닭이 없다) ② kgy GPU 조회 갈래 (진단 출력을 본 뒤).

## 5. 처리 — GN-A (2 단계 쪽 · 12-17 · 합침 `489410e4b`)

- 에이전트 커밋 `da19da73a` (판독 도구) · `a74e9d783` (제출 블록 111 · 110 · 010r1) · `6400ee9f1` (회수 v2) · `4c5ef4e4d` (색인) · `d81cbb1f1` (겹친 검사 합침) — 기준 `dbd6e9cf4` · evac 에 합침 (충돌 0).
- 고친 것: P1-1 (주소 꼴 — 구두점 · 대괄호에서 떼어 IPv4 · IPv6 `ipaddress` · 호스트 대소문자 무시 + 짧은 이름 · 파일 이름 · 조회 없이 꼴이면 멈춤 · 예외는 `NN_*.out` QE 머리 줄 판 번호 하나) ·
  P1-2 (회수 v2 ② `ppid` — 가리기 전 PP 폴더 = 잡 폴더 실제 경로/pseudo_local · 파일 = 입력 원소별 UPF · `PSEUDO_SHA256` 목록 · 별칭은 같은 실제 폴더로 풀리는 것만 · 판독 도구 `_pp_source_reasons` 도 원소 → 파일 · 목록) ·
  P1-3 (`_rmsd` · `_cscan_branch_check` 평균 · 제곱합 `math.fsum` · 문턱 그대로 · 경계 시험) · P2-a (`final` — 보낼 커밋 부모 · 메시지 · 작성자 · 파일 집합 · blob `--no-filters` · 모드 대조 뒤 그 SHA 를 push) ·
  P2-b (`refs/gbfetch/…` 전용 ref · SHA 고정) · P2-e (`_runner_records` — 어느 단계든 .receipt · .postcheck 가 있으면 손 증명 길 전에 거부 · GL R8 검사와 합침) ·
  P2-f (큐 판별 `case` — grep rc 2 를 '없음' 으로 안 읽음) · P2-g (`GB_RELAX_LEDGER` 는 `GB_RELAX_LEDGER_TEST_ONLY=1` 과 같이만) · P3 (010r1 회수 EXP `035ad112…` · 네 토막 판 오탐) · M2 (`PP_LOCAL` = 회수 시점 참고 기록 · 문서).
  ⇒ V1 쪽 (P1-1 V1 · P2-a V1 · P2-c · P2-d · P3 `timeout -k` · kgy 경계 · kgy 제한 갈래 사용률 ≤ 30 %) 은 GN-B.
- 시험 (이 컨테이너 · 실행기 기반 setpriv · testkit 은 그냥 root) = 에이전트 수: grs selftest 56/263/286 (3.11 venv) · 52/261/286 (3.12) · parent_proofs 164/164 · 변이 하네스 selftest 44/44 · testkit 20/20 ·
  회수 v2 145/145 · 제출 v2 168/168 · r1 95/95 · **끝-끝 79/79 (3.11 · 3.12 둘 다 — fsum 뒤 3.11 도 12-15 판독 기록과 바이트 같음 · 환경 차이 ③ 해소)** · 111 보존 16/16 · 실행기 312/312 · 감시 229/229.
- 실제 402147 폴더: 영수증 · 사후 검사 파일 없음 · `PSEUDO_SHA256` 있음 → P2-e · P1-2 새 거부에 r1 발급이 안 걸린다 (끝-끝 ⑧ 이 실물로 본다).
- grs `5ca91168…` → `7b066c15…` ⇒ θ V1 kgy 핀 낡음 — GN-B 를 합친 뒤 `theta_v1_kgy_pins.py --write` 한 번.
- 변이 (GN-A 판 `489410e4b`): 블록 하네스 다 빨강 — 회수 v2 122/122 · 제출 v2 119/119 · r1 65/65 · 끝-끝 M1 65/65 · M2 38/38 (에이전트가 검사를 합친 뒤 7 개만 돌린 M2 도 전부) ·
  grs py 전수 2,282 (손 267 + 자동 2,015) 중 #0–#1379 (조각 A–C) 만: 빨강 1,176 · 초록 204 · 바뀐 · 새 함수의 변이는 다 빨강 (`_pp_source_reasons` 23 · `_input_species` 5 · `_pp_list_names` 5 · `_legacy_parent_carried` 6 · `_stage2_ledger_path` 2 · `_rmsd` 1) ·
  초록은 손대지 않은 함수에만 · 함수별 수가 GN-A 전 실행과 같다 · GN-A 가 새로 단 손 변이 #248–#266 다 빨강.
  ⚠ **범위를 줄였다 (코드 규율 · 이유 기록)**: #1380–#2281 은 GN-A 판에서 안 돌렸다 — GN 회신 (P1-3 `_dot`) 으로 GP 가 grs 를 다시 바꾸므로 그 판에서 전수를 돌린다 (남은 조각의 바뀐 함수 `_check_runner_status` · `_cscan_branch_check` · `_runner_records` 도 GP 판 전수에 든다).
- 에이전트가 올린 사용자 결정 넷 ([W_ad] · 1저자 = 사용자) — ✅ 사용자 12-17 *'다 권고대로'* (GN-B 의 둘 — IPv6 꼴 멈춤 · 제한 갈래의 한계 — 도 같이 · GN 요청서 §3 그대로): ① 주소 꼴은 조회 없이 꼴만 · QE 머리 줄 말고는 다 멈춤 (권고: 엄격하게 · 실제로 나오면 그 칸만 더함) ·
  ② PP 줄이 논리 경로로 찍힌 출력은 ② 에서 멈춤 (권고: 그대로) · ③ 계산 노드 이름 (`node.txt`) 가리기 (권고: 다음 회수 묶음에서) · ④ `_dot` 등 다른 합도 fsum (권고: 판 차이가 실제로 보일 때만).
