# W1H-FIX-RECHECK-1215 두 창 대조 · v0.3 고침 계획 (2026-12-16)

- 요청서: `docs/reviews/rebuttal_w1h_fix_recheck_request_20261215.md` · 리뷰 핀 `ab735a239` (가지 `claude/stoic-knuth-NObVQ-backup`)
- Codex 판정문: `docs/reviews/codex_review_w1h_fix_recheck_20261215.md` · 증거 `docs/reviews/codex_w1h_fix_recheck_evidence_20261215/` · 반입 `46b447eca` (원커밋 489d12ccc351 · stable patch-id 97c898dc5cd8 · ZIP sha256 89aa1e52… · 해시 24/24 · 파일 20/20 바이트 같음)
- agy 판정문: `docs/reviews/agy_review_w1h_fix_recheck_20261215.md` · 증거 `docs/reviews/agy_w1h_fix_recheck_evidence_20261215/` · 반입 `381002902` (원커밋 b07170b18b25 · stable patch-id a05bea1f32ce · ZIP sha256 226c4504… · 해시 7/7 · 파일 3/3 바이트 같음) · Antigravity 표지 = Codex verified 아님
- 이전 대조표: `docs/reviews/rebuttal_compare_w1hprereg_20261215.md`
- 표지: DEVELOPMENT_DATA_ONLY / WAVE1H_M3_12C14C_CONV_LAB20261014 · physics_result false · stage3_go false · three_dimensional_go false

## 0. 이번에 닫는 것 / 닫지 않는 것

- 닫는 것: 두 판정 반입 · 원장 처분 (아래 §3) · v0.3 고침 계획 초안 (§4 · 1저자 결정 대기).
- 닫지 않는 것: 도구 v0.2 로 낸 CPU 후처리 · 평가 결과의 채택 (Codex HOLD · 등록 §8-A = 고친 도구의 두 창 재확인과 재실행 뒤에만) · GPU 두 팔 (도는 중 · 두 창 모두 판정 범위 밖 · 중단 요구 없음) · 실제 14c 값 (아무도 열지 않았다).

## 1. 두 판정 한 줄

| 창 | 판정 | 새 P1 | 새 P2 | 새 P3 | 기존 항목 |
|---|---|---|---|---|---|
| Codex | HOLD (v0.2 후처리 · 평가 결과 채택 보류) | 2 — HF-P101 저장 자릿수 밖 한 칸으로 수송 HOLD → GO · HF-P102 같은 148 층의 다른 창 (바닥 0.28 dx 차이) GO/GO | 1 — HF-P201 사유 문자열에 입력 유래 숫자 · 문자열 | 0 | H-P102 · 104 · 301 닫힘 · 204 문서 닫힘 · 101 · 103 · 201 · 203 부분 · 202 한정 수용 |
| agy | GO (새 P1 0 · 비차단 P2 · P3) | 0 | 4 — 빈 adopted_tools · RUN_TAU2_16 거부 출력의 수치 · 영수증 바닥 ↔ k_exp/nx · 위생 CR · BOM · 손상 tgz | 1 — grid[2] · 선택 키 삭제 | 자기 P1 3/3 · P2-02 · 05 · P3 4/4 닫힘 · P2-03 · 04 부분 · P2-01 · 06 · SELF-240 처분 수용 |

우리 트리 재현 (12-16 · Python 3.11.18 · NumPy 2.4.6 · 이 컨테이너): Codex `verify.py` 출력 27 행 = `posix/verify.jsonl` 과 바이트 같음 (Codex 판 = Python 3.12.3 · NumPy 2.5.5).  반례 셋 (정밀도 19 · 22 행 GO/GO · 바닥 25 행 GO/GO) 그대로 재현.  agy 스크립트 재현 = §6.

## 2. 왜 갈렸나 · 같은 부류

- agy 는 자기 지난 지적 (격자 · 핀 · 등록 경계) 의 닫힘과 정상 입력 오거부를 넓게 봤다 — 저장 자릿수 밖 값 · 같은 층 수의 다른 창 반례는 판정문에 시험이 없다.  Codex 는 그 두 부류를 새로 만들어 판정을 뒤집었다.  두 창의 결론이 다른 것은 서로 모순이 아니라 시험 범위 차이다.
- 같은 부류를 두 창이 다른 자리에서 짚은 곳 = 둘.
  - ① 바닥 (floor) 사슬 — Codex HF-P102 (상태 NPZ · w1h_window 바닥 ↔ t16 · 영수증 = 층 수만 대조) · agy W1HFX-P2-03 (영수증 floor_plane_box ↔ 등록 k_exp/nx 미대조).  한 묶음으로 고친다 (§4 F2).
  - ② 사유 · 수치 노출 — Codex HF-P201 (사유 문자열) · agy W1HFX-P2-02 (RUN_TAU2_16 거부 출력의 tau2_geom16 · offsets) · SELF-240 (TECH_ERROR 때 비교 수치) · 옛 H-P203.  한 묶음 (§4 F3).
- HOLD 기준 (1저자 11-16) = P1 만.  Codex P1 둘은 합성 입력이 판정을 뒤집는 결함이다 (실제 14c 값의 오류라는 뜻이 아니다 · Codex 도 그렇게 적는다).  등록 §8-A 가 "고친 도구의 두 창 재확인 뒤 다시 돌린 결과만 채택" 이므로 이 둘을 닫기 전에는 v0.2 로 CPU 단계를 돌려 채택하지 않는다.

## 3. 원장 처분 (이 커밋)

| 원장 | 바깥 ID | 처분 |
|---|---|---|
| W1HPC-P101 | H-P101 | 재개방 (open) — 기존 3.5 → 3.9 모순은 닫힘 · 잔여 = W1HFC-P101 |
| W1HPC-P102 | H-P102 | verified (Codex · 리뷰 핀 ab735a239) |
| W1HPC-P103 | H-P103 | 재개방 (open) — 마찰 · 감쇠 · arch · y 격자 · 층 수 모순은 닫힘 · 잔여 = W1HFC-P102 |
| W1HPC-P104 | H-P104 | verified |
| W1HPC-P201 | H-P201 | open (부분 — 새 출력 폴더 · 의존 · 이번 실행 성공 함께 확인 = §4 F7) |
| W1HPC-P202 | H-P202 | open (한정 수용 · 실제 장치 [미확인]) |
| W1HPC-P203 | H-P203 | open (부분 — 잔여 = W1HFC-P201 · Windows [미확인]) |
| W1HPC-P204 | H-P204 | verified (문서 닫힘 · 현장 적용 [미확인]) |
| W1HPC-P301 | H-P301 | verified |
| W1HPA-P101–103 · P202 · P205 · P301–304 | W1HPR-* (agy) | agy 닫힘 — claimed_fixed 유지 (Codex verified 아님) |
| W1HPA-P203 · P204 | W1HPR-P2-03 · 04 | agy 부분 닫힘 — 잔여 = W1HFA-P204 · W1HFA-P203 |
| W1HPA-P201 · P206 · SELF-240 | — | open (처분 수용 · 확장 관찰 W1HFA-P202) |
| 새 W1HFC-P101 · P102 | HF-P101 · 102 (Codex) | P1 · open |
| 새 W1HFC-P201 | HF-P201 (Codex) | P2 · open |
| 새 W1HFA-P201–P204 · P301 | W1HFX-P2-01–04 · P3-01 (agy) | P2 넷 · P3 하나 · open |

## 4. v0.3 고침 계획 (✅ 1저자 12-16 *"ㅇㅇ 다 권고대로해"* = Q1 F1–F7 한 판 · 시험 먼저 · Q2 두 창 좁은 재확인 · Q3 CPU 재실행 = 재확인 GO 뒤)

고치는 파일 = `scripts/suyoung_3d_wave1h.py` 와 그 시험뿐.  잠긴 생산자 · 동결 Wave 1G · `docs/data/` · 문턱 · 정의 · 봉인 12c = 그대로.  순서 = 시험 먼저 (아래 반례가 v0.2 에서 실패하는 것을 확인) → 고침 → 기존 시험 41 · G 20 · `--check-w1h` · 정상 대조 GO/GO 그대로 → 두 창 증거 스크립트를 v0.3 에 다시 돌려 반례 = 거부 · 정상 = 그대로 (리포 밖 사본).

| # | 원장 | 고침 | 시험 먼저 |
|---|---|---|---|
| F1 | W1HFC-P101 | 관통 · 수렴 행의 τ² · φ · σ 가 생산자 저장 자릿수 (4 · 5 · 6) 로 정확히 적힌 값인지 (`Fraction(str(v)) × 10^d` 정수) 를 구간 검사 전에 본다 · 어긋나면 양 관문 TECH_ERROR · 말단 0 표기 차이는 허용 · 임의 반올림 채택 · φ/σ 로 τ² 대체 금지 · 자릿수 상수는 잠긴 생산자의 실제 출력 자릿수와 대조하는 시험을 둔다 | Codex 정밀도 18–22 행 꼴 (한 칸 · 집계 재작성) · 말단 0 경계 · 봉인 1F 128 행 · 1G 54 행 수용 |
| F2 | W1HFC-P102 · W1HFA-P203 | 바닥 사슬 전체 — 등록 k_exp/nx ↔ 영수증 floor_plane_box (6 자리 영수증 허용폭) · 상태 NPZ 원정밀도 양 끝 = t16 양 끝 = w1h_window 양 끝 (정확히 같음) · 층 수 검사 유지 · 봉인 12c 에 새 칸 요구 없음 | Codex 바닥 23–27 행 꼴 · agy 0.10 합성 영수증 |
| F3 | W1HFC-P201 · W1HFA-P202 · SELF-240 · W1HPC-P203 잔여 | 표준출력 · `*.refused.json` · 평가 JSON 의 사유 칸 = 허용 목록의 고정 코드만 · 수치 · 입력 유래 문자열은 따로 상세 파일 (§8-A A-1 열람 경계 안 · 결과 열람 뒤에만) · TECH_ERROR · 거부 때 비교 수치 칸 (tau2_geom16 · offsets · 상대차) 을 출력에서 뺀다 | Codex 16–17 행 꼴 · agy tech_after 꼴 · 출력 전체에서 숫자 · 표지 문자열 금지 검사 |
| F4 | W1HFA-P201 | adopted_tools 가 주어졌는데 7 줄 목록을 못 채우면 (빈 dict 포함) TECH_ERROR — API 와 CLI 같은 길 | agy 빈 dict 꼴 |
| F5 | W1HFA-P204 | 위생 검사 = `.out` · `.err` 의 CR · BOM 도 · 손상 tgz 는 위생 실패로 (예외로 죽지 않음) | agy 꼴 |
| F6 | W1HFA-P301 | grid[2] = 등록 nz 와 대조 · 선택 키 (load_target_nz_expected · tau_grid · bytes_after) 가 빠지면 명시 거부 | agy 꼴 |
| F7 | W1HPC-P201 잔여 | 다시 돌리는 CPU 단계는 새 출력 폴더 (`post_v03/`) · 의존 = 앞 단계 정상 종료 · 평가는 이번 실행 표지 (도구 sha · 잡 번호) 가 붙은 입력만 — 옛 성공 파일 · 거부 기록과 섞이지 않는다 | 옛 성공 파일 + 새 거부 기록 공존 꼴 |

F1–F6 = 도구 · 시험.  F7 = 도구 (이번 실행 표지 검사) + 서버 블록 v0.3 (새 폴더 · 의존).  서버 블록은 재확인 GO 뒤에 드린다.

## 5. 순서 (등록 §8-A 그대로)

① v0.3 (시험 먼저) → ② 두 창 좁은 재확인 (W1H-FIX2-RECHECK · 같은 요청서) → ③ GO 면 블록 v0.3 = 보류된 옛 판 잡 셋 (412127–412129) 취소 · 옛 출력 격리 · CPU 단계 넷 + 평가를 새로 → ④ 결과 → 두 창 결과 반박.  GPU 두 팔은 그대로 돈다 (12-16 저녁 끝 예상 · 시간 한도 12-18 08:11) · 끝나도 출력은 서버에 남는다 · 14c 파일은 ③ 전까지 아무도 열지 않는다.

## 6. 우리 트리 재현

- Codex `verify.py` = 위 §1 (27 행 바이트 같음).
- agy `verify_w1h_fix_recheck.py` = 출력 (2,731 B) 이 `verify_w1h_fix_recheck_output.txt` 와 바이트 같음 (같은 컨테이너 · 시험 41 · G 20 하위 실행 포함 · rc 0 · agy 판 = Python 3.14.10 · NumPy 2.5.4).

## 7. 한계

- GPU 실행 · CUDA 14c 커널 · 서버 블록 = 두 창 모두 [미확인] (판정 범위 밖).
- Codex 반례 = 합성 영수증 · t16 · 소형 NPZ (12c 외부 NPZ 없음 → 범위 PARTIAL_NPZ_NOT_CHECKED) · 실제 14c 값과 무관.
- agy 판정 = Antigravity 표지 · 원장에서 claimed_fixed 를 verified 로 올리지 않는다.
